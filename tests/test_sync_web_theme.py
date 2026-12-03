"""Offline unit tests for scripts/sync_web_theme.py."""
from __future__ import annotations

import contextlib
import http.client
import io
import json
import struct
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_web_theme as swt  # noqa: E402


class FakeSocket:
    def __init__(self, data: bytes):
        self._buf = bytearray(data)

    def recv(self, size: int) -> bytes:
        out = bytes(self._buf[:size])
        del self._buf[:size]
        return out


class FakeCdpClient:
    """In-memory stub simulating CDP Runtime.evaluate and Page.reload."""

    def __init__(self, initial_raw: str | None = None):
        self.storage: dict[str, str] = {}
        if initial_raw is not None:
            self.storage[swt.STORAGE_THEMES_KEY] = initial_raw
        self.reloaded = 0
        self.writes = 0

    def send(self, method: str, params: dict | None = None) -> dict:
        params = params or {}
        if method == "Page.reload":
            self.reloaded += 1
            return {}
        if method == "Runtime.evaluate":
            expr = params["expression"]
            if expr.startswith("localStorage.getItem("):
                key = json.loads(expr[len("localStorage.getItem("):-1])
                return {"result": {"value": self.storage.get(key)}}
            if "localStorage.setItem(" in expr:
                self.writes += 1
                # Parse setItem(key, val) calls in our generated expression.
                for part in expr.split("localStorage.setItem(")[1:]:
                    call = part.split(");", 1)[0]
                    k_str, v_str = call.split(", ", 1)
                    self.storage[json.loads(k_str)] = json.loads(v_str)
                return {"result": {"value": True}}
        raise AssertionError(f"unexpected CDP call: {method} {params}")


