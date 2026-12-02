# T3 Code CSS hooks reference

Distilled from `themeCss.ts` (`THEME_CSS_HOOKS`, `THEME_GUIDE`) and a source-mapping pass over T3 Code's `index.css`, `appearanceContrast.ts`, `wco.ts`, `ThreadDetailsCard.tsx`, `diffRendering.ts`.

## 1. Cascade and specificity

- Theme `css` is injected in a `<style>` **after** the app's styles: equal specificity → theme wins.
- Many "theme-aware" app rules use `html[data-theme-id]` = specificity **(1,1,0)**. `:root` (0,1,0) loses against them; use `html[data-theme-id]`-level selectors or `!important`.
- Appearance scoping: `.dark` / `:root:not(.dark)`.
- Theme CSS cannot load files: no `@import`, no `image-set()`, no `src()`, `url()` only with `data:` or `#id`. Max 100,000 chars.
- Cannot reach terminal text, file tree, or diff internals — use color roles. (Diff CSS variables on the root *do* cross shadow roots, see §6.)
- Native scrollbars: `::-webkit-scrollbar`, `::-webkit-scrollbar-thumb`. Icons: `svg.lucide` (`stroke-width`, `stroke-linecap`, `stroke-linejoin`).

## 2. Official hooks (`THEME_CSS_HOOKS`, stable contract)

| Selector | Styles |
|---|---|
| `[data-message-role="user"]` | user message row |
| `[data-user-message-bubble]` | user message bubble |
| `[data-message-role="assistant"]` | assistant message row |
| `.chat-markdown` | assistant text |
| `.chat-markdown-codeblock` | code block |
| `[data-chat-composer-form]` | composer |
| `[data-slot="composer-host"]` | composer card |
| `.composer-tiptap` | composer text |
| `[data-thread-details-card]` | thread details card |
| `[data-thread-terminal-drawer]` | terminal drawer |
| `[data-settings-page-scroll]` | settings page |
| `[data-slot="button"]`, `"input"`, `"switch"`, `"select-trigger"` | controls |
| `[data-slot="dialog-popup"]`, `"popover-popup"`, `"menu-popup"`, `"tooltip-popup"` | overlays |
| `[data-slot="scroll-area-scrollbar"]`, `"scroll-area-thumb"` | overlay scrollbar |

### Extra (seen in source, **not** contract-promised — may change between releases)

`[data-timeline-row-kind]` (`"work"` observed), `.chat-markdown-codeblock-header`, `.chat-markdown-shiki`, `.chat-markdown[data-streaming]`, `[data-chat-composer-overlay]`, `[data-chat-composer-stack]`, `[data-workspace-area]`, `[data-diff-color-scheme]`, `[data-app-sidebar]`, `.chat-markdown-file-link`. No stable selectors exist for artifacts, thinking rows, or tool-call rows — verify in DevTools before use. Popups are portaled to `<body>`: they are **not** descendants of `[data-thread-details-card]`.

## 3. Safe vs forbidden properties

| Element | Safe | Forbidden (breaks layout/measurement) |
|---|---|---|
| `[data-user-message-bubble]` | `background`, `border`, `border-radius`, `box-shadow`, `color` | `width`/`max-width`, `font-size`, `padding` changes affecting wrap |
| `.chat-markdown` | `color`, `background`, `::selection` | `overflow`, `width`, `margin`, `font-size` on tables/headings (virtualized height probes) |
| `.chat-markdown-codeblock` | `border-color`, `border-radius`, `background` (app forces `--code-background` under `html[data-theme-id]`; use `!important` or set the role) | `font-size` |
| `[data-timeline-row-kind="work"]` | `color`, `background` (scoped), `border-color` | `display`, `height`, `padding`, `margin` |
| `[data-chat-composer-form]` | inner styling only | `padding`, `height` (reserved measurement) |
| `[data-slot="composer-host"]` | `border-color`, `border-radius`, `box-shadow`, `background` | layout-affecting `margin`/`outline` |
| `.composer-tiptap` | `color`, `caret-color`, `::selection` | letter/word spacing, font-feature-settings (glyph layout) |
| Overlays (`dialog/popover/menu/tooltip-popup`) | `background`, `border`, `box-shadow`, `border-radius`, `backdrop-filter` | `position`, `inset`, `transform` on the popup root |
| Measured hooks in general | colors, borders, radii, shadows | `display`, `block-size`/`height`, layout-shifting padding/margin, external `background-image` URLs |

Intentional exceptions used in `src/styles/base.css` (all non-measured or non-URL):
- `[data-chat-composer-overlay="true"]` uses a pure CSS `linear-gradient(...)` fade mask (no external URL).
- `[data-slot="composer-shell"]` uses `padding: 4px` to create Antigravity's concentric double-border bezel around `[data-slot="composer-host"]` (the measured `[data-chat-composer-form]` is untouched).
- `[data-slot="kbd"]` / `.chat-markdown kbd` set compact keycap dimensions (`22px` height) for visual parity with Antigravity keycaps.

