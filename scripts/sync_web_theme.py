#!/usr/bin/env python3
"""Sync built dist/<id>.t3-theme.json themes into an open T3 Code Web tab via local CDP.

Dev-only helper (Python 3.10+ stdlib only, loopback 127.0.0.1 only) that reads,
validates, merges in Python, and writes `localStorage["t3code:themes:v1"]` in
matching `https://app.t3.codes/` tabs exposed by Chrome's remote debugging port
(`--remote-debugging-port=9222`), reloading them for immediate visual QA.

Usage:
  python -I -X utf8 scripts/sync_web_theme.py [--if-open] [--dry-run]
  python -I -X utf8 scripts/sync_web_theme.py --themes antigravity antigravity-high-contrast --set antigravity
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import http.client
import json
import math
import os
import socket
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
DEFAULT_THEMES = ("antigravity", "antigravity-high-contrast")
DEFAULT_PORT = 9222
DEFAULT_ORIGIN = "https://app.t3.codes"
STORAGE_THEMES_KEY = "t3code:themes:v1"
STORAGE_ACTIVE_KEY = "t3code:theme"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost"})
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import HEX_RE, validate_theme_id  # noqa: E402


class SyncError(Exception):
    pass


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise SyncError(f"refusing unexpected HTTP redirect ({code}) from local CDP endpoint")


def _format_num(value: float, places: int) -> str:
    text = f"{value:.{places}f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _cbrt(value: float) -> float:
    return math.copysign(abs(value) ** (1.0 / 3.0), value)


def _srgb_to_linear(channel: int) -> float:
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_oklch(value: str) -> str:
    """Convert a CSS hex color (#rgb, #rgba, #rrggbb, #rrggbbaa) to CSS Color 4 oklch()."""
    if not isinstance(value, str):
        raise SyncError("color value must be a string")
    raw = value.strip()
    if not HEX_RE.fullmatch(raw):
        return raw
    h = raw[1:]
    if len(h) in (3, 4):
        h = "".join(ch * 2 for ch in h)
    r = _srgb_to_linear(int(h[0:2], 16))
    g = _srgb_to_linear(int(h[2:4], 16))
    b = _srgb_to_linear(int(h[4:6], 16))
    alpha = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0

    l_cone = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_cone = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_cone = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_c, m_c, s_c = _cbrt(l_cone), _cbrt(m_cone), _cbrt(s_cone)

    lightness = 0.2104542553 * l_c + 0.7936177850 * m_c - 0.0040720468 * s_c
    a_axis = 1.9779984951 * l_c - 2.4285922050 * m_c + 0.4505937099 * s_c
    b_axis = 0.0259040371 * l_c + 0.7827717662 * m_c - 0.8086757660 * s_c

    chroma = math.hypot(a_axis, b_axis)
    if chroma <= 1e-7:
        chroma, hue = 0.0, 0.0
    else:
        hue = math.degrees(math.atan2(b_axis, a_axis)) % 360.0

    base = f"{_format_num(lightness, 6)} {_format_num(chroma, 6)} {_format_num(hue, 3)}"
    if alpha < 1.0:
        return f"oklch({base} / {_format_num(alpha, 4)})"
    return f"oklch({base})"


def _convert_color_map(colors: object, label: str) -> dict[str, str]:
    if not isinstance(colors, dict) or not colors:
        raise SyncError(f"{label} must be a non-empty object")
    out: dict[str, str] = {}
    for key, val in colors.items():
        if not isinstance(val, str) or not val.strip():
            raise SyncError(f"{label}.{key} must be a non-empty string")
        out[key] = hex_to_oklch(val)
    return out


def theme_to_web_entry(theme: dict) -> dict:
    """Convert a dist/<id>.t3-theme.json object into T3 Code Web's localStorage theme entry."""
    if not isinstance(theme, dict):
        raise SyncError("theme file must be a JSON object")
    for field in ("id", "name", "appearance", "colors", "variants", "css"):
        if field not in theme:
            raise SyncError(f"theme file is missing '{field}'")
    id_error = validate_theme_id(theme["id"])
    if id_error:
        raise SyncError(id_error)
    if not isinstance(theme["name"], str) or not theme["name"].strip():
        raise SyncError("theme name must be a non-empty string")
    if theme["appearance"] not in ("dark", "light"):
        raise SyncError("appearance must be 'dark' or 'light'")
    if not isinstance(theme["variants"], dict) or not theme["variants"]:
        raise SyncError("variants must be a non-empty object")
    if not isinstance(theme["css"], str):
        raise SyncError("css must be a string")

    variants = {}
    for mode, cmap in theme["variants"].items():
        if mode not in ("dark", "light"):
            raise SyncError(f"unsupported variant mode '{mode}'")
        variants[mode] = _convert_color_map(cmap, f"variants.{mode}")

    return {
        "id": theme["id"],
        "label": theme["name"],
        "appearance": theme["appearance"],
        "colors": _convert_color_map(theme["colors"], "colors"),
        "variants": variants,
        "css": theme["css"],
    }


def load_web_entry(theme_id: str, dist_dir: Path | None = None) -> dict:
    id_error = validate_theme_id(theme_id)
    if id_error:
        raise SyncError(id_error)
    src = (DIST if dist_dir is None else dist_dir) / f"{theme_id}.t3-theme.json"
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SyncError(f"{src} not found; run scripts/build.py first") from exc
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SyncError(f"cannot read {src.name}: {exc}") from exc
    if data.get("id") != theme_id:
        raise SyncError(f"{src.name}: id '{data.get('id')}' does not match '{theme_id}'")
    return theme_to_web_entry(data)


def parse_stored_themes(raw: str | None) -> list[dict]:
    """Parse existing localStorage['t3code:themes:v1'] strictly (fail closed on corruption)."""
    if raw is None or raw == "":
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SyncError(f"refusing to overwrite corrupted {STORAGE_THEMES_KEY}: {exc}") from exc
    if not isinstance(parsed, list):
        raise SyncError(
            f"refusing to overwrite unexpected {STORAGE_THEMES_KEY} schema "
            f"(expected JSON array, got {type(parsed).__name__})"
        )
    return parsed


def merge_web_themes(existing: list[dict], updates: list[dict]) -> list[dict]:
    """Replace matching theme IDs in place while preserving unrelated user themes."""
    by_id = {entry["id"]: entry for entry in updates}
    seen: set[str] = set()
    merged: list[dict] = []
    for item in existing:
        item_id = item.get("id") if isinstance(item, dict) else None
        if isinstance(item_id, str) and item_id in by_id:
            if item_id not in seen:
                merged.append(by_id[item_id])
                seen.add(item_id)
        else:
            merged.append(item)
    for entry in updates:
        if entry["id"] not in seen:
            merged.append(entry)
            seen.add(entry["id"])
    return merged


def normalize_origin(url: str) -> tuple[str, str, int]:
    """Return canonical (scheme, hostname, port) for exact origin matching."""
    parsed = urllib.parse.urlparse(url)
    try:
        port = parsed.port
    except ValueError as exc:
        raise SyncError(f"invalid URL port in '{url}'") from exc
    scheme = parsed.scheme.lower()
    host = (parsed.hostname or "").lower()
    if scheme not in ("http", "https") or not host:
        raise SyncError(f"invalid origin URL: '{url}'")
    if port is None:
        port = 443 if scheme == "https" else 80
    return scheme, host, port


def url_matches_origin(target_url: str, expected_origin: tuple[str, str, int]) -> bool:
    try:
        return normalize_origin(target_url) == expected_origin
    except SyncError:
        return False


# ---------- Minimal loopback-only RFC 6455 WebSocket + CDP client ----------

def _encode_ws_frame(payload: bytes, opcode: int = 0x1) -> bytes:
    mask = os.urandom(4)
    length = len(payload)
    header = bytearray([0x80 | opcode])
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", length))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", length))
    masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
    return bytes(header) + mask + masked


