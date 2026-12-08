#!/usr/bin/env python3
"""Generate src/styles/icons.css from Google Material Symbols (weight 400, Apache-2.0).

Fetches official Material Symbols (regular weight 400) SVG paths via the Iconify API
and emits a deterministic, self-contained CSS module using local
`url("data:image/svg+xml,...")` masks + `background-color: currentColor`.

- Works automatically in Dark, Light, hover, active, and T3's contrast slider.
- Includes a `@media (forced-colors: active)` fallback restoring native Lucide strokes.
- Never touches provider logos or animated spinners (`loader-circle`, `circle-dot-dashed`).
- Maps only Antigravity's signature glyphs; plain geometric icons (plus, x, check, chevrons,
  arrows, ...) keep T3's native Lucide, which already reads the same.
- Rounds path coordinates to one decimal of the 24px viewBox to keep the CSS small.

Usage:
  python -I -X utf8 scripts/generate_icons.py
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_CSS = ROOT / "src" / "styles" / "icons.css"

# Exact T3 Code Lucide class -> Google Material Symbols (regular weight 400, Apache-2.0) glyph name.
# Verified against T3 Code's bundled core UI icons.
LUCIDE_TO_MATERIAL: dict[str, str] = {
    # Panels (note: Material Symbols dock-to-right has strip on LEFT, dock-to-left has strip on
    # RIGHT — matching Antigravity's left/right panel toggles).
    "panel-left": "dock-to-right-outline",
    "panel-left-close": "left-panel-close-outline-rounded",
    "panel-right": "dock-to-left-outline",
    "panel-bottom": "dock-to-bottom-outline",
    # Sidebar & thread actions
    "folder-closed": "folder-outline-rounded",
    "folder": "folder-outline-rounded",
    "square-pen": "edit-square-outline-rounded",
    "settings": "settings-outline-rounded",
    "pin": "keep-outline-rounded",
    "pin-off": "keep-off-outline-rounded",
    "archive": "archive-outline-rounded",
    "trash-2": "delete-outline-rounded",
    "pencil": "edit-outline-rounded",
    # Header, panel tabs & popovers
    "square-menu": "article-outline-rounded",
    "message-square-plus": "add-comment-outline-rounded",
    "copy": "content-copy-outline-rounded",
    "clipboard-copy": "content-copy-outline-rounded",
    # Composer & media
    "arrow-up": "arrow-upward-rounded",
    "send": "send-rounded",
    "paperclip": "attach-file-rounded",
    "mic": "mic-outline-rounded",
    # Right panel surfaces & work timeline
    "square-terminal": "terminal-rounded",
    "globe": "language",
    "files": "folder-copy-outline-rounded",
    "file-text": "description-outline-rounded",
    "file-diff": "difference-outline-rounded",
    "brain": "auto-awesome-outline-rounded",
    "sparkles": "auto-awesome-outline-rounded",
    "bot": "smart-toy-outline-rounded",
    # Git
    "git-branch": "alt-route-rounded",
    "git-merge": "call-merge-rounded",
    "git-pull-request-arrow": "fork-right-rounded",
    "folder-git-2": "folder-code-outline-rounded",
}

# Context-specific overrides where Antigravity intentionally uses a different glyph
# than T3's Lucide choice (e.g., "+" for composer attach, "↓" for scroll-to-bottom).
CONTEXT_OVERRIDES: list[tuple[str, str, str]] = [
    ('[data-slot="composer-shell"] svg.lucide.lucide-paperclip', "add", "Composer attach '+'"),
    ("[data-scroll-to-end] svg.lucide", "arrow-downward-rounded", "Scroll-to-bottom '↓'"),
]


FILL_CURRENT_COLOR_RE = re.compile(r"""\s*fill=(?:"currentColor"|'currentColor')""")
LUCIDE_CLASS_RE = re.compile(r"\.lucide-([a-z0-9-]+)")
PATH_DATA_RE = re.compile(r"""(?<=\sd=)(["'])(.*?)\1""")
PATH_NUMBER_RE = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")
PATH_SEPARATOR_RE = re.compile(r"[\s,]*")
PATH_ARITY = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}