Note: `[data-slot="popover-popup"]` with `variant="panel"` (the thread-details container) is transparent/borderless by design; put borders on the card, not the popover.

## 4. Safe double-border for `[data-thread-details-card]`

`ThreadDetailsCard.tsx` measures: `element.offsetHeight + (frame.offsetHeight - frame.clientHeight)` where `frame = element.closest("[data-thread-details-card]")`. So only the **real border** contributes to the measurement. The card has `overflow-hidden`, which clips outer shadows.

Rules:
- Use a real `border` + `box-shadow` (inset ring and/or tight outer ring).
- **No** `padding` change, **no** `anchor()`, **no** `position: fixed` (card is absolutely positioned; Base UI `collisionAvoidance` must keep working).
- Avoid huge `box-shadow` spreads (GPU cost).

```css
[data-thread-details-card] {
  border: 1px solid var(--app-theme-border);
  box-shadow:
    0 0 0 1px var(--app-theme-surface-overlay),                           /* outer ring (may clip) */
    inset 0 0 0 1px color-mix(in srgb, var(--contrast-foreground) 9%, transparent); /* inner ring */
}
```

## 5. Grain, contrast chain

- `--surface-grain: none;` on `:root` disables body/canvas grain (default is an SVG turbulence tile, `--surface-grain-size`). Opacity is baked into the SVG, so only `none` or a replacement works. The `surface-grain` utility uses the same var.
- Chain: your color roles → `--app-theme-*` (raw, from `colors`) → app semantic tokens (`--background`, `--foreground`, `--border`, …, **raw**) and `--contrast-*` (**slider-aware**).
- Slider: `--appearance-contrast-base/boost/border-boost/target` are set **inline on `<html>`** → they beat any stylesheet; setting them in theme CSS is a dead write. Boost only acts above 100%.
- Rule: use `var(--contrast-*)` in your CSS if the slider should move it; `--foreground`/`--app-theme-*` are slider-invariant. Do not redeclare `--contrast-*` (or only from your own bases).

## 6. Diffs (`@pierre/diffs`)

Variables are inherited custom properties, so root declarations cross shadow roots.

- Defaults: `--diff-addition: var(--success)`, `--diff-deletion: var(--destructive)`, `--diff-addition-foreground`/`--diff-deletion-foreground` (emerald/red 700↔400).
- `:root[data-diff-color-scheme="blue-orange"]` sets `--diff-addition` (blue), `--diff-deletion` (orange), and the Pierre sync vars `--diffs-addition-color-override`, `--diffs-deletion-color-override`, `--trees-status-*-override`, `--trees-git-*-color-override`.
- In red-green mode the `--diffs-*-override` pair is **not** set; Pierre still generates `--diffs-addition-base` / `--diffs-deletion-base` (emphasis tints) itself. To restyle diffs beyond defaults, override those too.
- **Respect `blue-orange`**: scope custom diff colors with `:root:not([data-diff-color-scheme="blue-orange"])`, or reference `--diff-addition`/`--diff-deletion` instead of hardcoding.
- Line-tint backgrounds already follow `--appearance-contrast-boost`.
- Code surface background = `--code-background` (set the `codeBackground` role).

## 7. Platform classes (on `<html>`)

| Class | When | Notes |
|---|---|---|
| `.electron` | Electron, all platforms | never auto-removed |
| `.electron-windows` | Electron on Windows | `--desktop-window-right-resize-inset: 6px` → `#root { padding-right }`. Keep 6px; zeroing it breaks the resize gutter |
| `.wco` | Electron **and** `navigator.windowControlsOverlay.visible` | dynamic (geometrychange); **not guaranteed on Windows** |

- Linux ≈ `.electron:not(.electron-windows)`.
- `--workspace-topbar-height`: `52px`; under `.wco`: `max(40px, env(titlebar-area-height, 52px))`. Changing it changes the chat header height.

## 8. Environment theme vs imported `ThemeFile`

| | Environment theme | Imported `.t3-theme.json` |
|---|---|---|
| Location | `~/.t3/userdata/themes/<id>.json` | Settings → Appearance → Import |
| Fields | `name`, `appearance`, `colors`, `variants`, `css` (+ optional `canvas`/`accent` seeds) | `version: 1`, `id`, `name`, `appearance`, `colors`, `variants`, `syntax`, `css` (+ seeds) |
| `syntax` | **dropped** (`environmentThemeDefinition()`) | **preserved** |

With all 61 roles explicit, `canvas`/`accent` seeds are redundant and omitted from the environment mirror.

## Open gaps

The runtime applier (where `--app-theme-*` is written and `data-theme-id`/`.dark` set) was not in the extract; behavior above is inferred from `themePalette.ts`, `index.css` rules and the docs.
