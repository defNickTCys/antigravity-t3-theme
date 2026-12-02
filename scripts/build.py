#!/usr/bin/env python3
"""Antigravity for T3 Code - theme builder (Python 3 stdlib only).

Reads palette specs from src/palettes/*.json and CSS modules from src/styles/,
validates them, and writes:
  dist/<id>.t3-theme.json   importable ThemeFile (keeps `syntax`)
  dist/env/<id>.json        environment theme mirror (no `syntax`, no canvas/accent seeds)
  dist/contrast-report.md   informative WCAG 2.x table (never mutates colors)

Usage:
  python -I -X utf8 scripts/build.py            # validate + build
  python -I -X utf8 scripts/build.py --check    # validate only, write nothing
  python -I -X utf8 scripts/build.py --strict   # contrast warnings -> exit 1

Palette spec (src/palettes/<id>.json):
  {
    "id": "antigravity", "name": "Antigravity", "appearance": "dark",
    "canvas": "#070708", "accent": "#2f71e3",           # seeds (importable file only)
    "colors":   { <61 roles> },                          # base appearance
    "variants": { "light": { <61 roles> } },             # the other appearance
    "syntax":   { "dark": {...}, "light": {...} },       # optional
    "css_modules": ["00-tokens", "05-controls"]         # optional override
  }
Files whose name starts with "_" are ignored.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTES = ROOT / "src" / "palettes"
STYLES = ROOT / "src" / "styles"
DIST = ROOT / "dist"
DEFAULT_CSS_MODULES = (
    "00-tokens", "01-diff-colors", "02-workspace", "03-composer", "04-chat",
    "05-controls", "06-overlays", "07-settings", "08-chrome-details",
    "icons", "windows", "linux", "09-accessibility",
)
MAX_CSS = 100_000
SAFE_NAME_RE = re.compile(r"[a-z0-9][a-z0-9-]*")
RESERVED_THEME_IDS = {"system", "light", "dark"}

# THEME_COLOR_ROLES (t3docs/themePalette.ts), 61 roles.
THEME_COLOR_ROLES = [
    "canvas", "chrome", "toolbar", "toolbarForeground", "toolbarBorder",
    "toolbarControl", "toolbarControlForeground", "toolbarControlHover",
    "surface", "surfaceRaised", "surfaceOverlay", "text", "textMuted",
    "border", "input", "focus", "accent", "accentForeground", "accentSurface",
    "accentSurfaceForeground", "secondary", "secondaryForeground", "muted",
    "mutedForeground", "placeholder", "secondaryLabel", "iconMuted", "error",
    "errorForeground", "errorSurface", "warning", "warningForeground",
    "warningSurface", "update", "updateForeground", "updateSurface",
    "messageSurface", "messageForeground", "messageAction",
    "messageActionForeground", "messageActionHover", "codeBackground",
    "codeForeground", "searchMatchBackground", "searchMatchForeground",
    "searchMatchActiveBackground", "searchMatchActiveForeground", "sidebar",
    "sidebarForeground", "sidebarMutedForeground", "sidebarControlSurface",
    "sidebarRowHover", "sidebarRowActive", "sidebarRowSelected",
    "sidebarBorder", "terminalBackground", "terminalForeground",
    "terminalCursor", "terminalSelection", "terminalScrollbar",
    "terminalScrollbarHover",
]
assert len(THEME_COLOR_ROLES) == 61 and len(set(THEME_COLOR_ROLES)) == 61

# (foreground role, background role, label, minimum ratio)
UI_PAIRS = [
    ("text", "canvas", "Text on canvas", 4.5),
    ("textMuted", "canvas", "Muted text on canvas", 4.5),
    ("text", "surface", "Text on surface", 4.5),
    ("textMuted", "surface", "Muted text on surface", 4.5),
    ("text", "surfaceOverlay", "Text on overlay", 4.5),
    ("placeholder", "surface", "Placeholder on surface", 3.0),
    ("toolbarForeground", "toolbar", "Toolbar text", 4.5),
    ("toolbarControlForeground", "toolbarControl", "Toolbar control text", 4.5),
    ("sidebarForeground", "sidebar", "Sidebar text", 4.5),
    ("sidebarMutedForeground", "sidebar", "Sidebar muted text", 4.5),
    ("accentForeground", "accent", "Accent button text", 4.5),
    ("accentSurfaceForeground", "accentSurface", "Accent surface text", 4.5),
    ("secondaryForeground", "secondary", "Secondary text", 4.5),
    ("mutedForeground", "muted", "Muted text on muted", 4.5),
    ("errorForeground", "errorSurface", "Error text", 4.5),
    ("warningForeground", "warningSurface", "Warning text", 4.5),
    ("updateForeground", "updateSurface", "Update text", 4.5),
    ("messageForeground", "messageSurface", "User message text", 4.5),
    ("messageActionForeground", "messageAction", "Message action text", 4.5),
    ("codeForeground", "codeBackground", "Code text", 4.5),
    ("searchMatchForeground", "searchMatchBackground", "Search match", 4.5),
    ("searchMatchActiveForeground", "searchMatchActiveBackground", "Active search match", 4.5),
    ("terminalForeground", "terminalBackground", "Terminal text", 4.5),
    ("border", "canvas", "Border on canvas (non-text)", 1.0),
    ("focus", "canvas", "Focus ring on canvas (non-text)", 3.0),
]
SYNTAX_MIN = 4.5
FOCUS_MIN = 3.0

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
CSS_STRING = r""""(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'"""
CSS_ESCAPE = r"\\(?:([0-9a-fA-F]{1,6})[ \t\n\f\r]?|([^\n\f\r]))"
CSS_NAME = rf"(?:{CSS_ESCAPE}|[\w-])+"
CSS_TOKEN_RE = re.compile(rf"{CSS_STRING}|(?P<comment>/\*[\s\S]*?\*/)")
CSS_DIRECTIVE_RE = re.compile(rf"{CSS_STRING}|(?P<at>@)?(?P<name>{CSS_NAME})(?P<function>\()?")
CSS_URL_RE = re.compile(rf"""[ \t\n\f\r]*(?:{CSS_STRING}|(?:{CSS_ESCAPE}|[^)\\])*)""")
CSS_ESCAPE_RE = re.compile(CSS_ESCAPE)
CSS_LEX_RE = re.compile(
    r"(?P<comment>/\*[\s\S]*?\*/)"
    r"""|(?P<string>"(?:\\[\s\S]|[^"\\\n\f])*"|'(?:\\[\s\S]|[^'\\\n\f])*')"""
    r"|(?P<space>[ \t\n\f]+)"
    rf"|(?P<word>(?:{CSS_ESCAPE}|[-\w]|[^\x00-\x7f])+)"
    r"""|(?P<bad>/\*|["'\\])"""
    r"|(?P<delim>[~|^$*]=|[\s\S])"
)
CSS_RAW_URL_RE = re.compile(r"""\((?![ \t\n\f]*["'])(?:\\[\s\S]|[^)\\])*\)""")
CSS_OPEN_HEX_ESCAPE_RE = re.compile(r"\\[0-9a-fA-F]{1,6}\Z")
CSS_BARE_VALUE_RE = re.compile(r"-?[A-Za-z_][A-Za-z0-9_-]*")
CSS_PUNCTUATION = frozenset("{}()[]:;,")
CSS_ATTR_OPERATORS = frozenset({"=", "~=", "|=", "^=", "$=", "*="})
CSS_COMBINATORS = frozenset({">", "+", "~"})


