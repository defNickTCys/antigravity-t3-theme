"""Regression tests for the standalone theme builder."""
from __future__ import annotations

import contextlib
import io
import json
import re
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
        self.assertEqual(built["css"].splitlines(), [f".{name}{{color:red}}" for name in expected])

    def test_explicit_manifest_preserves_order(self):
        self.install_modules()
        self.spec["css_modules"] = ["05-controls", "00-tokens"]
        self.write_spec()
        status, _, errors = self.run_build("--strict")
        self.assertEqual(status, 0, errors)
        built = build.read_json(self.dist / "env" / "antigravity.json")
        self.assertEqual(built["css"].splitlines(), [".05-controls{color:red}", ".00-tokens{color:red}"])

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


class CssCompactionTests(unittest.TestCase):
    def assertCompacts(self, cases):
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(build.compact_css(source), expected)
                self.assertEqual(build.compact_css(expected), expected)

    def test_redundant_whitespace_and_comments_are_removed(self):
        self.assertCompacts({
            "/* header */\n\n.a ,\n.b > .c + .d ~ .e {\n  color : red ;\n  margin: 0 auto;\n}\n":
                ".a,.b>.c+.d~.e{color:red;margin:0 auto}",
            ".a { color: red !important; }": ".a{color:red!important}",
            ".a { color: rgb( 0 , 0 , 0 ); }": ".a{color:rgb(0,0,0)}",
            ":is( .a , .b ):has( > .c ) { top: 0 }": ":is(.a,.b):has(>.c){top:0}",
            ".a { b: c;; /* trailing */ }": ".a{b:c}",
            "0% , 50% { opacity : 1 }": "0%,50%{opacity:1}",
            "@layer a , b;\n.a { }": "@layer a,b;.a{}",
            "/* only a comment */\n": "",
        })

    def test_math_functions_keep_operator_spacing(self):
        self.assertCompacts({
            ".a { width: calc( 100% - ( 2px + var( --gap , 1px ) ) * -1 ); }":
                ".a{width:calc(100% - (2px + var(--gap,1px)) * -1)}",
            ".a { width: calc((1px + 2px) - (-3px) + +4px / 2); }":
                ".a{width:calc((1px + 2px) - (-3px) + +4px / 2)}",
            ".a { height: min( 136px , 28vh ); width: max(1px + 1em, 2px - 1em); }":
                ".a{height:min(136px,28vh);width:max(1px + 1em,2px - 1em)}",
            ".a { font-size: clamp(1rem, calc(1rem + (2vw - 4px)), 3rem); }":
                ".a{font-size:clamp(1rem,calc(1rem + (2vw - 4px)),3rem)}",
            "@media (min-width: calc(40em + 1px)) { .a { top: 0 } }":
                "@media (min-width: calc(40em + 1px)){.a{top:0}}",
            "li:nth-child( 2n + 1 ) { top: 0 }": "li:nth-child(2n + 1){top:0}",
        })

    def test_semicolon_is_removed_only_before_closing_brace(self):
        self.assertCompacts({
            ".a {\n  color: red;\n  &:hover { top: 0; };\n}": ".a{color:red;&:hover{top:0}}",
            ".a { color: red; & input { top: 0; } }": ".a{color:red;& input{top:0}}",
            ".a { color: red; .b { top: 0; } }": ".a{color:red;.b{top:0}}",
            ".a { color: red; @media (forced-colors: active) { color: CanvasText; } }":
                ".a{color:red;@media (forced-colors: active){color:CanvasText}}",
            ".a { top: 0; @supports (display: grid) { & > * { top: 1px; } } left: 0; }":
                ".a{top:0;@supports (display: grid){&>*{top:1px}}left:0}",
            "@layer base { .a { top: 0; } }": "@layer base{.a{top:0}}",
        })

    def test_descendant_combinators_are_preserved(self):
        selectors = (
            ":root:root:root :is(a) :is(b)", ":is(a) [data-a]", ":is(a) .b", ":is(a) #c",
            ":is(a) :hover", ":is(a) *", ":is(a) &", ":is(a) div", "[data-a] [data-b]",
            "[data-a] .b", "[data-a] #c", "[data-a] :focus", "[data-a] *", "[data-a] &",
            "[data-a] svg", "& [data-a]", "& .b", "& #c", "& :focus", "& *", "& &", "& input",
        )
        self.assertCompacts({f"{s} {{ top: 0 }}": f"{s}{{top:0}}" for s in selectors})
        self.assertCompacts({
            ".a\n\t.b /* x */ .c { top: 0 }": ".a .b .c{top:0}",
            ".a { & .b, & > .c { top: 0 } }": ".a{& .b,&>.c{top:0}}",
            ".a { &, &::before { top: 0 } }": ".a{&,&::before{top:0}}",
        })

    def test_at_rule_keyword_spacing_is_preserved(self):
        self.assertCompacts({
            "@media (forced-colors: active) { a { top: 0 } }":
                "@media (forced-colors: active){a{top:0}}",
            "@media screen and (min-width: 640px) , print { a { top: 0 } }":
                "@media screen and (min-width: 640px),print{a{top:0}}",
            "@media not ( hover ) { a { top: 0 } }": "@media not (hover){a{top:0}}",
            "@supports not (selector(a :hover)) { a { top: 0 } }":
                "@supports not (selector(a :hover)){a{top:0}}",
            "@supports (top: 0) or (not (left: 0)) { a { top: 0 } }":
                "@supports (top: 0) or (not (left: 0)){a{top:0}}",
            "@container (max-width: 480px) { a { top: 0 } }":
                "@container (max-width: 480px){a{top:0}}",
        })

    def test_strings_and_data_urls_are_preserved_verbatim(self):
        data = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' "
                "viewBox='0 0 24 24'%3E%3Cpath d='M1 2 , 3 ; { } /* x */'/%3E%3C/svg%3E\")")
        self.assertCompacts({
            f".a {{ --agy-icon: {data}; }}": f".a{{--agy-icon:{data}}}",
            f".a {{ mask-image: {data} ; }}": f".a{{mask-image:{data}}}",
            ".a { mask: url( 'data:image/svg+xml,<svg a=\"b\"> </svg>' ) }":
                ".a{mask:url('data:image/svg+xml,<svg a=\"b\"> </svg>')}",
            ".a { mask: URL(data:text/plain,a//*b*/,c) }": ".a{mask:URL(data:text/plain,a//*b*/,c)}",
            r""".a::after { content: "  a , b ; } /* c */ \" d  " ; }""":
                r""".a::after{content:"  a , b ; } /* c */ \" d  "}""",
        })

    def test_plain_identifier_attribute_values_are_unquoted(self):
        self.assertCompacts({
            '[data-slot="button"] { top: 0 }': "[data-slot=button]{top:0}",
            '[ class ~= "foo_1" ] { top: 0 }': "[class~=foo_1]{top:0}",
            "[data-x='-ok'] { top: 0 }": "[data-x=-ok]{top:0}",
            '[a|="en"][b^="_c"][d$="E-f"][g*="h"] { top: 0 }': "[a|=en][b^=_c][d$=E-f][g*=h]{top:0}",
            ':not([data-slot="group"] > *) { top: 0 }': ":not([data-slot=group]>*){top:0}",
            '.a { & > [data-slot="kbd"] { top: 0 } }': ".a{&>[data-slot=kbd]{top:0}}",
        })

    def test_unsafe_attribute_values_keep_quotes(self):
        values = ('"group/details-split"', '"0"', '"123"', '"-1"', '"-1px"', '"a b"', '""',
                  '"--prefix"', '"--agy"', '"-"', '"a.b"', '"a:b"', r'"a\62"', '"é"')
        self.assertCompacts({f"[data-x={v}] {{ top: 0 }}": f"[data-x={v}]{{top:0}}" for v in values})
        self.assertCompacts({
            f'[data-x="foo" {flag}] {{ top: 0 }}': f'[data-x="foo" {flag}]{{top:0}}'
            for flag in "iIsS"
        })
        self.assertCompacts({
            '[data-x="foo"i] { top: 0 }': '[data-x="foo"i]{top:0}',
            '.a { content: "[b=\\"c\\"]"; --agy-q: [data-x="foo"]; }':
                '.a{content:"[b=\\"c\\"]";--agy-q:[data-x="foo"]}',
        })

    def test_hex_escapes_keep_their_whitespace_terminator(self):
        self.assertCompacts({
            r".a\2f a { top: 0 }": r".a\2f a{top:0}",
            r".a\00002fa { top: 0 }": r".a\00002fa{top:0}",
            r".\2f  a { top: 0 }": r".\2f  a{top:0}",
            r".a\2f  > b { top: 0 }": r".a\2f >b{top:0}",
            r".a { content: \41 ; }": r".a{content:\41 }",
            r".a\ { top: 0 }": r".a\ {top:0}",
            r".a\2f/**/ b { top: 0 }": r".a\2f/**/ b{top:0}",
        })

    def test_comment_removal_never_fuses_tokens(self):
        self.assertCompacts({
            ".a { margin: 1px/**/2px; }": ".a{margin:1px/**/2px}",
            ".a { top: x/**/(1); }": ".a{top:x/**/(1)}",
            ".a/**/{ top:/**/0 }": ".a{top:0}",
        })
        css = build.compact_css(".a { mask: u/**/rl(theme.png); }")
        self.assertTrue(any("url()" in error for error in build.validate_css(css)))

    def test_custom_properties_are_preserved(self):
        self.assertCompacts({
            ":root {\n  --agy-well-inset: inset 0 1px 0 rgb(0 0 0 / 0.2) ,\n    0 0 #0000;\n}":
                ":root{--agy-well-inset:inset 0 1px 0 rgb(0 0 0 / 0.2) , 0 0 #0000}",
            ".a { --agy-line : var( --agy-a , var(--agy-b) ) !important ; }":
                ".a{--agy-line:var( --agy-a , var(--agy-b) ) !important}",
            ".a { --agy-w: calc(1px + (2px - 3px)); }": ".a{--agy-w:calc(1px + (2px - 3px))}",
            ".a { --agy-empty: ; --agy-block: { a : b; }; top: 0; }":
                ".a{--agy-empty: ;--agy-block:{ a : b; };top:0}",
        })

    def test_output_is_identical_for_lf_and_crlf_sources(self):
        source = '/* a\n b */\n.a\n.b {\n  --agy-x: 1px\n    2px;\n  content: "x\\\ny";\n}\n'
        expected = '.a .b{--agy-x:1px 2px;content:"x\\\ny"}'
        for newline in ("\n", "\r\n", "\r"):
            with self.subTest(newline=newline):
                self.assertEqual(build.compact_css(source.replace("\n", newline)), expected)

    def test_unterminated_comment_or_string_is_rejected(self):
        for css in (".a { top: 0 } /* open", '.a { content: "open }\n.b { top: 0 }', ".a \\\n{}"):
            with self.subTest(css=css), self.assertRaisesRegex(build.BuildError, "unterminated"):
                build.compact_css(css)

    def test_repository_modules_compile_and_validate(self):
        css = build.load_css(build.DEFAULT_CSS_MODULES)
        self.assertEqual(css, build.load_css(build.DEFAULT_CSS_MODULES))
        self.assertEqual(build.validate_css(css), [])
        self.assertEqual("".join(f"{build.compact_css(line)}\n" for line in css.splitlines()), css)
        sources = "\n".join(
            build.strip_css_comments((build.STYLES / f"{name}.css").read_text(encoding="utf-8"))
            for name in build.DEFAULT_CSS_MODULES
        )
        self.assertLess(len(css), len(sources))
        for pattern in (rf"url\((?:{build.CSS_STRING})\)", r"--agy-[\w-]+(?=\s*:)"):
            with self.subTest(pattern=pattern):
                found = re.findall(pattern, sources)
                self.assertTrue(found)
                self.assertEqual(re.findall(pattern, css), found)

    def test_issue_8_parity_selectors_budget_and_zero_hex_colors(self):
        css = build.load_css(build.DEFAULT_CSS_MODULES)
        units = len(css.encode("utf-16-le")) // 2
        self.assertLessEqual(
            units,
            build.MAX_CSS,
            f"compiled CSS exceeded T3 Code {build.MAX_CSS:,} UTF-16 contract: {units}",
        )

        # No hardcoded hex colors in UI CSS modules (01-diff-colors owns semantic diff hexes).
        hex_re = re.compile(r"#[0-9a-fA-F]{3,8}\b")
        for module in build.DEFAULT_CSS_MODULES:
            if module == "01-diff-colors":
                continue
            raw = build.strip_css_comments((build.STYLES / f"{module}.css").read_text(encoding="utf-8"))
            found = hex_re.findall(raw)
            self.assertEqual(found, [], f"unexpected hardcoded hex color(s) in {module}.css: {found}")

        # Verify FR-2.1 (T3 Code's own brand mark), FR-2.2 (composer 21px/20px, focus,
        # 34px attachment cards of every type, one-line editor, 28px send, context row),
        # and FR-2.3 (grouped-by-project sidebar).
        for snippet in (
            # Route-agnostic brand selector: Web and Electron use different home hrefs.
            "a:has(>span>svg[aria-label=T3]){",
            "--agy-radius-composer:21px",
            "--agy-radius-composer-inner:20px",
            "&:focus-within [data-chat-composer-main-surface]",
            "[data-chat-composer-body]{padding:11px 11px 10px!important;",
            "& .composer-tiptap{min-height:calc(1lh + 8px)}",
            "&.h-16{width:34px!important;height:34px!important;",
            "&>.mb-3.flex-col{flex-flow:row wrap;&>div{position:relative;height:34px;",
            "& .snap-start>.right-1>button,",
            "width:16px!important;height:16px!important;",
            ".node-composer-context-reference{--context-chip-file:var(--agy-fg);& [data-slot=context-chip]",
            "&:has(.text-3xs){height:22px;",
            '[data-chat-composer-actions=right] button:is([class~=bg-message-action],'
            '[class~="bg-destructive/90"])[class~="sm:w-8"]{width:28px!important;height:28px!important}',
            'button[class~=bg-message-action]>svg[viewBox="0 0 14 14"]:not(.animate-spin){',
            "[data-slot=composer-shell] [data-slot=composer-context-strip]{background:transparent!important;",
            "gap:2px;color:color-mix(in srgb,var(--agy-fg) 72%,transparent);",
            "& button{height:28px;font-size:14px;",
            "[data-testid=sidebar-project-folder]",
            "[data-sidebar-row][aria-current]:not([aria-current=false])",
            "&:is([data-workspace-area=panel])::after{z-index:40}",
        ):
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, css)

        # The Antigravity header emblem is gone and no selector depends on Web-only link targets.
        for snippet in ("--agy-mark", 'a[href="/"]', "a[href=", "forced-color-adjust:none"):
            with self.subTest(absent=snippet):
                self.assertNotIn(snippet, css)

        # The measured composer form keeps T3's own box.
        self.assertNotRegex(css, r"\[data-chat-composer-form\][^{}]*\{[^{}]*(?<![-\w])(?:padding|height)\s*:")

        # Ensure :root:not(.dark) does not clobber High Contrast --agy-row-selected-shadow.
        tokens_css = build.compact_css((build.STYLES / "00-tokens.css").read_text(encoding="utf-8"))
        light_block = tokens_css.split(":root:not(.dark){", 1)[1]
        self.assertNotIn("--agy-row-selected-shadow", light_block)
