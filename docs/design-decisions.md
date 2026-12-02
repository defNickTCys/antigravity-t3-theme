# Design decisions (ADR)

## ADR-1: Theme family

**Antigravity for T3 Code**, two themes:
- `antigravity` — primary, Dark + Light (Onyx-based, see [antigravity-tokens.md](antigravity-tokens.md)).
- `antigravity-high-contrast` — variation inspired by VS Code Dark+ / Light+.

## ADR-2: Priority rule

Where Antigravity and VS Code diverge, **Antigravity wins**. High Contrast / Dark+ conventions live only in the `antigravity-high-contrast` variation.

## ADR-3: Visual goal

Near-zero friction moving from the Antigravity Electron app to T3 Code. Covers chrome **and** internal chat/thread elements and overlays (bubbles, markdown, code blocks, composer, thread-details card, dialogs/menus/popovers). Values not verified from Onyx on disk are labelled *derived*.

## ADR-4: Platform roadmap

1. Windows primary (`.electron-windows`).
2. Linux distro-native compatibility (`.electron:not(.electron-windows)`).
3. Cross-model review.
4. Public GitHub repo and official T3 Code sharing.

## ADR-5: Typography policy

Never force `font-family` over user settings. Optional Google Sans Flex / Google Sans Code (OFL 1.1) installation is documented in the README only.

## ADR-6: Build integrity

`scripts/build.py` is the single source of truth. It validates all 61 color roles and CSS safety, and the contrast report is **informative only** — it never silently mutates colors.