class BuildError(Exception):
    pass


WINDOWS_RESERVED_NAMES = frozenset({
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
})


def validate_theme_id(theme_id: str) -> str | None:
    """Return an error message for an invalid T3 Code theme ID."""
    if not isinstance(theme_id, str) or not 1 <= len(theme_id) <= 48:
        return "theme id must be a string of 1 to 48 characters"
    if not SAFE_NAME_RE.fullmatch(theme_id):
        return "theme id must start with [a-z0-9] and contain only [a-z0-9-]"
    if theme_id in RESERVED_THEME_IDS or theme_id in WINDOWS_RESERVED_NAMES:
        return f"theme id '{theme_id}' is reserved"
    return None


def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise BuildError(f"{path.name}: cannot read JSON ({exc})") from exc
    if not isinstance(data, dict):
        raise BuildError(f"{path.name}: palette must be a JSON object")
    return data


def validate_roles(label: str, colors, errors: list[str]) -> None:
    if not isinstance(colors, dict):
        errors.append(f"{label}: must be an object")
        return
    missing = [r for r in THEME_COLOR_ROLES if r not in colors]
    extra = [k for k in colors if k not in THEME_COLOR_ROLES]
    if missing:
        errors.append(f"{label}: missing {len(missing)} role(s): {', '.join(missing)}")
    if extra:
        errors.append(f"{label}: unknown role(s): {', '.join(extra)}")
    for k, v in colors.items():
        if not isinstance(v, str) or not v.strip():
            errors.append(f"{label}.{k}: must be a non-empty string")


