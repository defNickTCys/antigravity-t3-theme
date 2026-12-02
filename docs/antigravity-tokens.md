# Antigravity design tokens (verified local extraction)

Source: local install of **Antigravity 2.37.0** (VS Code base 44.9.1).

> The Hub UI is served **at runtime by the local language server**, not as static files inside `app.asar`. Anything not found on disk is marked *derived* below.

## Rosetta Stone

`antigravity-ui/dist/remote/sshPrompts.js:269-301` (from the local Antigravity installation) — the Hub default theme is `agent_ui_toolkit`'s **Onyx** theme.

### Onyx Dark

| Token | Value |
|---|---|
| `--background` | `#070708` |
| `--card` | `#131317` |
| `--foreground` | `#FFFFFF` |
| `--secondary-foreground` | `#BCBDC6` |
| `--muted-foreground` | `#87888F` |
| `--primary` | `#2F71E3` |
| `--primary-foreground` | `#FFFFFF` |
| `--secondary` | `rgb(255 255 255 / 0.075)` |
| `--border` (stronger contrast) | `rgb(255 255 255 / 0.11)` |
| `--error` | `#DE5555` |
| `--focus-ring` | `color-mix(in srgb, var(--primary) 55%, transparent)` |

### Onyx Light

| Token | Value |
|---|---|
| `--background` | `#FFFFFF` |
| `--card` | `#FFFFFF` |
| `--foreground` | `#0A0A0C` |
| `--secondary-foreground` | `#3F3F46` |
| `--muted-foreground` | `#71717A` |
| `--primary` | `#2F75C3` |
| `--primary-foreground` | `#FFFFFF` |
| `--secondary` | `rgb(10 10 12 / 0.06)` |
| `--border` | `rgb(10 10 12 / 0.11)` |
| `--error` | `#CB3D3D` |

## Shell / window chrome defaults

From `dist/utils.js:532,798-799`, `provisionSplash.js`, `disconnectedPage.js`:

| | Background | Subtle | Line |
|---|---|---|---|
| Dark | `#131313` | `#9A9A9A` | `#3C4043` |
| Light | `#FAFAFA` | `#6B6E76` | `#DADCE0` |

## Surfaces, radii, shadows

- Crisp **1px hairlines** (~11% alpha).
- Radii: `12px` cards, `8px` inner surfaces/buttons, `9999px` pill controls in Onyx dialogs.
- Near-zero shadow: `0 1px 2px rgb(0 0 0 / 0.05)`.
- **Zero background grain/noise texture.**
- `-webkit-font-smoothing: antialiased`.
- Thin crisp icon strokes: `1.2–1.75`, round caps/joins.

## Typography

Google Sans / Inter / system-ui. Body `14px/20px`. Weights 400–700.

## NOT found on disk (verified vs derived)

The following were **not** available in static files; any values in the theme are *derived from visual reference*, not verified Onyx:

- Hub runtime chat CSS bundle (message bubbles, markdown, composer details)
- Scrollbar rules
- Code font
- Diff colors (addition/deletion)

Verified Onyx = everything in the tables above. Everything else = derived; flag it as such in commits/PRs.
