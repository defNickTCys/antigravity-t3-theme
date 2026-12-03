#!/usr/bin/env python3
"""Generate src/styles/icons.css from Google Material Symbols (weight 400, Apache-2.0).

Fetches official Material Symbols (regular weight 400) SVG paths via the Iconify API
and emits a deterministic, self-contained CSS module using local
`url("data:image/svg+xml,...")` masks + `background-color: currentColor`.

- Works automatically in Dark, Light, High Contrast, hover, active, and T3's contrast slider.
- Includes a `@media (forced-colors: active)` fallback restoring native Lucide strokes.
- Never touches provider logos or animated spinners (`loader-circle`, `circle-dot-dashed`).

Usage:
  python -I -X utf8 scripts/generate_icons.py
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_CSS = ROOT / "src" / "styles" / "icons.css"

# Exact T3 Code Lucide class -> Google Material Symbols (regular weight 400, Apache-2.0) glyph name.
# Verified against T3 Code's bundled core UI icons.
LUCIDE_TO_MATERIAL: dict[str, str] = {
    # Navigation & chrome (note: Material Symbols dock-to-right has strip on LEFT,
    # dock-to-left has strip on RIGHT — matching Antigravity's left/right panel toggles).
    "panel-left": "dock-to-right-outline",
    "panel-left-close": "left-panel-close-outline-rounded",
    "panel-right": "dock-to-left-outline",
    "panel-bottom": "dock-to-bottom-outline",
    "arrow-left": "arrow-back-rounded",
    "arrow-right": "arrow-forward-rounded",
    "arrow-up": "arrow-upward-rounded",
    "arrow-down": "arrow-downward-rounded",
    "chevron-down": "keyboard-arrow-down-rounded",
    "chevron-up": "keyboard-arrow-up-rounded",
    "chevron-left": "keyboard-arrow-left-rounded",
    "chevron-right": "keyboard-arrow-right-rounded",
    # Sidebar & thread actions
    "search": "search-rounded",
    "folder-closed": "folder-outline-rounded",
    "folder": "folder-outline-rounded",
    "square-pen": "edit-square-outline-rounded",
    "settings": "settings-outline-rounded",
    "chart-no-axes-column": "bar-chart-rounded",
    "rotate-ccw": "refresh-rounded",
    "refresh-cw": "refresh-rounded",
    "pin": "keep-outline-rounded",
    "pin-off": "keep-off-outline-rounded",
    "archive": "archive-outline-rounded",
    # Header, panel tabs & popovers
    "square-menu": "article-outline-rounded",
    "message-square-plus": "add-comment-outline-rounded",
    "ellipsis-vertical": "more-vert",
    "ellipsis": "more-horiz",
    "maximize-2": "open-in-full-rounded",
    "minimize-2": "close-fullscreen-rounded",
    "plus": "add",
    "x": "close",
    "check": "check",
    "circle-check": "check-circle-outline-rounded",
    "trash-2": "delete-outline-rounded",
    "copy": "content-copy-outline-rounded",
    "clipboard-copy": "content-copy-outline-rounded",
    # Composer & media
    "paperclip": "attach-file-rounded",
    "mic": "mic-outline-rounded",
    "send": "send-rounded",
    "reply": "reply-rounded",
    # Right panel surfaces & work timeline
    "square-terminal": "terminal-rounded",
    "globe": "language",
    "files": "folder-copy-outline-rounded",
    "file-text": "description-outline-rounded",
    "file-diff": "difference-outline-rounded",
    "link": "link-rounded",
    "smartphone": "smartphone-outline",
    "brain": "auto-awesome-outline-rounded",
    "wrench": "build-outline-rounded",
    "list-todo": "checklist-rounded",
    "list-checks": "checklist-rounded",
    "shield": "shield-outline-rounded",
    "shield-check": "verified-user-outline-rounded",
    "shield-off": "remove-moderator-outline-rounded",
    "lock": "lock-outline",
    "pencil": "edit-outline-rounded",
    "clock": "schedule-outline-rounded",
    "server": "dns-outline",
    "text-wrap": "wrap-text-rounded",
    "code": "code-rounded",
    "palette": "palette-outline",
    "sun": "light-mode-outline-rounded",
    "moon": "dark-mode-outline-rounded",
    "sliders-horizontal": "tune-rounded",
    "grip-vertical": "drag-indicator",
    "git-branch": "alt-route-rounded",
    "git-merge": "call-merge-rounded",
    "git-pull-request-arrow": "fork-right-rounded",
    "folder-git-2": "folder-code-outline-rounded",
    "bot": "smart-toy-outline-rounded",
    "hammer": "hardware-outline-rounded",
}

# Context-specific overrides where Antigravity intentionally uses a different glyph
# than T3's Lucide choice (e.g., "+" for composer attach, "↓" for scroll-to-bottom).
CONTEXT_OVERRIDES: list[tuple[str, str, str]] = [
    ('[data-slot="composer-shell"] svg.lucide.lucide-paperclip', "add", "Composer attach '+'"),
    ("[data-scroll-to-end] svg.lucide", "arrow-downward-rounded", "Scroll-to-bottom '↓'"),
]


FILL_CURRENT_COLOR_RE = re.compile(r"""\s*fill=(?:"currentColor"|'currentColor')""")
LUCIDE_CLASS_RE = re.compile(r"\.lucide-([a-z0-9-]+)")


def fetch_material_symbols(names: list[str]) -> dict[str, str]:
    unique = sorted(set(names))
    url = "https://api.iconify.design/material-symbols.json?icons=" + ",".join(unique)
    req = urllib.request.Request(url, headers={"User-Agent": "antigravity-t3-theme/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    icons = payload.get("icons", {})
    missing = [n for n in unique if n not in icons]
    if missing:
        raise RuntimeError(f"Missing Material Symbols icons: {', '.join(missing)}")
    return {k: v["body"] for k, v in icons.items()}


def svg_data_uri(body: str) -> str:
    """Encode an SVG body fragment as a compact, deterministic CSS mask data URI."""
    # Omit redundant fill="currentColor" (SVG <path> defaults to opaque black, which CSS masks use).
    cleaned = FILL_CURRENT_COLOR_RE.sub("", body).replace('"', "'")
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>{cleaned}</svg>"
    encoded = (
        svg.replace("%", "%25")
        .replace("#", "%23")
        .replace("<", "%3C")
        .replace(">", "%3E")
    )
    return f'url("data:image/svg+xml,{encoded}")'


def _needs_base_mask(selector: str) -> bool:
    """Return True if selector is not already matched by LUCIDE_TO_MATERIAL's base rule."""
    # Omit e.g. [data-slot="composer-shell"] svg.lucide.lucide-paperclip from base_sel so CSS
    # nesting (&) keeps specificity at (0,2,1) instead of elevating every icon rule to (0,3,1).
    return not any(name in LUCIDE_TO_MATERIAL for name in LUCIDE_CLASS_RE.findall(selector))