def decode_css_escapes(value: str) -> str:
    def replace(match: re.Match) -> str:
        hex_digits, literal = match.groups()
        if hex_digits is None:
            return literal
        codepoint = int(hex_digits, 16)
        return chr(codepoint) if 0 < codepoint <= 0x10FFFF else "\ufffd"

    return CSS_ESCAPE_RE.sub(replace, value)


def validate_css(css: str) -> list[str]:
    errors = []
    units = len(css.encode("utf-16-le")) // 2
    if units > MAX_CSS:
        errors.append(f"css is {units} UTF-16 code units (max {MAX_CSS})")
    css = strip_css_comments(css)
    directives = set()
    for token in CSS_DIRECTIVE_RE.finditer(css):
        name = token.group("name")
        if name is None:
            continue
        name = decode_css_escapes(name).lower()
        if token.group("at") and name == "import":
            directives.add("@import is not allowed")
        if not token.group("function"):
            continue
        if name in ("image-set", "-webkit-image-set"):
            directives.add("image-set() is not allowed")
        if name == "src":
            directives.add("src() is not allowed")
        if name == "url":
            target = CSS_URL_RE.match(css, token.end()).group().lstrip(" \t\n\f\r")
            target = decode_css_escapes(target.lstrip("\"'")).lower()
            if not target.startswith(("data:", "#")):
                directives.add("url() only allowed with data: or #id")
    return errors + sorted(directives)


def strip_css_comments(css: str) -> str:
    """Strip /* ... */ CSS comments outside string literals and collapse blank lines."""
    css = css.replace("\r\n", "\n").replace("\r", "\n")
    out = CSS_TOKEN_RE.sub(lambda m: "" if m.group("comment") else m.group(0), css)
    return "\n".join(line.rstrip(" \t") for line in out.split("\n") if line.strip(" \t"))


def tokenize_css(css: str) -> list[str]:
    """Split CSS into verbatim tokens; whitespace runs become " " and comments are dropped."""
    css = css.replace("\r\n", "\n").replace("\r", "\n")
    tokens: list[str] = []
    pos, after_comment = 0, False
    while pos < len(css):
        match = CSS_LEX_RE.match(css, pos)
        kind, text, pos = match.lastgroup, match.group(), match.end()
        if kind == "bad":
            line = css.count("\n", 0, match.start()) + 1
            raise BuildError(f"unterminated CSS comment, string or escape on line {line}")
        if kind == "comment":
            after_comment = True
            continue
        if kind == "space":
            text = " "
        elif kind == "word" and decode_css_escapes(text).lower() == "url":
            # An unquoted url() payload is one opaque token.
            payload = CSS_RAW_URL_RE.match(css, pos)
            if payload:
                text, pos = text + payload.group(), payload.end()
        if after_comment and tokens:
            # Keep an empty comment where removing it would fuse tokens or feed a hex escape.
            left = tokens[-1]
            # "(" is not a safe right neighbor: after a name it would form a function.
            separated = (" " in (left, text) or left in CSS_PUNCTUATION
                         or text in CSS_PUNCTUATION - {"("})
            if not separated or CSS_OPEN_HEX_ESCAPE_RE.search(left):
                tokens.append("/**/")
        after_comment = False
        if text != " " or not tokens or tokens[-1] != " ":
            tokens.append(text)
    return tokens


def trim_css_tokens(tokens: list[str]) -> list[str]:
    start, end = 0, len(tokens)
    while start < end and tokens[start] == " ":
        start += 1
    while end > start and tokens[end - 1] == " ":
        end -= 1
    return tokens[start:end]


def find_css_statement_end(tokens: list[str], start: int, stop_at_block: bool) -> int:
    """Return the index of the ";", "}" or (optionally) "{" that ends a statement."""
    depth = 0
    for index in range(start, len(tokens)):
        token = tokens[index]
        if depth == 0 and (token in (";", "}") or (stop_at_block and token == "{")):
            return index
        if token in ("(", "[", "{"):
            depth += 1
        elif token in (")", "]", "}"):
            depth = max(depth - 1, 0)
    return len(tokens)


