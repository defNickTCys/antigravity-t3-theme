"""Offline regression tests for Material Symbols icon CSS generation."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build
import generate_icons

ALL_MATERIAL_NAMES = sorted({
    *generate_icons.LUCIDE_TO_MATERIAL.values(),
    *(mat for _, mat, _ in generate_icons.CONTEXT_OVERRIDES),
})


def make_synthetic_bodies() -> dict[str, str]:
    """Build deterministic offline SVG bodies for every mapped Material glyph."""
    return {
        name: f'<path fill="currentColor" d="M0 0h{idx + 1}"/>'
        for idx, name in enumerate(ALL_MATERIAL_NAMES)
    }


def extract_base_rule_header(css: str) -> str:
    """Return the selector list of the shared mask base rule before `{`."""
    marker = "/* Shared mask base:"
    start = css.index(marker)
    after_comment = css.index("*/", start) + 2
    brace = css.index("{", after_comment)
    return css[after_comment:brace].strip()


class GenerateIconsTests(unittest.TestCase):
    def test_render_icons_css_is_deterministic_offline(self):
        bodies = make_synthetic_bodies()
        first = generate_icons.render_icons_css(bodies)
        second = generate_icons.render_icons_css(dict(reversed(list(bodies.items()))))
        self.assertEqual(first, second)
        self.assertEqual(build.validate_css(first), [])

    def test_guardrail_b3_composer_paperclip_omitted_from_base_sel(self):
        css = generate_icons.render_icons_css(make_synthetic_bodies())
        base_sel = extract_base_rule_header(css)

        paperclip_override = '[data-slot="composer-shell"] svg.lucide.lucide-paperclip'
        scroll_override = "[data-scroll-to-end] svg.lucide"

        self.assertNotIn(paperclip_override, base_sel)
        self.assertIn(scroll_override, base_sel)
        self.assertEqual(css.count(paperclip_override), 1)
        self.assertIn(f"{paperclip_override} {{ --agy-icon:", css)
        self.assertIn(f"{scroll_override} {{ --agy-icon:", css)

        # Also verify the checked-in generated file obeys Guardrail B3.
        checked_in = generate_icons.OUT_CSS.read_text(encoding="utf-8")
        checked_in_base = extract_base_rule_header(checked_in)
        self.assertNotIn(paperclip_override, checked_in_base)
        self.assertIn(scroll_override, checked_in_base)
        self.assertEqual(checked_in.count(paperclip_override), 1)

    def test_guardrail_b4_svg_data_uri_omits_fill_without_double_space(self):
        uri = generate_icons.svg_data_uri('<path fill="currentColor" d="M1 2h3"/>')
        self.assertTrue(uri.startswith('url("data:image/svg+xml,'))
        self.assertTrue(uri.endswith('")'))
        self.assertNotIn("fill=", uri)
        self.assertNotIn("%23000", uri)
        self.assertIn("%3Cpath d='M1 2h3'/%3E", uri)
        self.assertNotIn("%3Cpath  d=", uri)

        css = generate_icons.render_icons_css(make_synthetic_bodies())
        self.assertNotIn("fill=", css)
        for longhand in (
            "background-color: currentColor;",
            "-webkit-mask-image: var(--agy-icon);",
            "mask-image: var(--agy-icon);",
            "-webkit-mask-position: center;",
            "mask-position: center;",
            "-webkit-mask-repeat: no-repeat;",
            "mask-repeat: no-repeat;",
            "-webkit-mask-size: contain;",
            "mask-size: contain;",
        ):
            self.assertIn(longhand, css)

    def test_single_nested_lucide_is_selector_and_forced_colors_nesting(self):
        lucide_is = (
            "svg.lucide:is("
            + ",".join(f".lucide-{n}" for n in sorted(generate_icons.LUCIDE_TO_MATERIAL))
            + ")"
        )
        rendered = generate_icons.render_icons_css(make_synthetic_bodies())
        checked_in = generate_icons.OUT_CSS.read_text(encoding="utf-8")

        for label, css in (("rendered", rendered), ("checked-in", checked_in)):
            with self.subTest(source=label):
                self.assertEqual(css.count(lucide_is), 1)
                self.assertRegex(css, re.compile(r"& > \* \{\s*display: none !important;\s*\}"))
                self.assertRegex(
                    css,
                    re.compile(
                        r"@media \(forced-colors: active\) \{\s*"
                        r"background-color: transparent !important;\s*"
                        r"-webkit-mask: none !important;\s*"
                        r"mask: none !important;\s*"
                        r"& > \* \{\s*display: initial !important;\s*\}\s*"
                        r"\}",
                    ),
                )

    def test_panel_mappings_and_checkmark_rule_preserved(self):
        self.assertEqual(len(generate_icons.LUCIDE_TO_MATERIAL), 33)
        # Plain geometric icons keep T3's native Lucide instead of spending the CSS budget.
        for native in ("plus", "x", "check", "chevron-down", "arrow-left", "arrow-right", "arrow-down"):
            self.assertNotIn(native, generate_icons.LUCIDE_TO_MATERIAL)
        self.assertEqual(generate_icons.LUCIDE_TO_MATERIAL["panel-left"], "dock-to-right-outline")
        self.assertEqual(generate_icons.LUCIDE_TO_MATERIAL["panel-right"], "dock-to-left-outline")

        css = generate_icons.render_icons_css(make_synthetic_bodies())
        self.assertRegex(
            css,
            re.compile(
                r"svg\.lucide\.lucide-check\.stroke-primary-foreground \{\s*"
                r"color: var\(--primary-foreground\);\s*"
                r"\}",
            ),
        )

    def test_checked_in_icons_css_passes_build_validate_css(self):
        css = generate_icons.OUT_CSS.read_text(encoding="utf-8")
        self.assertEqual(build.validate_css(css), [])

    def test_glyph_masks_are_nested_under_svg_lucide(self):
        rendered = generate_icons.render_icons_css(make_synthetic_bodies())
        checked_in = generate_icons.OUT_CSS.read_text(encoding="utf-8")
        for label, css in (("rendered", rendered), ("checked-in", checked_in)):
            with self.subTest(source=label):
                self.assertIn("svg.lucide {\n  &.lucide-message-square-plus { --agy-icon:", css)
                self.assertIn("  &:is(.lucide-brain,.lucide-sparkles) { --agy-icon:", css)
                self.assertNotIn("\nsvg.lucide.lucide-message-square-plus {", css)

    def test_simplify_path_quantises_without_drift_and_keeps_syntax_compact(self):
        self.assertEqual(generate_icons.simplify_path("M0.04 0.04l0.04 0.04l0.04 0.04Z"), "M0 0l.1.1 0 0Z")
        self.assertEqual(generate_icons.simplify_path("M 10 10 L 12 10 L 12 12 z"), "M10 10l2 0 0 2z")
        # Arc flags glued to the following number are still read as single digits.
        self.assertEqual(generate_icons.parse_path("a2 2 0 012 2")[0][1], [2, 2, 0, 0, 1, 2, 2])
        once = generate_icons.simplify_path("M5 21q-.825 0-1.412-.587T3 19V5a2 2 0 012-2h14z")
        self.assertEqual(generate_icons.simplify_path(once), once)
        with self.assertRaises(ValueError):
            generate_icons.simplify_path("1 2")


if __name__ == "__main__":
    unittest.main()
