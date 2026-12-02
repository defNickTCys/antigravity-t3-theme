# Agent instructions

## Design principle: T3 Code × Antigravity

- Treat this as a T3 Code theme inspired by Antigravity Onyx.
- Harmonize native T3 Code elements that have no Antigravity equivalent with Onyx:
  use its palette, 8/12/16/9999px radius scale, 1px hairlines, 6%/11% tints,
  and Material Symbols.
- Apply this to ThreadDetailsCard drag handles and repository sections, the
  Git/Worktree composer context strip, Diff segmented toggle groups, subagent
  group cards, approval banners, and the terminal drawer.
- Never remove, hide, or discard native T3 Code features or icons.
- Do not modify equivalent elements that already match cleanly.

## CSS architecture and selector discipline

- Edit the ordered modules `src/styles/00-tokens.css` through
  `09-accessibility.css`, plus `windows.css` and `linux.css` as needed;
  `icons.css` is generated. Follow the ownership and order in
  [architecture](docs/architecture.md).
- Scope pill (`9999px`) exclusions to direct children of joined groups:
  `[data-slot="group"] > *`, `[data-slot="toggle-group"] > *`, and
  `[role="group"][class~="group/details-split"] > *`.
- Never stack container `--agy-tint` beneath a hovered segment's
  `--agy-tint-strong`.
- Keep `--agy-focus-ring` opaque and at least 3.0:1 against plain and tinted
  overlays; preserve `forced-colors: active` and `prefers-reduced-motion: reduce`.
- Stay within the T3 Code CSS contract: at most 100,000 UTF-16 code units,
  zero external URLs, and no `@import`, `image-set()`, or `src()`.

## Documentation and visuals

- Keep `README.md` and `README.pt-BR.md` concise and bilingual; move details
  into `docs/` and `docs/pt-BR/`.
- Keep component visuals and tables mobile-friendly: aim for ~600px
  single-component cards and compact two- or three-column tables.
- Prefer previews and verification captures derived from compiled HTML/CSS
  when validating live visual behavior.

## Required gates before PR or merge

- Run `python -I -X utf8 scripts/build.py --strict`.
- Run `python -I -X utf8 scripts/build.py --check --strict`.
- Run `python -I -X utf8 -m unittest discover -s tests -v`.
- Run `gitleaks dir --redact -v` and a privacy scan for personal paths,
  usernames, and emails; resolve all findings.
- Directly inspect Desktop App (`.electron-windows`) and Web
  (`:root:not(.electron)`) against the Antigravity reference.
- Publish through a feature branch and PR; never push directly to `main`.