def render_icons_css(bodies: dict[str, str]) -> str:
    """Render the complete src/styles/icons.css stylesheet from {material_name: svg_body}."""
    # Group Lucide classes that share the same Material glyph to save bytes.
    by_material: dict[str, list[str]] = {}
    for lucide_name, mat_name in LUCIDE_TO_MATERIAL.items():
        by_material.setdefault(mat_name, []).append(lucide_name)

    lucide_is = "svg.lucide:is(" + ",".join(f".lucide-{n}" for n in sorted(LUCIDE_TO_MATERIAL)) + ")"
    ctx_sels = [sel for sel, _, _ in CONTEXT_OVERRIDES if _needs_base_mask(sel)]
    base_sel = ",\n".join([lucide_is, *ctx_sels])

    lines: list[str] = [
        "/* Antigravity for T3 Code - Material Symbols Core Pack (weight 400, Apache-2.0).",
        "   Generated by scripts/generate_icons.py from Google Material Symbols.",
        "   Uses local data:image/svg+xml masks + currentColor (Dark/Light/HC/contrast safe).",
        "   See THIRD_PARTY_NOTICES.md for Google Material Symbols Apache-2.0 attribution. */",
        "",
        "/* Shared mask base: hide native Lucide child primitives and paint via currentColor. */",
        f"{base_sel} {{",
        "  background-color: currentColor;",
        "  -webkit-mask-image: var(--agy-icon);",
        "  mask-image: var(--agy-icon);",
        "  -webkit-mask-position: center;",
        "  mask-position: center;",
        "  -webkit-mask-repeat: no-repeat;",
        "  mask-repeat: no-repeat;",
        "  -webkit-mask-size: contain;",
        "  mask-size: contain;",
        "",
        "  & > * {",
        "    display: none !important;",
        "  }",
        "",
        "  /* Windows High Contrast / forced-colors fallback: Chromium drops mask backgrounds,",
        "     so restore native Lucide SVG strokes using CanvasText. */",
        "  @media (forced-colors: active) {",
        "    background-color: transparent !important;",
        "    -webkit-mask: none !important;",
        "    mask: none !important;",
        "",
        "    & > * {",
        "      display: initial !important;",
        "    }",
        "  }",
        "}",
        "",
        "/* Glyph masks (grouped when multiple Lucide icons share a Material Symbol). */",
        "svg.lucide {",
    ]

    for mat_name in sorted(by_material):
        names = sorted(by_material[mat_name])
        sel = f"&.lucide-{names[0]}" if len(names) == 1 else "&:is(" + ",".join(f".lucide-{n}" for n in names) + ")"
        uri = svg_data_uri(bodies[mat_name])
        lines.append(f"  {sel} {{ --agy-icon: {uri}; }}")
    lines.append("}")

    lines.append("")
    lines.append("/* Context-specific Antigravity icon mappings. */")
    for sel, mat_name, comment in CONTEXT_OVERRIDES:
        uri = svg_data_uri(bodies[mat_name])
        lines.append(f"/* {comment} */")
        lines.append(f"{sel} {{ --agy-icon: {uri}; }}")

    lines.extend([
        "",
        "/* Preserve primary-foreground checkmarks when T3 styles stroke-primary-foreground without text-primary-foreground. */",
        "svg.lucide.lucide-check.stroke-primary-foreground {",
        "  color: var(--primary-foreground);",
        "}",
        "",
    ])

    return "\n".join(lines)


def main() -> int:
    needed = list(LUCIDE_TO_MATERIAL.values()) + [m for _, m, _ in CONTEXT_OVERRIDES]
    bodies = fetch_material_symbols(needed)
    content = render_icons_css(bodies)
    OUT_CSS.write_text(content, encoding="utf-8", newline="\n")
    print(f"wrote {OUT_CSS.relative_to(ROOT)} ({len(LUCIDE_TO_MATERIAL)} lucide icons + {len(CONTEXT_OVERRIDES)} context overrides, {len(content)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