def _recv_exact(sock: socket.socket, count: int, buf: bytearray | None = None) -> bytes:
    chunks = bytearray()
    if buf:
        take = min(count, len(buf))
        chunks.extend(buf[:take])
        del buf[:take]
    while len(chunks) < count:
        part = sock.recv(count - len(chunks))
        if not part:
            raise SyncError("CDP WebSocket closed unexpectedly")
        chunks.extend(part)
    return bytes(chunks)


def _decode_ws_frame(sock: socket.socket, buf: bytearray | None = None) -> tuple[int, bool, bytes]:
    b1, b2 = _recv_exact(sock, 2, buf)
    fin = bool(b1 & 0x80)
    opcode = b1 & 0x0F
    masked = bool(b2 & 0x80)
    length = b2 & 0x7F
    if length == 126:
        (length,) = struct.unpack("!H", _recv_exact(sock, 2, buf))
    elif length == 127:
        (length,) = struct.unpack("!Q", _recv_exact(sock, 8, buf))
    mask_key = _recv_exact(sock, 4, buf) if masked else b""
    data = _recv_exact(sock, length, buf)
    if masked:
        data = bytes(b ^ mask_key[i & 3] for i, b in enumerate(data))
    return opcode, fin, data


def validate_loopback_ws_url(ws_url: str) -> tuple[str, int, str]:
    parsed = urllib.parse.urlparse(ws_url)
    try:
        port = parsed.port
    except ValueError as exc:
        raise SyncError(f"invalid CDP WebSocket port in URL: {ws_url}") from exc
    if parsed.scheme != "ws" or parsed.hostname not in LOOPBACK_HOSTS or port is None or not (1 <= port <= 65535):
        raise SyncError(f"refusing non-loopback CDP WebSocket URL: {ws_url}")
    path = parsed.path or "/"
    if parsed.query:
        path += f"?{parsed.query}"
    return parsed.hostname, port, path


