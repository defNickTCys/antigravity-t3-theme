# Antigravity for T3 Code Constitution

## Core Principles

### I. Faithful Antigravity Onyx Harmonization (Non-Destructive)
Every T3 Code element with an Antigravity equivalent matches Antigravity Onyx's exact surfaces, concentric radii (`8/12/16/20/9999px`), whisper `1px` hairlines, tactile specular top rims, pill wells (`--agy-well`), raised keys (`--agy-key`), Material Symbols, and active-only focus outlines. Every native T3 Code element without an Antigravity equivalent is harmonized to Onyx—never hidden, removed, or broken.

### II. Code-First Extraction & Live Visual Validation
Design tokens, selectors, geometry, icons, and animations are extracted directly from real **Google Antigravity** Web DOM/CSS (via `chrome-devtools` MCP on `http://127.0.0.1:9222`) and **Antigravity Desktop** (`app.asar`), replacing static image references. Visual inspection (screenshots and live views of T3 Code Web/Desktop) is used **exclusively to validate and verify results**, alongside console, network, and computed-style checks—never to approximate or recreate UI from static snapshots.

### III. Token-Derived Modularity & T3 CSS Contract
All styling lives in ordered modules (`src/styles/00-tokens.css`..`09-accessibility.css`, `icons.css`, `windows.css`, `linux.css`) with zero hardcoded hex colors outside `src/palettes/*.json`. Compiled output must pass strict WCAG contrast (`0` warnings), zero forbidden directives/external URLs, `forced-colors: active` and `prefers-reduced-motion: reduce` support, and stay within T3 Code's `100,000` UTF-16 code-unit contract without obfuscating `--agy-*` tokens, unescaping SVG `<`/`>`, or dropping `-webkit-mask-*` (reclaiming headroom cleanly via shared inheritance and deduplication).

### IV. Functional, Accessible & GitHub-Native Documentation
Documentation is bilingual (EN + PT-BR), structured functionally from general to specific, mobile-friendly (`~600px` component cards), and uses GitHub-safe static/CSS-animated SVGs derived from real theme tokens and markup (`<= 150 KiB`, no `<script>` or `foreignObject`).

### V. Clean Public Repository & Automated Quality Gates
Zero personal paths, hostnames, emails, or secrets ever enter tracked files or commits (`gitleaks` + privacy scan). All changes land through feature branches and PRs guarded by GitHub Actions CI (`Verify theme build, tests & docs`) and the active `Protect main` ruleset.

## Governance

- Amendments to this constitution require a PR updating `.specify/memory/constitution.md` and `AGENTS.md` together.
- Active specifications live under `specs/<NNN-feature-name>/`.

**Version**: 1.0.1 | **Ratified**: 2026-12-02 | **Last Amended**: 2026-12-03