def compact_css_segment(segment: list[str], kind: str) -> str:
    """Compact one trimmed selector, declaration or at-rule prelude.

    Whitespace is kept unless a rule below proves it insignificant, so descendant
    combinators and math operators survive by default.
    """
    colon = -1
    if kind == "declaration" and ":" in segment:
        colon = segment.index(":")
    out: list[str] = []
    functions: list[str] = []
    brackets = 0
    for index, token in enumerate(segment):
        if token == " ":
            around = {out[-1], segment[index + 1]}
            drop = (out[-1] in ("(", ",") or segment[index + 1] in (")", ",")
                    or colon in (index - 1, index + 1))
            if kind == "declaration":
                drop = drop or "!" in around
            elif kind == "selector" and brackets:
                drop = (drop or out[-1] == "[" or segment[index + 1] == "]"
                        or bool(around & CSS_ATTR_OPERATORS))
            elif kind == "selector" and not any(f.startswith("nth-") for f in functions):
                drop = drop or bool(around & CSS_COMBINATORS)
            if drop:
                continue
        elif token == "(":
            functions.append(decode_css_escapes(out[-1]).lower() if out else "")
        elif token == ")" and functions:
            functions.pop()
        elif token == "[":
            brackets += 1
        elif token == "]" and brackets:
            brackets -= 1
        elif (kind == "selector" and brackets and token[0] in "\"'"
              and out[-1] in CSS_ATTR_OPERATORS
              # "]" must come next: a case-sensitivity flag keeps the quotes.
              and trim_css_tokens(segment[index + 1:])[:1] == ["]"]
              and CSS_BARE_VALUE_RE.fullmatch(token[1:-1])):
            token = token[1:-1]
        out.append(token)
    return "".join(out)


def compact_css(css: str) -> str:
    """Losslessly and deterministically remove redundant CSS bytes.

    Comments and insignificant whitespace are removed, ";" is dropped only right
    before "}", and attribute values that are plain identifiers are unquoted.
    Strings, url() payloads, escapes and custom property values are preserved
    (whitespace runs inside values collapse to a single space).
    """
    tokens = tokenize_css(css)
    out: list[str] = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token == " ":
            index += 1
            continue
        if token in ("{", "}", ";"):
            while token == "}" and out and out[-1] == ";":
                out.pop()
            out.append(token)
            index += 1
            continue
        colon = index + 1
        if colon < len(tokens) and tokens[colon] == " ":
            colon += 1
        if token.startswith("--") and tokens[colon:colon + 1] == [":"]:
            # Custom property values may hold {} blocks and are otherwise opaque.
            index = find_css_statement_end(tokens, colon + 1, stop_at_block=False)
            raw = tokens[colon + 1:index]
            value = "".join(trim_css_tokens(raw)) or "".join(raw)
            out.append(f"{token}:{value}")
            continue
        end = find_css_statement_end(tokens, index, stop_at_block=True)
        if token == "@":
            kind = "at"
        elif tokens[end:end + 1] == ["{"]:
            kind = "selector"
        else:
            kind = "declaration"
        out.append(compact_css_segment(trim_css_tokens(tokens[index:end]), kind))
        index = end
    return "".join(out)


def validate_css_modules(modules) -> list[str]:
    if not isinstance(modules, list):
        return ["css_modules must be a list of CSS module names"]
    errors, seen = [], set()
    for module in modules:
        if not isinstance(module, str) or not SAFE_NAME_RE.fullmatch(module):
            errors.append(f"invalid CSS module name: {module!r}")
        elif module in seen:
            errors.append(f"duplicate CSS module: {module}")
        else:
            seen.add(module)
    return errors