class LoopbackCdpClient:
    def __init__(self, ws_url: str, timeout: float = 10.0):
        host, port, path = validate_loopback_ws_url(ws_url)
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._rx_buf = bytearray()
        self._next_id = 1
        self._handshake(host, port, path)

    def _handshake(self, host: str, port: int, path: str) -> None:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        expected = base64.b64encode(hashlib.sha1((key + WS_GUID).encode("ascii")).digest()).decode("ascii")
        request = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self._sock.sendall(request.encode("ascii"))
        response = bytearray()
        while b"\r\n\r\n" not in response:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise SyncError("CDP handshake failed (empty response)")
            response.extend(chunk)
        raw_head, rest = response.split(b"\r\n\r\n", 1)
        self._rx_buf.extend(rest)
        header_text = raw_head.decode("iso-8859-1")
        lines = header_text.split("\r\n")
        if " 101 " not in lines[0]:
            raise SyncError(f"CDP WebSocket upgrade rejected: {lines[0]}")
        headers = {}
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        if headers.get("sec-websocket-accept") != expected:
            raise SyncError("CDP WebSocket accept key mismatch")

    def _recv_message(self) -> str:
        fragments: list[bytes] = []
        while True:
            opcode, fin, payload = _decode_ws_frame(self._sock, self._rx_buf)
            if opcode == 0x9:  # ping
                self._sock.sendall(_encode_ws_frame(payload, opcode=0xA))
                continue
            if opcode == 0x8:  # close
                raise SyncError("CDP WebSocket closed by browser")
            if opcode in (0x1, 0x2, 0x0):
                fragments.append(payload)
                if fin:
                    try:
                        return b"".join(fragments).decode("utf-8")
                    except UnicodeDecodeError as exc:
                        raise SyncError(f"invalid UTF-8 in CDP WebSocket frame: {exc}") from exc

    def send(self, method: str, params: dict | None = None) -> dict:
        call_id = self._next_id
        self._next_id += 1
        body = json.dumps({"id": call_id, "method": method, "params": params or {}}, ensure_ascii=False)
        self._sock.sendall(_encode_ws_frame(body.encode("utf-8")))
        while True:
            raw_msg = self._recv_message()
            try:
                msg = json.loads(raw_msg)
            except json.JSONDecodeError as exc:
                raise SyncError(f"invalid JSON from CDP: {exc}") from exc
            if isinstance(msg, dict) and msg.get("id") == call_id:
                if "error" in msg:
                    raise SyncError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})

    def close(self) -> None:
        try:
            self._sock.sendall(_encode_ws_frame(b"", opcode=0x8))
        except OSError:
            pass
        finally:
            self._sock.close()

    def __enter__(self) -> LoopbackCdpClient:
        return self

    def __exit__(self, *args) -> None:
        self.close()


def _loopback_opener() -> urllib.request.OpenerDirector:
    # Bypass HTTP_PROXY/HTTPS_PROXY and reject redirects so CDP requests stay strictly on 127.0.0.1.
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirectHandler())


