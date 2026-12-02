<div align="center">

# Antigravity for T3 Code

**Monochrome clarity, tactile depth, and native cross-platform shell polish for [T3 Code](https://github.com/pingdotgg/t3code).**

[![T3 Code](https://img.shields.io/badge/T3%20Code-Theme%20v1-121116?style=flat-square&logoColor=white)](https://github.com/pingdotgg/t3code/blob/main/docs/user/appearance.md)
[![Appearances](https://img.shields.io/badge/Appearances-Dark%20%2B%20Light-2f71e3?style=flat-square)](#themes-included)
[![WCAG Contrast](https://img.shields.io/badge/WCAG%202.x-0%20Warnings-2ea043?style=flat-square)](dist/contrast-report.md)
[![License](https://img.shields.io/badge/License-MIT%20%2F%20Apache--2.0-555555?style=flat-square)](LICENSE)

</div>

![Antigravity Dark and Light theme preview for T3 Code](assets/preview-antigravity.svg)

---

## Quick Install

### Option A — Import in T3 Code UI (Recommended)

Preserves all **61 UI color roles**, custom CSS, and full **`syntax` highlighting** (works on Desktop & Web, including `app.t3.codes`):

1. Download the theme file:
   - [**`antigravity.t3-theme.json`**](https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/antigravity.t3-theme.json) — Antigravity (Dark + Light)
   - [**`antigravity-high-contrast.t3-theme.json`**](https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/antigravity-high-contrast.t3-theme.json) — Antigravity High Contrast (Dark + Light)
2. Open T3 Code → **Settings → Appearance → Add theme → Choose files** (or **Create theme → Import**).
3. Select the downloaded `.t3-theme.json` file.

### Option B — One-Liner CLI (Local Environment Theme)

Publishes the environment theme mirror (`dist/env/<id>.json`, which omits `syntax` per [T3 Code's environment theme spec](https://github.com/pingdotgg/t3code/blob/main/docs/user/appearance.md#environment-themes)) into `~/.t3/userdata/themes/` and activates it via `t3 theme set`:

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force "$HOME\.t3\userdata\themes" | Out-Null
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/env/antigravity.json" -OutFile "$HOME\.t3\userdata\themes\antigravity.json"
t3 theme set antigravity
```

**macOS / Linux (Bash):**
```bash
mkdir -p ~/.t3/userdata/themes
curl -fsSL https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/env/antigravity.json -o ~/.t3/userdata/themes/antigravity.json
t3 theme set antigravity
```

> Replace `antigravity` with `antigravity-high-contrast` to install the High Contrast variant.
>
> **Quick switching & recovery:** Press `Ctrl+Alt+A` (`Cmd+Option+A` on macOS) to open the theme picker, `Ctrl+Alt+Shift+A` (`Cmd+Option+Shift+A`) to cycle System / Light / Dark, or run `t3 theme set t3-chat` to revert to the default theme.

---

## Themes Included

| Theme | ID | Appearances | Description |
|---|---|---|---|
| **Antigravity** | `antigravity` | Dark + Light | Primary theme derived from Antigravity's Onyx design language (`#050507` Dark canvas / `#121116` chrome; `#ffffff` Light canvas / `#f3f3f3` chrome), neutral accent surfaces, subtle top specular highlights, and a recessed concentric composer bezel. |
| **Antigravity High Contrast** | `antigravity-high-contrast` | Dark + Light | Higher-contrast borders, scrollbars, and surfaces paired with VS Code Dark+ / Light+ inspired syntax highlighting. |

Both themes define all **61 T3 Code color roles** for Dark and Light modes plus full syntax palettes, passing our configured WCAG 2.x palette and composited focus-indicator checks with **0 contrast warnings** (see [`dist/contrast-report.md`](dist/contrast-report.md)).

### Antigravity High Contrast

![Antigravity High Contrast Dark and Light theme preview for T3 Code](assets/preview-high-contrast.svg)

### Core Palette

| Role | Antigravity Dark | Antigravity Light | High Contrast Dark | High Contrast Light |
|---|---|---|---|---|
| **Canvas** | `#050507` | `#ffffff` | `#050507` | `#ffffff` |
| **Window Chrome** | `#121116` | `#f3f3f3` | `#121216` | `#f2f2f5` |
| **Surface Raised** | `#16151b` | `#ffffff` | `#19191f` | `#ffffff` |
| **Border** | `#1b1b22` | `#e4e4e8` | `#666872` | `#767682` |
| **Accent / Focus** | `#2f71e3` | `#2f75c3` | `#006bbd` / `#4daafc` | `#005fb8` |
| **Foreground** | `#ffffff` | `#0a0a0c` | `#f5f5f7` | `#0a0a0c` |

---

## Highlights

- **Google Material Symbols Core Icon Pack (weight 400, Apache-2.0):** 54 local `data:image/svg+xml` CSS masks painted via `currentColor` — zero external runtime URLs, automatic Dark/Light/High Contrast & contrast-slider adaptation, and a `@media (forced-colors: active)` fallback restoring native Lucide SVG strokes.
- **Cross-Platform Desktop & Web Shell Integration:**
  - **Unified Chrome & Workspace Canvas (Web, Windows, Linux, macOS):** merges the top bar into window chrome, frames a unified 12px conversation + right-panel card below `--workspace-topbar-height` with a crisp `z-index: 40` 1px hairline and single straight inline divider, and supports `@media (forced-colors: active)`.
  - **Windows Fluent (`.electron-windows`) & Linux/macOS WCO (`.electron.wco`):** nests right-panel tabs cleanly inside the top of the panel card (`40px`) so tabs never collide with OS window caption controls, while preserving the 6px right resize gutter on Windows.
  - **Web & Native Linux (non-`.wco`):** aligns the right-panel tabbar directly on the top chrome strip alongside the sidebar and chat header while respecting maximized-panel sidebar clearance (`--workspace-titlebar-content-left`).
- **Modular UI Styling (`src/styles/`):** styles T3 Code's `data-slot` primitives globally (buttons, inputs, combobox/modal search pills, dialogs, sheets, popovers, menus, selects, toasts, keycaps, user bubbles, markdown tables/code blocks/blockquotes, dynamic composer scrollbar masking, and transparent fullscreen media lightboxes).
- **Respects T3 Code CSS-Only Boundaries:**
  - Never overrides your configured `font-family` globally (only aligning the todo-card `<pre>` to your configured `--font-sans`).
  - Zero external `@import`, `image-set()`, `src()`, or network `url()` references (~86.5 KB / 100 KB CSS limit).
  - Respects T3 Code's contrast slider (`--contrast-*`) and `blue-orange` diff color scheme.

---

## Optional Typography Setup

This theme intentionally does not hardcode `font-family` in CSS so your T3 Code typography settings always stay in control.

For the closest match to Antigravity, install **Google Sans Flex** and **Google Sans Code** (SIL Open Font License 1.1, not bundled in this repo) directly from a pinned `google/fonts` commit with SHA-256 verification using the optional helper scripts:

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

---

## Build, Publish & Validation

No external Python dependencies are required (Python 3.10+ stdlib only):

```powershell
# Validate palettes, CSS safety rules, and WCAG 2.x contrast strictly (writes nothing)
python -I -X utf8 scripts/build.py --check --strict

# Run the standard-library regression tests
python -I -X utf8 -m unittest discover -s tests -v

# Build dist/ outputs and fail on any contrast warning
python -I -X utf8 scripts/build.py --strict

# Atomically publish local environment themes into ~/.t3/userdata/themes/
python -I -X utf8 scripts/publish_local.py --theme antigravity
python -I -X utf8 scripts/publish_local.py --theme antigravity-high-contrast

# Optional: regenerate src/styles/icons.css from Google Material Symbols (Iconify API)
python -I -X utf8 scripts/generate_icons.py
```

See the [contributor workflow and visual checklist](CONTRIBUTING.md).

### Build outputs

- `dist/<id>.t3-theme.json` — importable ThemeFile (includes `syntax`)
- `dist/env/<id>.json` — environment theme mirror (no `syntax`)
- `dist/contrast-report.md` — WCAG 2.x palette & composited focus-indicator report

## Repository Structure

```text
assets/                   Dark & Light SVG theme previews
CONTRIBUTING.md           Local development and visual verification
docs/architecture.md      CSS module order, ownership rules, and artifact contract
docs/                     Token research, T3 Code CSS hooks reference, and ADRs
LICENSES/                 Bundled third-party license texts (Apache-2.0)
src/palettes/*.json       Theme specs (61 color roles × Dark/Light + syntax)
src/styles/               Ordered CSS modules, generated icons, platform overrides, accessibility
scripts/build.py          Validator, CSS comment stripper, contrast reporter, and builder
scripts/generate_icons.py Material Symbols (weight 400) SVG data-URI mask generator
scripts/publish_local.py  Atomic installer to ~/.t3/userdata/themes
scripts/install_fonts.*   Optional Google Sans Flex & Google Sans Code installers (SHA-256 verified)
scripts/capture_t3_window.ps1, crop_png.ps1   Windows screenshot capture helpers
tests/                    Standard-library build and publisher regression tests
dist/                     Pre-built theme bundles and WCAG contrast report
```

## License & Third-Party Notices

- Theme source code and build scripts are licensed under the **MIT License** — see [`LICENSE`](LICENSE).
- Embedded **Google Material Symbols** icon masks (weight 400) are licensed under the **Apache License 2.0** (full text in [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt)), and the optional Google Fonts are licensed under **SIL OFL 1.1** — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
