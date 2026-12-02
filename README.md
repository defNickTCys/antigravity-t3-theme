# Antigravity for T3 Code

A theme family that brings the look, tactile depth, and monochrome clarity of the Antigravity desktop app to [T3 Code](https://t3.codes).

## Themes Included

| Theme | ID | Appearances | Description |
|---|---|---|---|
| **Antigravity** | `antigravity` | Dark + Light | Primary theme derived from Antigravity's Onyx design language (`#050507` Dark canvas / `#121116` chrome; `#ffffff` Light canvas / `#f3f3f3` chrome), neutral accent surfaces, subtle top specular highlights, and a recessed concentric composer bezel. |
| **Antigravity High Contrast** | `antigravity-high-contrast` | Dark + Light | Higher-contrast borders and surfaces paired with VS Code Dark+ / Light+ inspired syntax highlighting. |

Both themes define all **61 T3 Code color roles** for Dark and Light modes plus full syntax palettes, passing our configured WCAG 2.x palette and composited focus-indicator checks with **0 contrast warnings** (see [`dist/contrast-report.md`](dist/contrast-report.md)).

## Highlights

- **Google Material Symbols Core Icon Pack (weight 400, Apache-2.0):** 54 local `data:image/svg+xml` CSS masks painted via `currentColor` — zero external runtime URLs, automatic Dark/Light/High Contrast & contrast-slider adaptation, and a `@media (forced-colors: active)` fallback restoring native Lucide SVG strokes.
- **Cross-Platform Desktop & Web Shell Integration:**
  - **Unified Chrome & Workspace Canvas (Web, Windows, Linux, macOS):** merges the top bar into window chrome, frames a unified 12px conversation + right-panel card below `--workspace-topbar-height` with a crisp `z-index: 40` 1px hairline and single straight inline divider, and supports `@media (forced-colors: active)`.
  - **Windows Fluent (`.electron-windows`) & Linux/macOS WCO (`.electron.wco`):** nests right-panel tabs cleanly inside the top of the panel card (`40px`) so tabs never collide with OS window caption controls, while preserving the 6px right resize gutter on Windows.
  - **Web & Native Linux (non-`.wco`):** aligns the right-panel tabbar directly on the top chrome strip alongside the sidebar and chat header with zero extra vertical offset.
- **Primitive-First UI Styling (`src/styles/base.css`):** styles T3 Code's `data-slot` primitives globally (buttons, inputs, combobox/modal search pills, dialogs, sheets, popovers, menus, selects, toasts, keycaps, user bubbles, markdown tables/code blocks/blockquotes, and transparent fullscreen media lightboxes).
- **Respects T3 Code CSS-Only Boundaries:**
  - Never overrides your configured `font-family` globally (only aligning the todo-card `<pre>` to your configured `--font-sans`).
  - Zero external `@import`, `image-set()`, `src()`, or network `url()` references (~84 KB / 100 KB CSS limit).
  - Respects T3 Code's contrast slider (`--contrast-*`) and `blue-orange` diff color scheme.

## Installation

### Option A — Import in T3 Code UI (Recommended)

Preserves both UI colors and custom `syntax` highlighting:

1. Open T3 Code → **Settings → Appearance → Add theme → Choose files**.
2. Select [`dist/antigravity.t3-theme.json`](dist/antigravity.t3-theme.json) or [`dist/antigravity-high-contrast.t3-theme.json`](dist/antigravity-high-contrast.t3-theme.json).

### Option B — Local Environment Theme

Installs the environment mirror (`dist/env/<id>.json`, which omits `syntax` per T3 Code's environment theme specification) atomically into `~/.t3/userdata/themes/<id>.json` and optionally activates it via `t3 theme set`:

```powershell
# Antigravity (primary)
python -I -X utf8 scripts/publish_local.py --theme antigravity --set

# Antigravity High Contrast
python -I -X utf8 scripts/publish_local.py --theme antigravity-high-contrast --set
```

Add `--dry-run` to preview the target path without writing files.

## Optional Typography Setup

This theme intentionally does not hardcode `font-family` in CSS so your T3 Code typography settings always stay in control.

For the closest match to Antigravity, install **Google Sans Flex** and **Google Sans Code** (SIL Open Font License 1.1, not bundled in this repo) directly from Google Fonts using the optional helper scripts:

- **Windows (PowerShell):**
  ```powershell
  pwsh -File scripts/install_fonts.ps1
  ```
- **Linux (Bash):**
  ```bash
  bash scripts/install_fonts.sh
  ```

Then configure **T3 Code → Settings → Appearance → Typography**:

- **Interface / Composer font:** `Google Sans Flex`
- **Code font:** `Google Sans Code`
- **Terminal font:** keep your preferred monospace / Nerd Font

Restart T3 Code if the newly installed font families do not appear immediately.

## Build & Validation

No external Python dependencies are required (Python 3.10+ stdlib only):

```powershell
# Validate palettes, CSS safety rules, and WCAG 2.x contrast strictly (writes nothing)
python -I -X utf8 scripts/build.py --check --strict

# Build dist/ outputs and fail on any contrast warning
python -I -X utf8 scripts/build.py --strict

# Optional: regenerate src/styles/icons.css from Google Material Symbols (Iconify API)
python -I -X utf8 scripts/generate_icons.py
```

Build outputs:
- `dist/<id>.t3-theme.json` — importable ThemeFile (includes `syntax`)
- `dist/env/<id>.json` — environment theme mirror (no `syntax`)
- `dist/contrast-report.md` — informative WCAG 2.x contrast table (colors are never auto-mutated)

## Repository Structure

```text
docs/                     Token research, T3 Code CSS hooks reference, and ADRs
src/palettes/*.json       Theme specs (61 color roles × Dark/Light + syntax)
src/styles/               CSS modules concatenated in order: base, icons, windows, linux
scripts/build.py          Validator, CSS comment stripper, contrast reporter, and builder
scripts/generate_icons.py Material Symbols (weight 400) SVG data-URI mask generator
scripts/publish_local.py  Atomic installer to ~/.t3/userdata/themes
scripts/install_fonts.*   Optional Google Sans Flex & Google Sans Code installers (Windows/Linux)
scripts/capture_t3_window.ps1, crop_png.ps1   Windows screenshot capture helpers
dist/                     Pre-built theme bundles and WCAG contrast report
```

## License & Third-Party Notices

- Theme source code and build scripts are licensed under the **MIT License** — see [`LICENSE`](LICENSE).
- Embedded **Google Material Symbols** icon masks (weight 400) are licensed under the **Apache License 2.0** (full text in [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt)), and the optional Google Fonts are licensed under **SIL OFL 1.1** — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
