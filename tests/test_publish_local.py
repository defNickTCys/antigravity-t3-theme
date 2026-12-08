"""Regression tests for byte validation and atomic local publishing."""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build
import publish_local


class ThemeIdTests(unittest.TestCase):
    def test_shared_validator_and_valid_ids(self):
        self.assertIs(publish_local.validate_theme_id, build.validate_theme_id)
        for theme_id in ("antigravity", "multi-word-theme", "0", "a", "a" * 48, "8-bit"):
            with self.subTest(theme_id=theme_id):
                self.assertIsNone(build.validate_theme_id(theme_id))

    def test_invalid_ids(self):
        for theme_id in ("", "a" * 49, "Upper", "with_underscore", "two words", "a\n",
                         "álpha", "../theme", "theme/other", r"theme\other", "-theme", "."):
            with self.subTest(theme_id=theme_id):
                self.assertIsNotNone(build.validate_theme_id(theme_id))

    def test_reserved_ids(self):
        for theme_id in ("system", "light", "dark", "con", "prn", "aux", "nul", "com1", "lpt9"):
            with self.subTest(theme_id=theme_id):
                self.assertIn("reserved", build.validate_theme_id(theme_id))


class PublishTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.default = self.root / "default-themes"
        self.custom = self.root / "custom-themes"
        self.src = self.root / "dist" / "env" / "test-theme.json"
        self.src.parent.mkdir(parents=True)
        self.dest = self.default / self.src.name
        self.theme = {
            "name": "Test 💡",
            "appearance": "dark",
            "colors": {"canvas": "#050507"},
            "variants": {"light": {"canvas": "#ffffff"}},
            "css": ":root { color: white; }\n",
        }
        self.payload = json.dumps(self.theme, ensure_ascii=False, indent=2).replace("\n", "\r\n").encode("utf-8")
        self.src.write_bytes(self.payload)
        paths = patch.multiple(publish_local, ROOT=self.root, DEFAULT_DIR=self.default)
        paths.start()
        self.addCleanup(paths.stop)

    def run_publish(self, *args, theme_id="test-theme"):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", ["publish_local.py", "--theme", theme_id, *args]),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            status = publish_local.main()
        return status, stdout.getvalue(), stderr.getvalue()

    def test_invalid_id_is_rejected_before_reading(self):
        with patch.object(Path, "read_bytes", side_effect=AssertionError("invalid ID reached filesystem")):
            status, _, errors = self.run_publish(theme_id="../test-theme")
        self.assertEqual(status, 1)
        self.assertIn("theme id", errors)

    def test_missing_artifact(self):
        self.src.unlink()
        status, _, errors = self.run_publish()
        self.assertEqual(status, 1)
        self.assertIn("not found", errors)
        self.assertFalse(self.default.exists())

    def test_malformed_artifact(self):
        for payload in (b"{", b"\xff"):
            with self.subTest(payload=payload):
                self.src.write_bytes(payload)
                status, _, errors = self.run_publish()
                self.assertEqual(status, 1)
                self.assertIn("invalid JSON", errors)
                self.assertFalse(self.default.exists())

    def test_rejects_non_object_and_every_missing_field(self):
        cases = [[], None, "str", *({k: v for k, v in self.theme.items() if k != missing}
                                     for missing in self.theme)]
        for case in cases:
            with self.subTest(case=case):
                self.src.write_text(json.dumps(case), encoding="utf-8")
                status, _, errors = self.run_publish()
                self.assertEqual(status, 1)
                self.assertIn("environment theme", errors)
                self.assertFalse(self.default.exists())

    def test_rejects_incorrect_field_types(self):
        replacements = {
            "name": " ",
            "appearance": "system",
            "colors": {"text": 42},
            "variants": {"light": []},
            "css": [],
        }
        for field, value in replacements.items():
            with self.subTest(field=field):
                self.src.write_text(json.dumps(dict(self.theme, **{field: value})), encoding="utf-8")
                status, _, errors = self.run_publish()
                self.assertEqual(status, 1)
                self.assertIn(field, errors)
                self.assertFalse(self.default.exists())

    def test_dry_run_validates_and_skips_directory_and_cli(self):
        with (
            patch.object(publish_local.shutil, "which") as which,
            patch.object(publish_local.subprocess, "call") as call,
        ):
            status, output, errors = self.run_publish("--set", "--dry-run")
        self.assertEqual(status, 0, errors)
        self.assertIn("would publish", output)
        self.assertFalse(self.default.exists())
        which.assert_not_called()
        call.assert_not_called()

        self.src.write_bytes(b"[]")
        status, _, errors = self.run_publish("--dry-run")
        self.assertEqual(status, 1)
        self.assertIn("must be a JSON object", errors)

    def test_isolated_cli_dry_run_leaves_checkout_untouched(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("build.py", "publish_local.py"):
            shutil.copyfile(build.ROOT / "scripts" / name, scripts / name)
        before = {path for path in self.root.rglob("*")}
        result = subprocess.run(
            [sys.executable, "-I", "-X", "utf8", str(scripts / "publish_local.py"),
             "--theme", "test-theme", "--themes-dir", str(self.custom), "--dry-run"],
            cwd=self.root, text=True, encoding="utf-8", capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("would publish", result.stdout)
        self.assertEqual(set(self.root.rglob("*")), before)
        self.assertEqual(self.src.read_bytes(), self.payload)

    def test_atomic_replace_publishes_exact_validated_bytes(self):
        self.default.mkdir()
        self.dest.write_bytes(b"previous")
        replace = publish_local.os.replace

        def swap_file(temp, dest):
            self.assertEqual(dest, self.dest)
            self.assertEqual(temp.parent, self.default)
            self.assertNotEqual(temp, dest)
            self.assertEqual(dest.read_bytes(), b"previous")
            self.assertEqual(temp.read_bytes(), self.payload)
            replace(temp, dest)

        # Change the source immediately after reading to catch validation/publish races.
        read_bytes = Path.read_bytes
        reads = []

        def read(path):
            payload = read_bytes(path)
            if path == self.src:
                reads.append(path)
                path.write_bytes(b"invalid replacement")
            return payload

        with (
            patch.object(Path, "read_bytes", read),
            patch.object(publish_local.os, "replace", side_effect=swap_file) as swap,
        ):
            status, _, errors = self.run_publish()
        self.assertEqual(status, 0, errors)
        self.assertEqual(reads, [self.src])
        swap.assert_called_once()
        self.assertEqual(self.dest.read_bytes(), self.payload)
        self.assertEqual(list(self.default.iterdir()), [self.dest])

    def test_retries_transient_permission_error(self):
        replace = publish_local.os.replace
        attempts = []

        def replace_after_retry(temp, dest):
            attempts.append(temp)
            if len(attempts) == 1:
                raise PermissionError("temporarily locked")
            replace(temp, dest)

        with (
            patch.object(publish_local.os, "replace", side_effect=replace_after_retry),
            patch.object(publish_local.time, "sleep") as sleep,
        ):
            status, _, errors = self.run_publish()
        self.assertEqual(status, 0, errors)
        self.assertEqual(len(attempts), 2)
        self.assertEqual(attempts[0], attempts[1])
        sleep.assert_called_once_with(0.12)
        self.assertEqual(self.dest.read_bytes(), self.payload)
        self.assertEqual(list(self.default.iterdir()), [self.dest])

    def test_failed_replace_preserves_old_file_and_cleans_temp(self):
        self.default.mkdir()
        self.dest.write_bytes(b"previous")
        for error, retries in ((PermissionError("locked"), 5), (OSError("failed"), 1)):
            with self.subTest(error=error):
                with (
                    patch.object(publish_local.os, "replace", side_effect=error) as replace,
                    patch.object(publish_local.time, "sleep") as sleep,
                ):
                    status, _, errors = self.run_publish()
                self.assertEqual(status, 1)
                self.assertIn("cannot publish", errors)
                self.assertEqual(replace.call_count, retries)
                self.assertEqual(sleep.call_count, retries - 1)
                self.assertEqual(list(self.default.iterdir()), [self.dest])
                self.assertEqual(self.dest.read_bytes(), b"previous")

    def test_custom_directory_is_usable_but_rejects_set(self):
        with patch.object(publish_local.subprocess, "call") as call:
            status, _, errors = self.run_publish("--themes-dir", str(self.custom), "--set")
            self.assertEqual(status, 1)
            self.assertIn("--set cannot be combined with a custom --themes-dir", errors)
            self.assertFalse(self.custom.exists())
            status, _, errors = self.run_publish("--themes-dir", str(self.custom))
        self.assertEqual(status, 0, errors)
        call.assert_not_called()
        self.assertEqual((self.custom / self.src.name).read_bytes(), self.payload)

    def test_propagates_t3_cli_exit_code_after_publishing(self):
        def cli(argv):
            self.assertEqual(argv, ["t3", "theme", "set", "test-theme"])
            self.assertEqual(self.dest.read_bytes(), self.payload)
            return 23

        with (
            patch.object(publish_local.shutil, "which", return_value="t3"),
            patch.object(publish_local.subprocess, "call", side_effect=cli) as call,
        ):
            status, _, errors = self.run_publish("--set")
        self.assertEqual(status, 23, errors)
        call.assert_called_once()

    def test_missing_cli_is_reported_after_publishing(self):
        with patch.object(publish_local.shutil, "which", return_value=None):
            status, _, errors = self.run_publish("--set")
        self.assertEqual(status, 1)
        self.assertIn("not found on PATH", errors)
        self.assertEqual(self.dest.read_bytes(), self.payload)

    def test_cli_launch_oserror_is_reported_after_publishing(self):
        with (
            patch.object(publish_local.shutil, "which", return_value="t3"),
            patch.object(publish_local.subprocess, "call", side_effect=OSError("missing binary")),
        ):
            status, _, errors = self.run_publish("--set")
        self.assertEqual(status, 1)
        self.assertIn("failed to launch", errors)
        self.assertEqual(self.dest.read_bytes(), self.payload)
