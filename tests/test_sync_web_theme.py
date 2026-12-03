"""Offline unit tests for scripts/sync_web_theme.py."""
from __future__ import annotations

import contextlib
import io
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_web_theme as swt  # noqa: E402


class FakeSocket:
    def __init__(self, data: bytes):
        self._buf = bytearray(data)

    def recv(self, size: int) -> bytes:
        out = bytes(self._buf[:size])
        del self._buf[:size]
        return out


class SyncWebThemeTests(unittest.TestCase):
    def test_hex_to_oklch_matches_t3_web_reference_values(self):
        # Reference values verified directly from app.t3.codes localStorage["t3code:themes:v1"].
        self.assertEqual(swt.hex_to_oklch("#050507"), "oklch(0.116334 0.00616 285.403)")
        self.assertEqual(swt.hex_to_oklch("#121116"), "oklch(0.181151 0.010246 294.525)")
        self.assertEqual(swt.hex_to_oklch("#1b1b22"), "oklch(0.225268 0.013504 285.265)")
        self.assertEqual(swt.hex_to_oklch("#ffffff"), "oklch(1 0 0)")
        self.assertEqual(swt.hex_to_oklch("#fff"), "oklch(1 0 0)")
        self.assertEqual(swt.hex_to_oklch("#000000"), "oklch(0 0 0)")
        self.assertTrue(swt.hex_to_oklch("#2f71e380").endswith("/ 0.502)"))
        self.assertEqual(swt.hex_to_oklch("oklch(0.5 0.1 240)"), "oklch(0.5 0.1 240)")

    def test_theme_to_web_entry_matches_t3_storage_schema(self):
        entry = swt.load_web_entry("antigravity")
        self.assertEqual(set(entry.keys()), {"id", "label", "appearance", "colors", "variants", "css"})
        self.assertEqual(entry["id"], "antigravity")
        self.assertEqual(entry["label"], "Antigravity")
        self.assertEqual(entry["appearance"], "dark")
        self.assertEqual(entry["colors"]["canvas"], "oklch(0.116334 0.00616 285.403)")
        self.assertEqual(entry["variants"]["light"]["canvas"], "oklch(1 0 0)")
        self.assertIn("--agy-fg", entry["css"])

    def test_merge_web_themes_preserves_other_themes_and_order(self):
        existing = [
            {"id": "custom-other", "label": "Other"},
            {"id": "antigravity", "label": "Old AGY", "css": "old"},
            {"id": "third-party", "label": "Third"},
        ]
        updates = [
            {"id": "antigravity", "label": "Antigravity", "css": "new"},
            {"id": "antigravity-high-contrast", "label": "Antigravity High Contrast", "css": "hc"},
        ]
        merged = swt.merge_web_themes(existing, updates)
        self.assertEqual(
            [item["id"] for item in merged],
            ["custom-other", "antigravity", "third-party", "antigravity-high-contrast"],
        )
        self.assertEqual(merged[1]["css"], "new")

    def test_validate_loopback_ws_url_rejects_remote_hosts(self):
        self.assertEqual(
            swt.validate_loopback_ws_url("ws://127.0.0.1:9222/devtools/page/ABC"),
            ("127.0.0.1", 9222, "/devtools/page/ABC"),
        )
        for bad in (
            "ws://192.168.1.10:9222/devtools/page/ABC",
            "wss://127.0.0.1:9222/devtools/page/ABC",
            "ws://example.invalid:9222/devtools/page/ABC",
            "ws://127.0.0.1/devtools/page/ABC",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(swt.SyncError):
                    swt.validate_loopback_ws_url(bad)

    def test_websocket_frame_encode_and_decode_all_length_tiers(self):
        for size in (12, 300, 70_000):
            with self.subTest(size=size):
                payload = ("x" * size).encode("utf-8")
                encoded = swt._encode_ws_frame(payload)
                opcode, fin, decoded = swt._decode_ws_frame(FakeSocket(encoded))
                self.assertEqual(opcode, 0x1)
                self.assertTrue(fin)
                self.assertEqual(decoded, payload)

    def test_decode_unmasked_server_frame_extended_length(self):
        payload = b"a" * 200
        frame = bytes([0x81, 126]) + struct.pack("!H", len(payload)) + payload
        opcode, fin, decoded = swt._decode_ws_frame(FakeSocket(frame))
        self.assertEqual((opcode, fin, decoded), (0x1, True, payload))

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

    def test_decode_reads_prefetched_handshake_buffer_first(self):
        payload = b'{"id":1,"result":{}}'
        frame = bytes([0x81, len(payload)]) + payload
        buf = bytearray(frame[:6])
        sock = FakeSocket(frame[6:])
        opcode, fin, decoded = swt._decode_ws_frame(sock, buf)
        self.assertEqual((opcode, fin, decoded), (0x1, True, payload))
        self.assertEqual(len(buf), 0)


if __name__ == "__main__":
    unittest.main()