def discover_web_targets(port: int = DEFAULT_PORT, origin: str = DEFAULT_ORIGIN, timeout: float = 3.0) -> list[dict]:
    if not (1 <= port <= 65535):
        raise SyncError(f"invalid CDP port: {port}")
    expected_origin = normalize_origin(origin)
    url = f"http://127.0.0.1:{port}/json/list"
    try:
        with _loopback_opener().open(url, timeout=timeout) as resp:
            targets = json.loads(resp.read().decode("utf-8"))
    except SyncError:
        raise
    except (OSError, http.client.HTTPException, urllib.error.URLError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        raise SyncError(f"cannot reach Chrome CDP on 127.0.0.1:{port} ({exc})") from exc
    if not isinstance(targets, list):
        raise SyncError(f"unexpected CDP target list on 127.0.0.1:{port}")
    return [
        t for t in targets
        if isinstance(t, dict)
        and t.get("type") == "page"
        and isinstance(t.get("url"), str)
        and url_matches_origin(t["url"], expected_origin)
        and isinstance(t.get("webSocketDebuggerUrl"), str)
    ]


def _eval_value(cdp: LoopbackCdpClient, expression: str):
    result = cdp.send("Runtime.evaluate", {"expression": expression, "returnByValue": True})
    if "exceptionDetails" in result:
        raise SyncError(f"Runtime.evaluate failed: {result['exceptionDetails']}")
    return result.get("result", {}).get("value")


def sync_target(cdp: LoopbackCdpClient, entries: list[dict], active_theme: str | None, reload_page: bool) -> int:
    """Read, strictly parse, merge in Python, write back localStorage, and optionally reload."""
    read_expr = f"localStorage.getItem({json.dumps(STORAGE_THEMES_KEY)})"
    raw_stored = _eval_value(cdp, read_expr)
    if raw_stored is not None and not isinstance(raw_stored, str):
        raise SyncError(f"unexpected {STORAGE_THEMES_KEY} value type from browser")
    existing = parse_stored_themes(raw_stored)
    merged = merge_web_themes(existing, entries)

    merged_json = json.dumps(merged, ensure_ascii=False)
    write_parts = [
        f"localStorage.setItem({json.dumps(STORAGE_THEMES_KEY)}, {json.dumps(merged_json, ensure_ascii=False)});"
    ]
    if active_theme is not None:
        write_parts.append(
            f"localStorage.setItem({json.dumps(STORAGE_ACTIVE_KEY)}, {json.dumps(active_theme, ensure_ascii=False)});"
        )
    write_expr = "(() => { " + " ".join(write_parts) + " return true; })()"
    _eval_value(cdp, write_expr)
    if reload_page:
        cdp.send("Page.reload", {"ignoreCache": False})
    return len(merged)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--themes", nargs="+", default=list(DEFAULT_THEMES), help="theme ids from dist/<id>.t3-theme.json")
    ap.add_argument("--set", dest="active_theme", default=None, help="also set active web theme id")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT, help="local Chrome remote debugging port (default 9222)")
    ap.add_argument("--origin", default=DEFAULT_ORIGIN, help="exact target origin (default https://app.t3.codes)")
    ap.add_argument("--no-reload", action="store_true", help="update localStorage without reloading the tab")
    ap.add_argument("--if-open", action="store_true", help="exit 0 silently if CDP or a matching tab is not open")
    ap.add_argument("--dry-run", action="store_true", help="validate and report targets without writing or reloading")
    args = ap.parse_args()

    try:
        entries = [load_web_entry(tid) for tid in args.themes]
        if args.active_theme is not None:
            id_error = validate_theme_id(args.active_theme)
            if id_error:
                raise SyncError(id_error)
            if args.active_theme not in args.themes:
                raise SyncError(f"--set '{args.active_theme}' must be included in --themes")
        normalize_origin(args.origin)
    except SyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    try:
        targets = discover_web_targets(port=args.port, origin=args.origin)
    except SyncError as exc:
        if args.if_open:
            print(f"note: skipped web sync ({exc})")
            return 0
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not targets:
        msg = f"no open tab matching {args.origin} on 127.0.0.1:{args.port}"
        if args.if_open:
            print(f"note: skipped web sync ({msg})")
            return 0
        print(f"error: {msg}", file=sys.stderr)
        return 1

    if args.dry_run:
        ids = ", ".join(e["id"] for e in entries)
        print(f"[dry-run] would sync [{ids}] to {len(targets)} tab(s) on 127.0.0.1:{args.port}")
        return 0

    try:
        for target in targets:
            with LoopbackCdpClient(target["webSocketDebuggerUrl"]) as cdp:
                sync_target(cdp, entries, args.active_theme, reload_page=not args.no_reload)
    except (OSError, SyncError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    ids = ", ".join(e["id"] for e in entries)
    action = "updated" if args.no_reload else "updated and reloaded"
    print(f"synced [{ids}] ({action} {len(targets)} web tab(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