def load_css(modules: list[str] | tuple[str, ...]) -> str:
    parts = []
    for m in modules:
        p = STYLES / f"{m}.css"
        if not p.is_file():
            raise BuildError(f"missing CSS module: {m}.css")
        try:
            cleaned = compact_css(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as exc:
            raise BuildError(f"cannot read CSS module {m}.css ({exc})") from exc
        except BuildError as exc:
            raise BuildError(f"{m}.css: {exc}") from exc
        if cleaned:
            parts.append(cleaned)
    return "\n".join(parts) + "\n"


def validate_spec(path: Path, spec: dict) -> list[str]:
    errors: list[str] = []
    tid = path.stem
    for key in ("id", "name", "appearance", "colors"):
        if key not in spec:
            errors.append(f"missing key '{key}'")
    if errors:
        return errors
    if spec["id"] != tid:
        errors.append(f"id '{spec['id']}' must equal file name '{tid}'")
    id_error = validate_theme_id(spec["id"])
    if id_error:
        errors.append(id_error)
    if not isinstance(spec["name"], str) or not spec["name"].strip():
        errors.append("name must be a non-empty string")
    if "css_modules" in spec:
        errors.extend(validate_css_modules(spec["css_modules"]))
    if spec["appearance"] not in ("dark", "light"):
        errors.append("appearance must be 'dark' or 'light'")
        return errors
    other = "light" if spec["appearance"] == "dark" else "dark"
    validate_roles("colors", spec["colors"], errors)
    variants = spec.get("variants", {})
    if not isinstance(variants, dict):
        errors.append("variants must be an object")
        return errors
    if other not in variants:
        errors.append(f"variants.{other} is required")
    else:
        validate_roles(f"variants.{other}", variants[other], errors)
    for k in variants:
        if k != other:
            errors.append(f"variants.{k}: only '{other}' is allowed")
    for k in ("canvas", "accent"):
        if k in spec and not HEX_RE.match(str(spec[k])):
            errors.append(f"{k} seed must be a hex color")
    if "syntax" in spec:
        syntax = spec["syntax"]
        if not isinstance(syntax, dict):
            errors.append("syntax must be an object")
        else:
            for mode, table in syntax.items():
                if mode not in ("dark", "light"):
                    errors.append(f"syntax.{mode}: only 'dark' or 'light' is allowed")
                elif not isinstance(table, dict):
                    errors.append(f"syntax.{mode}: must be an object")
                else:
                    for tok, val in table.items():
                        if not isinstance(val, dict):
                            errors.append(f"syntax.{mode}.{tok}: must be an object")
    return errors


def build_theme(spec: dict, css: str) -> tuple[dict, dict]:
    other = "light" if spec["appearance"] == "dark" else "dark"
    theme = {"version": 1, "id": spec["id"], "name": spec["name"],
             "appearance": spec["appearance"]}
    for k in ("canvas", "accent"):
        if k in spec:
            theme[k] = spec[k]
    theme["colors"] = spec["colors"]
    theme["variants"] = {other: spec["variants"][other]}
    if "syntax" in spec:
        theme["syntax"] = spec["syntax"]
    theme["css"] = css
    # environmentThemeDefinition(): no syntax; canvas/accent redundant with 61 explicit roles.
    env = {"name": spec["name"], "appearance": spec["appearance"],
           "colors": spec["colors"], "variants": theme["variants"], "css": css}
    return theme, env


# ---------- contrast (WCAG 2.x) ----------
def parse_hex(c: str):
    m = HEX_RE.match(c.strip()) if isinstance(c, str) else None
    if not m:
        return None
    h = c.strip()[1:]
    if len(h) in (3, 4):
        h = "".join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return r, g, b, a


def over(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3))