def parse_path(data: str) -> list[tuple[str, list[float]]]:
    """Split SVG path data into (command, arguments) segments, expanding implicit repeats."""
    segments: list[tuple[str, list[float]]] = []
    command = ""
    position = 0
    while True:
        position = PATH_SEPARATOR_RE.match(data, position).end()
        if position >= len(data):
            return segments
        if data[position].isalpha():
            command = data[position]
            position += 1
        elif command in ("", "Z", "z"):
            raise ValueError(f"path data without a command at offset {position}")
        args: list[float] = []
        for index in range(PATH_ARITY[command.lower()]):
            position = PATH_SEPARATOR_RE.match(data, position).end()
            if command in "Aa" and index in (3, 4):  # arc flags may be glued to the next number
                args.append(float(data[position]))
                position += 1
                continue
            match = PATH_NUMBER_RE.match(data, position)
            if match is None:
                raise ValueError(f"malformed path data at offset {position}")
            args.append(float(match.group()))
            position = match.end()
        segments.append((command, args))
        command = {"M": "L", "m": "l"}.get(command, command)


def _format_tenths(value: int) -> str:
    sign = "-" if value < 0 else ""
    whole, fraction = divmod(abs(value), 10)
    return f"{sign}{whole or ''}.{fraction}" if fraction else f"{sign}{whole}"


def simplify_path(data: str) -> str:
    """Rewrite path data with one-decimal precision and the shortest equivalent syntax.

    Coordinates are tracked as absolute values and quantised before relative offsets are taken,
    so rounding errors never accumulate along a path.
    """
    output = ""
    implicit = ""  # command a following segment may omit
    previous_number = ""
    x = y = start_x = start_y = 0.0
    for command, args in parse_path(data):
        kind = command.lower()
        relative = command.islower()
        origin = (round(x * 10), round(y * 10))
        absolute: list[int] = []
        offsets: list[int] = []
        if kind == "z":
            x, y = start_x, start_y
        else:
            # axis: 0 = x coordinate, 1 = y coordinate, None = not a position (arc shape).
            if kind == "h":
                axes = (0,)
            elif kind == "v":
                axes = (1,)
            elif kind == "a":
                axes = (None, None, None, None, None, 0, 1)
            else:
                axes = (0, 1) * (len(args) // 2)
            end_x, end_y = x, y
            for value, axis in zip(args, axes):
                if axis is None:
                    absolute.append(round(value * 10))
                    offsets.append(absolute[-1])
                    continue
                if relative:
                    value += (x, y)[axis]
                absolute.append(round(value * 10))
                offsets.append(absolute[-1] - origin[axis])
                if axis == 0:
                    end_x = value
                else:
                    end_y = value
            x, y = end_x, end_y
            if kind == "m":
                start_x, start_y = x, y

        candidates: list[tuple[str, str, str]] = []
        for letter, values in ((command.upper(), absolute), (kind, offsets)):
            text = "" if letter == implicit else letter
            last = previous_number if not text else ""
            for value in values:
                number = _format_tenths(value)
                glued = number.startswith("-") or (number.startswith(".") and "." in last)
                if last and not glued:
                    text += " "
                text += number
                last = number
            candidates.append((text, letter, last))
        # Ties keep the source's case. A leading moveto is absolute by definition: keep it uppercase.
        shortest = min(candidates, key=lambda c: (len(c[0]), c[1] != command))
        text, letter, previous_number = shortest if output else candidates[0]
        output += text
        implicit = {"M": "L", "m": "l", "Z": "", "z": ""}.get(letter, letter)
    return output


def fetch_material_symbols(names: list[str]) -> dict[str, str]:
    unique = sorted(set(names))
    url = "https://api.iconify.design/material-symbols.json?icons=" + ",".join(unique)
    req = urllib.request.Request(url, headers={"User-Agent": "icon-css-generator/1.0"})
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
    cleaned = FILL_CURRENT_COLOR_RE.sub("", body)
    cleaned = PATH_DATA_RE.sub(lambda m: f"{m[1]}{simplify_path(m[2])}{m[1]}", cleaned).replace('"', "'")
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
        "   Uses local data:image/svg+xml masks + currentColor (Dark/Light/contrast safe).",
        "   See THIRD_PARTY_NOTICES.md for Google Material Symbols Apache-2.0 attribution. */",
        "",
        "/* Shared mask base: hide native Lucide child primitives and paint via currentColor.",
        "   !important here only serves the forced-colors fallback and its hidden counterpart. */",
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
