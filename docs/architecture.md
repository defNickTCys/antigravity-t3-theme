# Theme architecture

Antigravity is a single theme with Dark and Light appearances and one stylesheet. The palette supplies 61 roles per appearance, and the stylesheet derives Onyx surfaces and interaction colors from the app's role and contrast variables. The T3 Code integration described here was checked against Nightly `0.1.14-nightly.20261201.5580`.

## CSS module order

The bundled palette inherits `DEFAULT_CSS_MODULES` from [scripts/build.py](../scripts/build.py). The builder concatenates the modules in this order. An explicit palette override supplies an ordered list of unique module names without the `.css` suffix.

| Order | Module | Responsibility |
|---|---|---|
| 1 | [00-tokens.css](../src/styles/00-tokens.css) | Onyx colors, Light overrides, radii, elevation, focus, motion |
| 2 | [01-diff-colors.css](../src/styles/01-diff-colors.css) | Semantic diff and file-tree colors in the red-green scheme |
| 3 | [02-workspace.css](../src/styles/02-workspace.css) | Chrome strip, workspace cards, header brand, sidebar, shared split divider, panel tabs and clipping |
| 4 | [03-composer.css](../src/styles/03-composer.css) | Composer bezel, context row, attachment cards, compact footer, overlay scrollbar mask, scroll-to-end control, caret and selection |
| 5 | [04-chat.css](../src/styles/04-chat.css) | User messages, Markdown, work and reasoning rows, approval and subagent cards |
| 6 | [05-controls.css](../src/styles/05-controls.css) | Standalone controls, split rows, search fields, focus owners and paint transitions |
| 7 | [06-overlays.css](../src/styles/06-overlays.css) | Dialogs, sheets, popovers, menus, pickers, toasts, tooltips and Thread Details frame |
| 8 | [07-settings.css](../src/styles/07-settings.css) | Two-tone settings dialog, keycaps, library cards and settings rows |
| 9 | [08-chrome-details.css](../src/styles/08-chrome-details.css) | Terminal drawer edge, Lucide strokes and scrollbar thumbs |
| 10 | [icons.css](../src/styles/icons.css) | Generated Material Symbols weight-400 masks |
| 11 | [windows.css](../src/styles/windows.css) | Windows Electron caption clearance and right-panel tab placement |
| 12 | [linux.css](../src/styles/linux.css) | Non-Windows Electron Window Controls Overlay adjustments |
| 13 | [09-accessibility.css](../src/styles/09-accessibility.css) | Forced-colors frames and focus color, reduced-motion override |

## Selector and focus ownership

- Start with the public `THEME_CSS_HOOKS` contract. Use stable slots like `button`, `input`, `switch` and `select-trigger` for shared primitives. The [T3 Code CSS hooks reference](t3code-css-hooks.md) records the cascade and supported paint properties.
- Keep version-dependent hooks inside their feature boundaries. These include `group/details-split`, `data-right-panel-tabbar`, `data-thread-find-bar`, `data-workspace-area="settings-nav"`, the popover search wrapper and the stacked toast viewport. Recheck the DOM when updating the supported Nightly.
- Standalone controls own their radius and focus. T3 owns the joined corners and native separator in `data-slot="group"`, as well as segmented geometry and pressed states in `data-slot="toggle-group"`. The Thread Details override targets only its `group/details-split` class.
- A search wrapper owns focus while its text field is focused. Nested inputs let the wrapper show the indicator. Clear buttons, find navigation buttons and tab buttons take focus independently. Portaled menus and comboboxes style their own wrappers using the input structure, which also works while a spinner replaces the leading icon.
- The palette check measures the opaque focus ring on canvas, surface, overlay and both tinted overlays. Dark uses 72% focus mixed with the foreground and 6%/11% tints. Light uses the focus color and 5%/9% tints. Strict mode requires 3:1 on every listed surface. Forced colors use a 2px system `Highlight` outline on the same focus owners.

## Radius and motion

| Treatment | Geometry |
|---|---|
| Menu rows, Thread Details split rows, composer context rows | 8px |
| Workspace cards, popovers, toast frames | 12px |
| Modal dialogs | 16px |
| Inner composer surface | 20px |
| Composer bezel | 21px (1px inset + 4px outer frame around the 20px inner surface) |
| Composer attachment cards and file chips | 6px |
| Standalone triggers, text-field groups, tab shells and compact icon controls | Full pill |

User bubbles, keycaps, tooltip frames, chat artifacts and native segmented groups keep their own geometry. Shared controls use 120ms ease for color, background color, border color and box shadow. Reduced motion disables these transitions. The live work animation runs only when reduced motion is off.

## Retained layout exceptions

- The shell frame and its single inline divider sit below the top chrome strip. The Windows and WCO modules move the right-panel tabbar below the caption buttons and keep the native resize gutter. Tab selection paints inside the right-panel tabbar. The nested title and close controls carry focus while T3 controls drag transforms and overflow navigation.
- The composer follows Antigravity's measured proportions with scoped padding inside the measured `[data-chat-composer-form]`, whose own box is untouched: a 36px context row with 28px controls, 34px attachment-strip cards (image/video thumbnails, snapshot cards, and file rows) with a visible 16px remove button, compact 22px inline chips for in-prompt file references inside TipTap, a one-line resting editor and 28px footer actions. T3 keeps its placement and order for every control.
- The floating composer paints its scroll mask across the full width as its height changes. The main timeline retains capped scrollbar track margins (110px, or 146px with a context row), and Side Chat inherits Main Chat's timeline/composer lane and breathing room while keeping its side minimap unobtrusive until hover/focus.
- The header brand is T3 Code's own mark. Its selector matches the mark itself, so Web and Electron routes behave the same.
- Thread Details keeps its own card frame and its measured placement. Image lightboxes and panel popovers keep their transparent shells. Model picker columns and providers use the existing compact sizes. T3 and Base UI handle overlay positioning and measured chat layout.

## Artifact contract

- `dist/<id>.t3-theme.json` is the importable version-1 ThemeFile. It includes the ID, optional canvas/accent seeds and the palette's optional syntax highlights.
- `dist/env/<id>.json` contains `name`, `appearance`, `colors`, `variants` and `css`. The publisher validates these fields and atomically installs the original bytes.
- `dist/contrast-report.md` reports the measured UI, syntax and composited focus ratios. The build preserves all palette colors.
