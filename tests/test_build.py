"""Regression tests for the standalone theme builder."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build


class BuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.palettes = root / "palettes"
        self.styles = root / "styles"
        self.dist = root / "dist"
        self.palettes.mkdir()
        self.styles.mkdir()
        self.spec = build.read_json(build.PALETTES / "antigravity.json")
        self.palette = self.palettes / "antigravity.json"
        self.write_spec()
        paths = patch.multiple(
            build, PALETTES=self.palettes, STYLES=self.styles, DIST=self.dist,
        )
        paths.start()
        self.addCleanup(paths.stop)

    def write_spec(self):
        self.palette.write_text(json.dumps(self.spec) + "\n", encoding="utf-8", newline="\n")

    def install_modules(self):
        for name in build.DEFAULT_CSS_MODULES:
            (self.styles / f"{name}.css").write_text(f".{name} {{ color: red; }}\n", encoding="utf-8")

    def run_build(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", ["build.py", *args]),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            status = build.main()
        return status, stdout.getvalue(), stderr.getvalue()

    def test_default_manifest_and_compiled_order(self):
        expected = (
            "00-tokens", "01-diff-colors", "02-workspace", "03-composer", "04-chat",
            "05-controls", "06-overlays", "07-settings", "08-chrome-details",
            "icons", "windows", "linux", "09-accessibility",
        )
        self.assertEqual(build.DEFAULT_CSS_MODULES, expected)
        for name in ("antigravity", "antigravity-high-contrast"):
            with self.subTest(theme=name):
                spec = build.read_json(build.ROOT / "src" / "palettes" / f"{name}.json")
                self.assertNotIn("css_modules", spec)
        self.install_modules()
        status, _, errors = self.run_build("--strict")
        self.assertEqual(status, 0, errors)
        built = build.read_json(self.dist / "env" / "antigravity.json")
        self.assertEqual(built["css"].splitlines(), [f".{name} {{ color: red; }}" for name in expected])

    def test_explicit_manifest_preserves_order(self):
        self.install_modules()
        self.spec["css_modules"] = ["05-controls", "00-tokens"]
        self.write_spec()
        status, _, errors = self.run_build("--strict")
        self.assertEqual(status, 0, errors)
        built = build.read_json(self.dist / "env" / "antigravity.json")
        self.assertEqual(built["css"].splitlines(), [".05-controls { color: red; }", ".00-tokens { color: red; }"])

    def test_explicit_manifest_rejects_invalid_entries(self):
        cases = [
            ("00-tokens", "must be a list"),
            (None, "must be a list"),
            (["../outside"], "invalid CSS module name"),
            (["00-tokens.css"], "invalid CSS module name"),
            ([123], "invalid CSS module name"),
            (["00-tokens", "00-tokens"], "duplicate CSS module: 00-tokens"),
            (["does-not-exist"], "missing CSS module: does-not-exist.css"),
        ]
        for value, message in cases:
            with self.subTest(value=value):
                self.spec["css_modules"] = value
                self.write_spec()
                status, _, errors = self.run_build("--check")
                self.assertEqual(status, 1)
                self.assertIn(message, errors)
                self.assertFalse(self.dist.exists())

    def test_default_manifest_reports_missing_module(self):
        self.install_modules()
        (self.styles / "09-accessibility.css").unlink()
        status, _, errors = self.run_build("--check")
        self.assertEqual(status, 1)
        self.assertIn("missing CSS module: 09-accessibility.css", errors)

    def test_deterministic_lf_artifacts_from_lf_and_crlf_sources(self):
        self.install_modules()
        tokens = self.styles / "00-tokens.css"
        tokens.write_bytes(b"/* header */\n\n.x {\n  color: red;  \n}\n")
        snapshots = []
        for newline in (b"\n", b"\r\n"):
            with self.subTest(newline=newline):
                for path in (self.palette, tokens):
                    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", newline))
                status, _, errors = self.run_build("--strict")
                self.assertEqual(status, 0, errors)
                snapshots.append({p.relative_to(self.dist): p.read_bytes()
                                  for p in self.dist.rglob("*") if p.is_file()})
                self.assertTrue(snapshots[-1])
                for payload in snapshots[-1].values():
                    self.assertNotIn(b"\r", payload)
                    self.assertTrue(payload.endswith(b"\n"))
        self.assertEqual(*snapshots)

    def test_check_creates_nothing_and_preserves_existing_artifacts(self):
        self.install_modules()
        status, _, errors = self.run_build("--check", "--strict")
        self.assertEqual(status, 0, errors)
        self.assertFalse(self.dist.exists())

        self.dist.mkdir()
        sentinel = self.dist / "contrast-report.md"
        sentinel.write_bytes(b"existing\r\n")
        before = sentinel.stat().st_mtime_ns, sentinel.read_bytes()
        status, _, errors = self.run_build("--check", "--strict")
        self.assertEqual(status, 0, errors)
        self.assertEqual(list(self.dist.iterdir()), [sentinel])
        self.assertEqual((sentinel.stat().st_mtime_ns, sentinel.read_bytes()), before)

    def test_strict_contrast_rejects_failure_on_strong_tint_only(self):
        self.install_modules()
        self.spec["colors"]["surfaceOverlay"] = "#383838"
        self.write_spec()

        checks = [result for _, _, _, result in build.focus_checks(self.spec["colors"], "dark")]
        self.assertGreaterEqual(min(checks[:-1]), 3.0)
        self.assertAlmostEqual(checks[-1], 2.9143, places=4)
        status, _, errors = self.run_build("--check", "--strict")
        self.assertEqual(status, 1)
        self.assertIn("Focus ring on surfaceOverlay + 11% text", errors)
        self.assertFalse(self.dist.exists())
        status, stdout, errors = self.run_build("--check")
        self.assertEqual(status, 0, errors)
        self.assertIn("1 contrast warning(s)", stdout)

    def test_strict_contrast_rejects_unverifiable_or_translucent_ring(self):
        self.install_modules()
        for value in ("currentColor", "#2f71e3ef"):
            with self.subTest(value=value):
                self.spec["colors"]["focus"] = value
                self.write_spec()
                status, _, errors = self.run_build("--strict")
                self.assertEqual(status, 1)
                self.assertRegex(errors, r"Focus ring on canvas \| .* \| n/a \| 3.0 \| WARN")
                self.assertFalse(self.dist.exists())

    def test_artifact_contract(self):
        self.install_modules()
        status, _, errors = self.run_build("--strict")
        self.assertEqual(status, 0, errors)
        theme = build.read_json(self.dist / "antigravity.t3-theme.json")
        env = build.read_json(self.dist / "env" / "antigravity.json")
        self.assertEqual(theme["version"], 1)
        self.assertEqual(theme["id"], "antigravity")
        self.assertEqual(theme["syntax"], self.spec["syntax"])
        self.assertEqual(set(env), {"name", "appearance", "colors", "variants", "css"})
        self.assertEqual(env, {key: theme[key] for key in env})

    def test_build_uses_shared_theme_id_rules(self):
        for theme_id in ("system", "light", "dark", "con", "nul", "com1", "lpt1", "x" * 49, "../other"):
            with self.subTest(theme_id=theme_id):
                self.spec["id"] = theme_id
                self.write_spec()
                status, _, errors = self.run_build("--check")
                self.assertEqual(status, 1)
                self.assertIn(build.validate_theme_id(theme_id), errors)

    def test_invalid_syntax_reports_validation_error(self):
        self.install_modules()
        for bad_syntax, expected in (
            (None, "syntax must be an object"),
            ({"dark": []}, "syntax.dark: must be an object"),
            ({"sepia": {}}, "syntax.sepia: only 'dark' or 'light' is allowed"),
            ({"dark": {"keyword": "#ffffff"}}, "syntax.dark.keyword: must be an object"),
        ):
            with self.subTest(bad_syntax=bad_syntax):
                self.spec["syntax"] = bad_syntax
                self.write_spec()
                status, _, errors = self.run_build("--check")
                self.assertEqual(status, 1)
                self.assertIn(expected, errors)


class CssValidationTests(unittest.TestCase):
    def test_utf16_budget_counts_astral_characters_twice(self):
        for units in (99_999, 100_000, 100_001):
            with self.subTest(units=units):
                css = "a" * (units - 2) + "\U0001f4a1"
                errors = build.validate_css(css)
                if units <= build.MAX_CSS:
                    self.assertEqual(errors, [])
                else:
                    self.assertEqual(errors, ["css is 100001 UTF-16 code units (max 100000)"])

    def test_forbidden_directives_and_external_urls(self):
        cases = {
            '@IMPORT "theme.css";': "@import",
            r'@\69mport "theme.css";': "@import",
            '.a { background: image-set("theme.png" 1x); }': "image-set()",
            '.a { background: -webkit-image-set("theme.png" 1x); }': "image-set()",
            '@font-face { src: src("font.woff2"); }': "src()",
            '.a { background: url("https://example.invalid/theme.png"); }': "url()",
            '.a { background: url(//example.invalid/theme.png); }': "url()",
            '.a { background: url(theme.png); }': "url()",
            r'.a { background: u\72l(theme.png); }': "url()",
            '.a { background: u/**/rl(theme.png); }': "url()",
        }
        for css, directive in cases.items():
            with self.subTest(css=css):
                self.assertTrue(any(directive in error for error in build.validate_css(css)))

    def test_allows_data_urls_and_fragment_urls(self):
        urls = ('url("data:image/svg+xml,%3Csvg%2F%3E")', "URL(data:image/png;base64,AA)",
                "url( #mask )", "url('#clip')")
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(build.validate_css(f".a {{ mask: {url}; }}"), [])

    def test_comment_stripping_preserves_quoted_css(self):
        css = r""".a { content: "/* literal */ \" quote @import fake"; } /* url(file.png) */"""
        self.assertEqual(
            build.strip_css_comments(css),
            r""".a { content: "/* literal */ \" quote @import fake"; }""",
        )
        self.assertEqual(build.validate_css(css), [])
