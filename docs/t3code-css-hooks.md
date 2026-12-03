# T3 Code CSS hooks reference

Distilled from `THEME_CSS_HOOKS`, `THEME_GUIDE` and the shipped styles and component markup in T3 Code Nightly `0.1.14-nightly.20261201.5580`.

## 1. Cascade and specificity

- T3 Code loads theme `css` into a constructed `CSSStyleSheet` and adds it to `document.adoptedStyleSheets`. It follows document stylesheets in the cascade. Origin, importance, layers and specificity still determine the winning declaration.
- `html[data-theme-id]` has specificity **(0,1,1)**. `:root` has **(0,1,0)**. Account for the entire selector and its cascade layer before increasing specificity.
- Appearance scoping: `.dark` / `:root:not(.dark)`.
- Theme CSS cannot load files: no `@import`, no `image-set()`, no `src()`, `url()` only with `data:` or `#id`. Max 100,000 UTF-16 code units.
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

### Version-dependent hooks

`[data-timeline-row-kind]` (`"work"` observed), `.chat-markdown-codeblock-header`, `.chat-markdown-shiki`, `.chat-markdown[data-streaming]`, `[data-chat-composer-overlay]`, `[data-chat-composer-stack]`, `[data-workspace-area]`, `[data-diff-color-scheme]`, `[data-app-sidebar]`, `.chat-markdown-file-link`. Check artifact, thinking and tool-call markup in DevTools after an app update.

| Area | Nightly hooks |
|---|---|
| Joined and segmented controls | `[data-slot="group"] > [data-slot="separator"]`, `[data-slot="toggle-group"] > [data-slot="toggle"]` |
| Thread Details split | `[data-thread-details-card] [role="group"][class~="group/details-split"]` |
| Right-panel tabs | `[data-right-panel-tabbar]` scopes `[data-active-tab]` and `[data-selected-tab="true"]`. Nested buttons carry keyboard focus. |
| Search | `[data-thread-find-bar]` contains an input group. Sidebar and `[data-workspace-area="settings-nav"]` own their search wrappers. Menu and combobox search wrappers are matched by the contained input. |
| Menus and toasts | `[data-slot="menu-sub-trigger"]`, `[data-slot="toast-popup"]`, `[data-slot="toast-viewport"] > [data-position]` |
| Thread timeline | `[data-thread-now-line]`, `[data-chat-thread-status-line]`, `[data-minimap-strip]` |
| Composer | `[data-composer-banner-row]`, `[data-slot="composer-banner-actions"]`, `[data-slot="voice-input-pill"]` |
| Sortable items | `[aria-roledescription="sortable"]` |
| Preview and media | `[data-preview-url-input]`, `[data-preview-view]`, `--media-width` |
| Diff files | `[data-diff-file-key]`, `[data-diff-copy-path]`, `[data-resolved-threads]` |
| Terminal | `[data-terminal-owner]` |
| Command menu | `[data-slot="command-group-label"]`, `[data-slot="command-shortcut"]`, `[data-slot="command-footer"]` |
| Scheduled tasks | `#scheduled-task-prompt` |

Portaled descendants such as a branch picker menu mount under the document body. Style the trigger through the Thread Details card and the menu through its own popup slot.

## 3. Safe vs forbidden properties

| Element | Safe | Forbidden (breaks layout/measurement) |
|---|---|---|
| `[data-user-message-bubble]` | `background`, `border`, `border-radius`, `box-shadow`, `color` | `width`/`max-width`, `font-size`, `padding` changes affecting wrap |
| `.chat-markdown` | `color`, `background`, `::selection` | `overflow`, `width`, `margin`, `font-size` on tables/headings (virtualized height probes) |
| `.chat-markdown-codeblock` | `border-color`, `border-radius`, `background` (app forces `--code-background` under `html[data-theme-id]`; use `!important` or set the role) | `font-size` |
| `[data-timeline-row-kind="work"]` | `color`, `background` (scoped), `border-color` | `display`, `height`, `padding`, `margin` |
| `[data-chat-composer-form]` | inner styling only | `padding`, `height` (reserved measurement) |
| `[data-slot="composer-host"]` | `border-color`, `border-radius`, `box-shadow`, `background` | layout-affecting `margin`/`outline` |
| `.composer-tiptap` | `color`, `caret-color`, `::selection`, one-line resting `min-height` | letter/word spacing, font-feature-settings (glyph layout) |
| Overlays (`dialog/popover/menu/tooltip-popup`) | `background`, `border`, `box-shadow`, `border-radius`, `backdrop-filter` | `position`, `inset`, `transform` on the popup root |
| Measured hooks in general | colors, borders, radii, shadows | `display`, `block-size`/`height`, layout-shifting padding/margin, external `background-image` URLs |

The [architecture guide](architecture.md) records the layout exceptions and module owners.

- `[data-chat-composer-overlay="true"]` uses a pure CSS `linear-gradient(...)` fade mask (no external URL).
- `[data-slot="composer-shell"]` uses `padding: 4px` to create Antigravity's concentric double-border bezel around `[data-slot="composer-host"]` (the measured `[data-chat-composer-form]` is untouched).
- `[data-chat-composer-body]`, `[data-chat-composer-footer]` and `[data-slot="composer-context-strip"]` set compact padding and control sizes inside the composer form, which T3 measures as a whole, so the new height is picked up naturally.
- `[data-slot="kbd"]` and `.chat-markdown kbd` set a compact 22px height.
- Workspace and platform modules place the right-panel tabbar around titlebar controls. Its nested buttons own focus, and the app keeps the tab shell's drag transform and transition.

Panel popovers and popovers containing `[data-thread-details-card]` keep their transparent frame, including in forced colors. Thread Details paints its own border. Media lightboxes retain their transparent dialog shell.

## 4. Thread Details frame and split rows

`ThreadDetailsCard.tsx` measures: `element.offsetHeight + (frame.offsetHeight - frame.clientHeight)` where `frame = element.closest("[data-thread-details-card]")`. So only the **real border** contributes to the measurement. The card has `overflow-hidden`, which clips outer shadows.

The theme recolors the existing border and adds overlay elevation. Leave card padding and positioning to T3 and Base UI. Its `group/details-split` rows use an 8px outer radius, square joined corners and the existing span divider. Focus sits inside each segment and remains visible at the divider.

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

The build produces the two artifact shapes from the same palette and CSS. See the [artifact contract](architecture.md#artifact-contract).