def lum(rgb) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def rgb_ratio(fg, bg) -> float:
    l1, l2 = sorted((lum(fg), lum(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def ratio(fg: str, bg: str, base):
    f, b = parse_hex(fg), parse_hex(bg)
    if not f or not b:
        return None
    bgc = over(b, base)
    return rgb_ratio(over(f, bgc), bgc)


def focus_checks(colors: dict, mode: str):
    """Mirror the opaque focus ring and sRGB tints in 00-tokens.css at palette contrast."""
    focus = parse_hex(colors.get("focus", ""))
    text = parse_hex(colors.get("text", ""))
    canvas = parse_hex(colors.get("canvas", ""))
    ring = None
    if focus and focus[3] == 1.0:
        if mode == "light":
            ring = focus[:3]
        elif text and text[3] == 1.0:
            ring = over((*focus[:3], 0.72), text[:3])
    ring_label = "72% focus + 28% text" if mode == "dark" else "focus"

    tints = (6, 11) if mode == "dark" else (5, 9)
    surfaces = [("canvas", 0), ("surface", 0), ("surfaceOverlay", 0)]
    surfaces.extend(("surfaceOverlay", tint) for tint in tints)
    for role, tint in surfaces:
        bg = parse_hex(colors.get(role, ""))
        surface = over(bg, canvas[:3]) if bg and canvas and canvas[3] == 1.0 else None
        label = f"Focus ring on {role}"
        if tint:
            label += f" + {tint}% text"
            surface = over((*text[:3], text[3] * tint / 100), surface) if text and surface else None
        r = rgb_ratio(ring, surface) if ring and surface else None
        yield label, ring_label, colors.get(role), r


def contrast_section(spec: dict) -> tuple[list[str], int]:
    other = "light" if spec["appearance"] == "dark" else "dark"
    sets = {spec["appearance"]: spec["colors"], other: spec["variants"][other]}
    out, warns = [f"## {spec['name']} (`{spec['id']}`)", ""], 0
    for mode in ("dark", "light"):
        c = sets[mode]
        base = parse_hex(c.get("canvas", "")) or (0, 0, 0, 1)
        base = base[:3]
        out += [f"### {mode.capitalize()} - UI pairs", "",
                "| Pair | FG | BG | Ratio | Min | Status |", "|---|---|---|---|---|---|"]
        for fg, bg, label, mn in UI_PAIRS:
            r = ratio(c.get(fg, ""), c.get(bg, ""), base)
            if r is None:
                out.append(f"| {label} | `{c.get(fg)}` | `{c.get(bg)}` | n/a | {mn} | skipped (non-hex) |")
                continue
            ok = r >= mn
            warns += 0 if ok else 1
            out.append(f"| {label} | `{c.get(fg)}` | `{c.get(bg)}` | {r:.2f} | {mn} | {'OK' if ok else 'WARN'} |")
        for label, fg, bg, r in focus_checks(c, mode):
            ok = r is not None and r >= FOCUS_MIN
            warns += 0 if ok else 1
            measured = f"{r:.2f}" if r is not None else "n/a"
            out.append(f"| {label} | `{fg}` | `{bg}` | {measured} | {FOCUS_MIN} | {'OK' if ok else 'WARN'} |")
        syn = spec.get("syntax", {}).get(mode)
        if syn:
            out += ["", f"### {mode.capitalize()} - syntax on codeBackground", "",
                    "| Token | Color | Ratio | Status |", "|---|---|---|---|"]
            for tok, val in syn.items():
                col = val.get("color") if isinstance(val, dict) else None
                r = ratio(col, c.get("codeBackground", ""), base) if col else None
                if r is None:
                    continue
                ok = r >= SYNTAX_MIN
                warns += 0 if ok else 1
                out.append(f"| {tok} | `{col}` | {r:.2f} | {'OK' if ok else 'WARN'} |")
        out.append("")
    return out, warns


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="validate only; write nothing")
    ap.add_argument("--strict", action="store_true", help="treat contrast warnings as errors")
    args = ap.parse_args()

    files = sorted(p for p in PALETTES.glob("*.json") if not p.name.startswith("_"))
    errors: list[str] = []
    built = []
    if not files:
        print("note: no palettes in src/palettes/ (nothing to build yet)")
    for path in files:
        try:
            spec = read_json(path)
            errs = validate_spec(path, spec)
            if not errs:
                modules = spec.get("css_modules", DEFAULT_CSS_MODULES)
                css = load_css(modules)
                errs += [f"css: {e}" for e in validate_css(css)]
            if errs:
                errors += [f"{path.name}: {e}" for e in errs]
                continue
            built.append((spec, *build_theme(spec, css)))
        except BuildError as exc:
            errors.append(str(exc))
    if errors:
        print("VALIDATION FAILED:", *errors, sep="\n  - ", file=sys.stderr)
        return 1

    report = ["# Contrast report", "",
              "Informative WCAG 2.x ratios. Colors are never modified automatically.", ""]
    warns = 0
    for spec, _, _ in built:
        lines, w = contrast_section(spec)
        report += lines
        warns += w
    print(f"validated {len(built)} theme(s); {warns} contrast warning(s)")
    if args.strict and warns:
        print("\n".join(line for line in report if line.startswith(("## ", "### "))
                        or line.endswith("| WARN |")), file=sys.stderr)
        return 1
    if args.check:
        return 0

    for spec, theme, env in built:
        write_json(DIST / f"{spec['id']}.t3-theme.json", theme)
        write_json(DIST / "env" / f"{spec['id']}.json", env)
        print(f"wrote dist/{spec['id']}.t3-theme.json, dist/env/{spec['id']}.json")
    DIST.mkdir(exist_ok=True)
    (DIST / "contrast-report.md").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
    print("wrote dist/contrast-report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