class SyncWebThemeTests(unittest.TestCase):
    def test_hex_to_oklch_matches_t3_web_reference_values_without_math_cbrt(self):
        # Reference values verified directly from app.t3.codes localStorage["t3code:themes:v1"].
        # Also proves Python 3.10 compatibility (uses _cbrt, not math.cbrt).
        self.assertEqual(swt.hex_to_oklch("#050507"), "oklch(0.116334 0.00616 285.403)")
        self.assertEqual(swt.hex_to_oklch("#121116"), "oklch(0.181151 0.010246 294.525)")
        self.assertEqual(swt.hex_to_oklch("#1b1b22"), "oklch(0.225268 0.013504 285.265)")
        self.assertEqual(swt.hex_to_oklch("#ffffff"), "oklch(1 0 0)")
        self.assertEqual(swt.hex_to_oklch("#fff"), "oklch(1 0 0)")
        self.assertEqual(swt.hex_to_oklch("#000000"), "oklch(0 0 0)")
        self.assertTrue(swt.hex_to_oklch("#2f71e380").endswith("/ 0.502)"))
        self.assertEqual(swt.hex_to_oklch("oklch(0.5 0.1 240)"), "oklch(0.5 0.1 240)")
        self.assertAlmostEqual(swt._cbrt(-8.0), -2.0, places=9)

    def test_theme_to_web_entry_matches_t3_storage_schema(self):
        entry = swt.load_web_entry("antigravity")
        self.assertEqual(set(entry.keys()), {"id", "label", "appearance", "colors", "variants", "css"})
        self.assertEqual(entry["id"], "antigravity")
        self.assertEqual(entry["label"], "Antigravity")
        self.assertEqual(entry["appearance"], "dark")
        self.assertEqual(entry["colors"]["canvas"], "oklch(0.116334 0.00616 285.403)")
        self.assertEqual(entry["variants"]["light"]["canvas"], "oklch(1 0 0)")
        self.assertIn("--agy-fg", entry["css"])

    def test_sync_target_merges_in_python_and_preserves_other_themes(self):
        existing = [
            {"id": "custom-other", "label": "Other"},
            {"id": "antigravity", "label": "Old AGY", "css": "old"},
            {"id": "third-party", "label": "Third"},
        ]
        updates = [
            {"id": "antigravity", "label": "Antigravity", "css": "new"},
            {"id": "antigravity-high-contrast", "label": "Antigravity High Contrast", "css": "hc"},
        ]
        cdp = FakeCdpClient(json.dumps(existing))
        total = swt.sync_target(cdp, updates, active_theme="antigravity", reload_page=True)
        self.assertEqual(total, 4)
        self.assertEqual(cdp.reloaded, 1)
        stored = json.loads(cdp.storage[swt.STORAGE_THEMES_KEY])
        self.assertEqual(
            [item["id"] for item in stored],
            ["custom-other", "antigravity", "third-party", "antigravity-high-contrast"],
        )
        self.assertEqual(stored[1]["css"], "new")
        self.assertEqual(cdp.storage[swt.STORAGE_ACTIVE_KEY], "antigravity")

    def test_sync_target_fails_closed_on_corrupted_or_non_array_storage(self):
        updates = [{"id": "antigravity", "label": "Antigravity", "css": "new"}]
        for raw in ("{not valid json", '{"version":2,"themes":[]}', '"plain-string"'):
            with self.subTest(raw=raw):
                cdp = FakeCdpClient(raw)
                with self.assertRaises(swt.SyncError):
                    swt.sync_target(cdp, updates, active_theme=None, reload_page=True)
                self.assertEqual(cdp.writes, 0)
                self.assertEqual(cdp.reloaded, 0)
                self.assertEqual(cdp.storage[swt.STORAGE_THEMES_KEY], raw)

    def test_exact_origin_matching_rejects_lookalike_domains(self):
        expected = swt.normalize_origin("https://app.t3.codes")
        self.assertTrue(swt.url_matches_origin("https://app.t3.codes/", expected))
        self.assertTrue(swt.url_matches_origin("https://app.t3.codes/draft/123", expected))
        self.assertTrue(swt.url_matches_origin("https://app.t3.codes:443/draft/123", expected))
        for bad in (
            "https://app.t3.codes.example.invalid/",
            "http://app.t3.codes/",
            "https://app.t3.codes:8443/",
            "chrome://extensions/",
        ):
            with self.subTest(bad=bad):
                self.assertFalse(swt.url_matches_origin(bad, expected))

    def test_validate_loopback_ws_url_rejects_remote_hosts_and_bad_ports(self):
        self.assertEqual(
            swt.validate_loopback_ws_url("ws://127.0.0.1:9222/devtools/page/ABC"),
            ("127.0.0.1", 9222, "/devtools/page/ABC"),
        )
        for bad in (
            "ws://192.168.1.10:9222/devtools/page/ABC",
            "wss://127.0.0.1:9222/devtools/page/ABC",
            "ws://example.invalid:9222/devtools/page/ABC",
            "ws://127.0.0.1/devtools/page/ABC",
            "ws://127.0.0.1:99999/devtools/page/ABC",
            "ws://127.0.0.1:abc/devtools/page/ABC",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(swt.SyncError):
                    swt.validate_loopback_ws_url(bad)

    def test_loopback_opener_bypasses_proxies_and_handles_http_exceptions(self):
        with patch.dict("os.environ", {"HTTP_PROXY": "http://proxy.invalid:8080"}):
            opener = swt._loopback_opener()
            for handler in opener.handlers:
                if isinstance(handler, urllib.request.ProxyHandler):
                    self.assertEqual(handler.proxies, {})
            self.assertTrue(any(isinstance(h, swt._NoRedirectHandler) for h in opener.handlers))

        mock_opener = MagicMock()
        mock_opener.open.side_effect = http.client.BadStatusLine("not-http")
        with patch.object(swt, "_loopback_opener", return_value=mock_opener):
            with self.assertRaises(swt.SyncError):
                swt.discover_web_targets(port=9222)

    def test_websocket_frame_encode_and_decode_all_length_tiers(self):
        for size in (12, 300, 70_000):
            with self.subTest(size=size):
                payload = ("x" * size).encode("utf-8")
                encoded = swt._encode_ws_frame(payload)
                opcode, fin, decoded = swt._decode_ws_frame(FakeSocket(encoded))
                self.assertEqual(opcode, 0x1)
                self.assertTrue(fin)
                self.assertEqual(decoded, payload)

    def test_decode_unmasked_server_frame_and_prefetched_buffer(self):
        payload = b"a" * 200
        frame = bytes([0x81, 126]) + struct.pack("!H", len(payload)) + payload
        opcode, fin, decoded = swt._decode_ws_frame(FakeSocket(frame))
        self.assertEqual((opcode, fin, decoded), (0x1, True, payload))

        small = b'{"id":1,"result":{}}'
        small_frame = bytes([0x81, len(small)]) + small
        buf = bytearray(small_frame[:6])
        opcode, fin, decoded = swt._decode_ws_frame(FakeSocket(small_frame[6:]), buf)
        self.assertEqual((opcode, fin, decoded), (0x1, True, small))
        self.assertEqual(len(buf), 0)

    def test_cdp_send_rejects_non_json_frame(self):
        client = object.__new__(swt.LoopbackCdpClient)
        client._next_id = 1
        client._sock = MagicMock()
        client._recv_message = MagicMock(return_value="not-json")
        with self.assertRaises(swt.SyncError):
            client.send("Runtime.evaluate", {"expression": "1"})

    def test_cli_if_open_skips_cleanly_when_cdp_unavailable(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", ["sync_web_theme.py", "--if-open"]),
            patch.object(swt, "discover_web_targets", side_effect=swt.SyncError("connection refused")),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = swt.main()
        self.assertEqual(code, 0)
        self.assertIn("skipped web sync", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_cli_dry_run_validates_without_opening_websocket(self):
        fake_targets = [{"url": "https://app.t3.codes/", "webSocketDebuggerUrl": "ws://127.0.0.1:9222/devtools/page/1"}]
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", ["sync_web_theme.py", "--dry-run"]),
            patch.object(swt, "discover_web_targets", return_value=fake_targets),
            patch.object(swt, "LoopbackCdpClient") as cdp_cls,
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = swt.main()
        self.assertEqual(code, 0, stderr.getvalue())
        self.assertIn("[dry-run]", stdout.getvalue())
        cdp_cls.assert_not_called()

    def test_cli_rejects_invalid_theme_id_or_missing_dist(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(swt, "DIST", Path(tmp)):
                stdout, stderr = io.StringIO(), io.StringIO()
                with (
                    patch.object(sys, "argv", ["sync_web_theme.py", "--themes", "antigravity"]),
                    contextlib.redirect_stdout(stdout),
                    contextlib.redirect_stderr(stderr),
                ):
                    code = swt.main()
                self.assertEqual(code, 1)
                self.assertIn("not found", stderr.getvalue())

        for bad_args, expected in (
            (["--themes", "../evil"], "theme id"),
            (["--themes", "dark"], "reserved"),
            (["--themes", "antigravity", "--set", "antigravity-high-contrast"], "must be included"),
        ):
            with self.subTest(bad_args=bad_args):
                stdout, stderr = io.StringIO(), io.StringIO()
                with (
                    patch.object(sys, "argv", ["sync_web_theme.py", *bad_args]),
                    contextlib.redirect_stdout(stdout),
                    contextlib.redirect_stderr(stderr),
                ):
                    code = swt.main()
                self.assertEqual(code, 1)
                self.assertIn(expected, stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
