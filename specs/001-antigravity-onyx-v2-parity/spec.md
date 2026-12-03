# Feature Specification: Antigravity Onyx v2 Parity, CSS Budget Headroom & GitHub Pages

**Feature Branch**: `001-antigravity-onyx-v2-parity`
**Created**: 2026-12-02
**Status**: Ready for Planning & Parallel Execution (Session Handoff)
**Baseline Commit**: `main` after PR #4 (`346c991` — CI green, `Protect main` ruleset active)

---

## Executive Context (Handoff Summary)

PR #1–#4 delivered the modular 13-file CSS architecture, 32 regression tests, `AGENTS.md`, GitHub Actions CI (`.github/workflows/ci.yml`), `Protect main` branch ruleset, 64 Material Symbols (+2 context overrides) with fixed `panel-left`/`panel-right` orientation, circular timeline minimap dots, floating pill terminal toolbar, raised Onyx right-panel tabs, pill well `toggle-group`/`Permissions`, zero double focus rings, and 9 mobile-first component SVGs.

**Current baseline metrics:**
- Compiled CSS UTF-16: **`98,964 / 100,000`** (`1,036` units remaining — **must optimize first** before adding new surface CSS).
- Contrast gate: `412 OK, 0 WARN`. Tests: `32/32 OK`.
- Live browser debugging: `chrome-devtools` MCP registered in T3 Code environment, Antigravity ACP (both accounts), Claude (`--scope user`), and Codex, connected to Chrome on `http://127.0.0.1:9222` with both **Google Antigravity 2.37.0** and **T3 Code Web** (`app.t3.codes`, Antigravity theme imported) open side by side.
- Active Labs setting in T3 Code: **"Boring sidebar (group by project)"** enabled (aligns with Antigravity's `Projects` hierarchy).

---

## Scope (Organized General → Specific)

### Workstream 1 — CSS Compiler Budget Recovery (Blocker / P0)
**Goal:** Reduce compiled CSS from `98,964` to **`<= 80,000–85,000` UTF-16 code units** per theme while keeping `src/styles/*.css` human-readable and `--agy-*` custom properties public.

- **FR-1.1:** Implement a lossless, deterministic CSS token compactor in `scripts/build.py` (preserving descendant combinators, `calc()` operator spacing, strings, escape terminators, and `data:` URLs) — estimated saving `~5,700` units.
- **FR-1.2:** Unquote single-identifier attribute selector values (e.g., `[data-slot="button"]` → `[data-slot=button]`) safely via token parsing — estimated saving `~1,276` units.
- **FR-1.3:** Factor the 4× repeated Lucide selector in `scripts/generate_icons.py` using CSS nesting (`& > *` and nested `@media (forced-colors: active)`) and omit redundant default `fill='%23000'` in SVG mask data URIs — estimated saving `~4,700` units.
- **FR-1.4:** Deduplicate repeated control selector lists in `src/styles/05-controls.css` without altering specificity or split-group exclusions.
- **FR-1.5:** Add regression unit tests in `tests/test_build.py` covering `calc()` preservation, attribute unquoting edge cases, `forced-colors` nesting, and deterministic output.

### Workstream 2 — Live Antigravity 2.37.0 Direct DOM Parity (P1)
**Goal:** Replace image-based references with real HTML/CSS/DOM/SVG code extracted directly from live **Google Antigravity Web** (`chrome-devtools` MCP on `127.0.0.1:9222`) and **Antigravity Desktop** (`app.asar`), using visual inspection **exclusively to validate results** on **T3 Code** (Web + Desktop).

- **FR-2.0 — Auto-Focused Popover Search Discipline (from thread `15c51626` retrospective):** Verify auto-focused search inputs inside popovers/modals (`Pesquisar modelos...`, `Find in thread`, combobox search) against live Antigravity's actual focus rules (`body[data-agy-theme]`) so resting/auto-focused state uses a calm neutral border unless actively focused via explicit interaction.

- **FR-2.1 — Brand Logo / Header Emblem:** Evaluate and design a clean Antigravity-inspired emblem complementing `T3 Code` in the top-left sidebar header (respecting T3 Code branding and dark/light/HC legibility). **Decision (PR #15 review):** the header keeps T3 Code's own mark exclusively, restyled for Onyx contrast; no Antigravity emblem is added.
- **FR-2.2 — Prompt Composer Micro-Parity & Attachments:**
  - Live Antigravity composer measurements extracted from `.surface-composer`: outer frame `21px` radius (`#0D0D11`, `p-px`), `36px` top context strip (`This Computer v | project v | main v`), inner card `20px` radius (`#15151A`, `4px` pad, top highlight `inset 0 1px 0 rgba(255,255,255,0.08)` brightening on `:focus-within`), attachment row inside top of inner card separated by `1px` `border-b` (`4px` pad, `4px` gap) with compact colored extension badges (`MD`, `JSON`, etc.) + square image thumbnails, and `32px` footer (`+` + model on left, permissions + `28px` circular send button on right).
  - Align T3 Code's composer spacing, attachment chip row, hover/focus specular rim, and evaluate safe CSS layout alignment for equivalent controls (preserving DOM/keyboard tab order and never hiding native controls).
- **FR-2.3 — Grouped-by-Project Sidebar (`Labs: Boring sidebar`):** Inspect and refine project headers, thread rows, hover actions, and active-row raised styling (`--onyx-selected` `#1F1F24` + top rim) under T3 Code's grouped-by-project sidebar mode.
- **FR-2.4 — Chat Turn Progress, Artifacts & Native Animations:** Inspect real active/historical conversations in live Antigravity via `chrome-devtools` (including creating a live test conversation if helpful) to extract exact turn-progress animations, reasoning/tool states, artifact cards, file/image attachment rendering in sent messages, and Material Symbol icons, mapping them to T3 Code equivalents (`[data-timeline-row-kind="work"]`, `[data-v2-item-type="reasoning"]`, `[data-subagent-group]`, `[data-v2-item-type="approval_request"]`, sent attachments).
- **FR-2.5 — Remaining Uncovered T3 Code Surfaces (from upstream `f3e735b5` audit):**
  - **P1:** Preview address & find bars (`[data-preview-url-input]`, `[data-preview-view] [role="search"]`), Voice recording pill (`[data-slot="voice-input-pill"]`), Diff navigation & review controls (`[data-diff-file-key]`, `[data-diff-copy-path]`, `[data-resolved-threads][aria-expanded="true"]`), Terminal right-panel vs drawer placement (`[data-terminal-owner="right-panel"|"drawer"]`), and live `Add a theme` / `Create theme` modals.
  - **P2:** Command palette hierarchy (`[data-slot="command-group-label"]`, `[data-slot="command-shortcut"]`, `[data-slot="command-footer"]`) and Scheduled Tasks dialog (`#scheduled-task-prompt`).
- **FR-2.6 — Live Browser Diagnostics:** Run `list_console_messages` and `list_network_requests` on `app.t3.codes` with the theme active to confirm zero theme-induced console or network errors.

### Workstream 3 — GitHub Pages, Animated SVGs & Community Distribution (P1–P2)
**Goal:** Deliver a functional, general-to-specific documentation experience and publish to community directories.

- **FR-3.1 — Installation Docs Update (`docs/installation.md` & `docs/pt-BR/installation.md`):** Document the official distinction between **Desktop / Local Server** (`t3 theme set` / `~/.t3/userdata/themes/`), **Hosted Web (`app.t3.codes`)** (`Settings → Appearance → Add theme → Choose files / Theme JSON`), keyboard shortcuts (`Ctrl+Alt+A` / `Cmd+Option+A`, `Ctrl+Alt+Shift+A`), and recovery (`t3 theme set t3-chat`).
- **FR-3.2 — GitHub Pages Documentation Site (5 functional sections, General → Specific):**
  1. **Overview** (workspace showcase, Dark/Light compare, direct `.t3-theme.json` downloads)
  2. **Install & Recover** (Web, Desktop, CLI, Environment mirror, recovery)
  3. **Workspace Tour** (end-to-end task flow: Sidebar → Composer → Chat/Agents → Terminal → Diff/Review → Preview)
  4. **Design & Accessibility** (Onyx tokens, focus rings, pill wells, Material Symbols, WCAG contrast, `forced-colors`, `prefers-reduced-motion`)
  5. **Reference** (upstream revision, selector ownership, UTF-16 budget, contrast report, platform differences, notices)
- **FR-3.3 — GitHub-Safe Animated SVGs (Hydrogen XHigh):** Compose animated SVG showcases copying real theme CSS tokens/markup, using pure CSS `@keyframes` gated by `@media (prefers-reduced-motion: no-preference)`, complete static fallback frame, inline Material Symbols, `<= 150 KiB`, zero `<script>`/`foreignObject`/external fonts. Verify playback in both GitHub README and GitHub Pages `<img>`.
- **FR-3.4 — Community Distribution (when requested):** Submit `antigravity` to `t3themes.com` (`SunkenInTime/t3-themes`) and publish the prepared X launch post when the user signals readiness.

---

## Suggested Parallel Execution Plan for Next Thread

Track and close sequentially via **1 Issue = 1 short thread = 1 PR (`Closes #N`)**:
- **Issue #7 (P0):** CSS compiler UTF-16 budget recovery (`98.9k -> <=85k`) — `scripts/build.py`, `scripts/generate_icons.py`, `tests/`.
- **Issue #8 (P1):** Header emblem, composer micro-parity & attachments, grouped-by-project sidebar (`Labs`) — direct Antigravity DOM/CSS extraction (`chrome-devtools` `9222` + `app.asar`).
- **Issue #9 (P1):** Chat turn-progress/animations/artifacts, auto-focused search discipline, remaining P1/P2 T3 surfaces & zero console/network error check.
- **Issue #10 (P1):** Bilingual install guides (`app.t3.codes` vs Local), refresh existing SVGs to match live theme (`toggle-group` pill well), GitHub-safe CSS-animated SVGs (Hydrogen XHigh), and 5-section GitHub Pages site.
- **Issue #11 (P2):** Community distribution (`t3themes.com` / `SunkenInTime/t3-themes` & X launch post when approved).

## Success Criteria
- `scripts/build.py --check --strict`: `0` contrast warnings, compiled CSS `<= 100,000` UTF-16 code units. Keep CSS clean and non-duplicated; do not obfuscate `--agy-*` tokens or drop SVG escaping or `-webkit-mask-*` compatibility to chase an artificial cap.
- `unittest`: all existing + new compiler tests green.
- Live Chrome (`9222`) visual sign-off on T3 Code Web + Desktop parity against live Antigravity (`0` console/network errors).
- `gitleaks` & privacy scan `0` findings; CI `Verify theme build, tests & docs` green on PR.
