English | [Português (BR)](pt-BR/components.md)

# Component Anatomy & UX Details

[← README](../README.md)

Each major UI component customized by **Antigravity for T3 Code** is documented below with a mobile-friendly visual reference and links to the CSS module that owns it.

## 1. Unified chrome & workspace

![Unified cross-platform shell — Antigravity Dark](../assets/component-shell.svg)

- Merges the top bar into window chrome above a framed `12px` conversation + right-panel canvas with a single straight `1px` inline divider.
- **Windows Fluent** (`.electron-windows`) and **Electron WCO** (`.electron.wco`) place right-panel tabs cleanly inside the panel card (`40px`) below OS caption controls while preserving the `6px` right resize gutter on Windows.
- **Web & native Linux** (non-`.wco`) align panel tabs directly on the top chrome strip while respecting `--workspace-titlebar-content-left` when the panel is maximized.
![Desktop app and web shell comparison](../assets/component-shells-compare.svg)

- Right-panel header tabs use raised Onyx `9999px` pills (`--agy-key` / `--agy-key-shadow`), circular `28px` action buttons, and balanced Side Chat subheaders.
- Modules: [02-workspace.css](../src/styles/02-workspace.css), [windows.css](../src/styles/windows.css), [linux.css](../src/styles/linux.css).

## 2. Prompt Composer & dynamic scrollbar

![Prompt Composer, warning banner and scrollbar](../assets/component-composer.svg)

- A concentric `20px` outer bezel with a `4px` inset frames the `16px` composer card; the warning banner attaches to the composer.
- The top attachment strip uses compact `34px` bordered cards with an always-visible `16px` remove button (matching Antigravity), while files referenced inline inside the T3 prompt stream use compact `22px` Onyx chips with a soft-tinted file-type icon badge; the editor rests at one line, with `28px` context and footer controls.
- `[data-chat-composer-overlay="true"]` masks the scrollbar across 100% of the width at the composer’s live top edge, including when attachments or multiline prompts expand it. The circular Scroll to end button remains available.
- Module: [03-composer.css](../src/styles/03-composer.css), [04-chat.css](../src/styles/04-chat.css).

## 3. Chat timeline, Markdown & native agent cards

![Chat timeline and native agent cards](../assets/component-chat-agents.svg)

- User messages use `18px` bubbles; Markdown code blocks and tables use Onyx surfaces. Reasoning and Work use accordions.
- Native T3 Code elements without an Antigravity equivalent, including Subagent groups, Approval Request cards and Side Chat actions, are harmonized to Onyx without hiding or removing native controls.
- Module: [04-chat.css](../src/styles/04-chat.css).

## 4. ThreadDetailsCard split rows

![ThreadDetailsCard split rows showcase](../assets/component-split-rows.svg)

- Scoped specifically to `[role="group"][class~="group/details-split"]` so collapsible repository sections (`ThreadRepositorySections`) keep their native layout.
- `8px` outer corners with joined inner edges squared on both segments and their `::before` paint layers; no `overflow: hidden` clipping keyboard focus.
- **Non-stacked hover:** inactive companion segment receives `--agy-tint` (`6%`), active/open segment receives `--agy-tint-strong` (`11%`), separated by a single `--agy-line-strong` divider.
- Branch combobox (`main`) and composer context controls use flat transparent `8px` row geometry instead of standalone pills.
- Module: [05-controls.css](../src/styles/05-controls.css).

## 5. Header splits, segmented toggles, pills & Material Symbols

![Header splits, segmented toggles, pills and Material Symbols showcase](../assets/component-controls-icons.svg)

- **Header split buttons** (`[data-slot="group"]` in `OpenInPicker`, `FilePreviewPanel`, `ProjectScriptsControl`) preserve native joined corners and a single `[data-slot="separator"]`.
- **Segmented toggle groups** (`[data-slot="toggle-group"]`, e.g. Diff `Stacked | Split`) and composer permissions (`[data-composer-permissions]`) use a `9999px` pill well (`--agy-well`) and a raised active pill (`--agy-key`), with `Highlight` outlines in `forced-colors: active`.
- **Material Symbols Weight-400 Core Pack:** 64 local `data:image/svg+xml` masks (plus 2 context overrides) painted via `currentColor` (zero external URLs, Apache-2.0, automatic Lucide stroke fallback in `forced-colors`).
- Modules: [05-controls.css](../src/styles/05-controls.css), [icons.css](../src/styles/icons.css), [08-chrome-details.css](../src/styles/08-chrome-details.css).

## 6. 360° search pills, model picker, settings & terminal

![360-degree focus search pill and menu showcase](../assets/component-search-menu.svg)

![Model picker, settings and terminal drawer](../assets/component-picker-settings.svg)

- The three-column Model Picker uses a solid `#1a1920` surface and a 360° search pill. Two-tone Settings include a circular Clerk profile avatar and keycaps; the terminal opens in a drawer.

- Search wrappers across popovers, comboboxes, command palette, sidebar, `[data-workspace-area="settings-nav"]`, and `[data-thread-find-bar]` own a single unbroken 360° opaque focus ring (`>= 3.88:1` even on strong-tinted overlays).
- Focus outlines belong strictly to the active outer focus owner: nested inputs never receive a second ring, and resting or non-active controls receive none.
- Menu rows (`menu-item`, `menu-sub-trigger`, `select-item`, `combobox-item`, `command-item`, `[data-effort-row]`) use instant keyboard highlighting (`8px` radius, inset focus ring with zero neighbor overlap).
- Overlays use solid flat Onyx surfaces (`#1a1920` Dark / `#ffffff` Light) with zero backdrop blur.
- Modules: [05-controls.css](../src/styles/05-controls.css), [06-overlays.css](../src/styles/06-overlays.css), [07-settings.css](../src/styles/07-settings.css).

## 7. Composer details & Onyx toasts

![Concentric composer bezel and solid Onyx toast showcase](../assets/component-composer-toast.svg)

- **Concentric bezel:** `20px` outer shell with `4px` inset framing the `16px` inner composer card and top context strip (`Checkout local` / `main`).
- **Dynamic scrollbar mask:** `[data-chat-composer-overlay="true"]` masks 100% width right at the composer's live top edge so the `6px` pill scrollbar never extends alongside an expanded composer (attachments or multi-line prompts).
- **Stacked & anchored toasts:** solid Onyx overlay card with a single hairline (`:not(:has(> [data-slot="toast-popup"]))` prevents double framing) and `9999px` pill actions.
- Modules: [03-composer.css](../src/styles/03-composer.css), [04-chat.css](../src/styles/04-chat.css), [06-overlays.css](../src/styles/06-overlays.css).

## 8. Radius, motion & accessibility

| Token / Rule | Value | Scope |
|---|---|---|
| Row radius | `8px` | Menu items, split rows, tooltips |
| Card radius | `12px` | Workspace canvas, popovers, toasts |
| Dialog radius | `16px` | Modals, composer inner card |
| Pill radius | `9999px` | Standalone buttons, search fields |
| Motion | `120ms ease` | Paint-only (`0ms` in `prefers-reduced-motion`) |
| Forced colors | `CanvasText` / `Highlight` | Borders, active tabs, pressed toggles, switches |

See [Architecture](architecture.md) for the complete 13-module manifest and selector ownership rules.
