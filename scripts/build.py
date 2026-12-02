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
    "css_modules": ["base", "icons", "windows", "linux"] # optional, default shown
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
DEFAULT_MODULES = ["base", "icons", "windows", "linux"]
MAX_CSS = 100_000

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

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
CSS_BAD = [
    (re.compile(r"@import", re.I), "@import is not allowed"),
    (re.compile(r"image-set\(", re.I), "image-set() is not allowed"),
    (re.compile(r"\bsrc\(", re.I), "src() is not allowed"),
    (re.compile(r"url\((?![ \t\n\f\r]*[\"']?(?:data:|#))", re.I),
     "url() only allowed with data: or #id"),
]


class BuildError(Exception):
    pass


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BuildError(f"{path.name}: cannot read JSON ({exc})")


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


def validate_css(css: str) -> list[str]:
    errs = []
    if len(css) > MAX_CSS:
        errs.append(f"css is {len(css)} chars (max {MAX_CSS})")
    for rx, msg in CSS_BAD:
        if rx.search(css):
            errs.append(msg)
    return errs


_CSS_TOKEN_RE = re.compile(r'"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'|/\*[\s\S]*?\*/')


def strip_css_comments(css: str) -> str:
    """Strip /* ... */ CSS comments outside string literals and collapse blank lines."""
    out = _CSS_TOKEN_RE.sub(lambda m: "" if m.group(0).startswith("/*") else m.group(0), css)
    return "\n".join(line.rstrip() for line in out.splitlines() if line.strip())


def load_css(modules: list[str]) -> str:
    parts = []
    for m in modules:
        p = STYLES / f"{m}.css"
        if not p.is_file():
            raise BuildError(f"missing CSS module: {p.relative_to(ROOT)}")
        cleaned = strip_css_comments(p.read_text(encoding="utf-8"))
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
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(spec["id"])):
        errors.append("id must be kebab-case [a-z0-9-]")
    if spec["appearance"] not in ("dark", "light"):
        errors.append("appearance must be 'dark' or 'light'")
        return errors
    other = "light" if spec["appearance"] == "dark" else "dark"
    validate_roles("colors", spec["colors"], errors)
    variants = spec.get("variants", {})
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


def ratio(fg: str, bg: str, base, fg_alpha_scale: float = 1.0):
    f, b = parse_hex(fg), parse_hex(bg)
    if not f or not b:
        return None
    f = (f[0], f[1], f[2], f[3] * fg_alpha_scale)
    bgc = over(b, base)
    fgc = over(f, bgc)
    l1, l2 = sorted((lum(fgc), lum(bgc)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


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
        for bg, label in (("canvas", "Focus ring @88% on canvas (non-text)"),
                          ("surface", "Focus ring @88% on surface (non-text)")):
            r = ratio(c.get("focus", ""), c.get(bg, ""), base, fg_alpha_scale=0.88)
            if r is None:
                out.append(f"| {label} | `{c.get('focus')}` | `{c.get(bg)}` | n/a | 3.0 | skipped (non-hex) |")
                continue
            ok = r >= 3.0
            warns += 0 if ok else 1
            out.append(f"| {label} | `{c.get('focus')} @88%` | `{c.get(bg)}` | {r:.2f} | 3.0 | {'OK' if ok else 'WARN'} |")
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
                modules = spec.get("css_modules", DEFAULT_MODULES)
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
    if args.check:
        return 1 if (args.strict and warns) else 0

    for spec, theme, env in built:
        write_json(DIST / f"{spec['id']}.t3-theme.json", theme)
        write_json(DIST / "env" / f"{spec['id']}.json", env)
        print(f"wrote dist/{spec['id']}.t3-theme.json, dist/env/{spec['id']}.json")
    DIST.mkdir(exist_ok=True)
    (DIST / "contrast-report.md").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
    print("wrote dist/contrast-report.md")
    return 1 if (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
