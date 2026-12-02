English | [Português (BR)](pt-BR/components.md)

# Component Anatomy & UX Details

[← README](../README.md)

Each major UI component customized by **Antigravity for T3 Code** is documented below with a mobile-friendly visual reference and links to the CSS module that owns it.

## 1. Unified chrome & workspace

![Unified cross-platform shell — Antigravity Dark](../assets/component-shell.svg)

- Merges the top bar into window chrome above a framed `12px` conversation + right-panel canvas with a single straight `1px` inline divider.
- **Windows Fluent** (`.electron-windows`) and **Electron WCO** (`.electron.wco`) place right-panel tabs cleanly inside the panel card (`40px`) below OS caption controls while preserving the `6px` right resize gutter on Windows.
- **Web & native Linux** (non-`.wco`) align panel tabs directly on the top chrome strip while respecting `--workspace-titlebar-content-left` when the panel is maximized.
- Modules: [02-workspace.css](../src/styles/02-workspace.css), [windows.css](../src/styles/windows.css), [linux.css](../src/styles/linux.css).

## 2. ThreadDetailsCard split rows

![ThreadDetailsCard split rows showcase](../assets/component-split-rows.svg)

- Scoped specifically to `[role="group"][class~="group/details-split"]` so collapsible repository sections (`ThreadRepositorySections`) keep their native layout.
- `8px` outer corners with joined inner edges squared on both segments and their `::before` paint layers; no `overflow: hidden` clipping keyboard focus.
- **Non-stacked hover:** inactive companion segment receives `--agy-tint` (`6%`), active/open segment receives `--agy-tint-strong` (`11%`), separated by a single `--agy-line-strong` divider.
- Branch combobox (`main`) and composer context controls use flat transparent `8px` row geometry instead of standalone pills.
- Module: [05-controls.css](../src/styles/05-controls.css).

## 3. Header splits, segmented toggles, pills & Material Symbols

![Header splits, segmented toggles, pills and Material Symbols showcase](../assets/component-controls-icons.svg)

- **Header split buttons** (`[data-slot="group"]` in `OpenInPicker`, `FilePreviewPanel`, `ProjectScriptsControl`) preserve native joined corners and a single `[data-slot="separator"]`.
- **Segmented toggle groups** (`[data-slot="toggle-group"]`, e.g. Diff `Stacked | Split`) keep segmented geometry, `[data-pressed]` contrast, and `Highlight` outlines in `forced-colors: active`.
- **Standalone pills** (`9999px`) apply only to independent buttons, badges, and triggers outside joined groups.
- **Material Symbols Weight-400 Core Pack:** 54 local `data:image/svg+xml` masks painted via `currentColor` (zero external URLs, Apache-2.0, automatic Lucide stroke fallback in `forced-colors`).
- Modules: [05-controls.css](../src/styles/05-controls.css), [icons.css](../src/styles/icons.css), [08-chrome-details.css](../src/styles/08-chrome-details.css).

## 4. 360° search pills, popovers & menu rows

![360-degree focus search pill and menu showcase](../assets/component-search-menu.svg)

- Search wrappers across popovers, comboboxes, command palette, sidebar, `[data-workspace-area="settings-nav"]`, and `[data-thread-find-bar]` own a single unbroken 360° opaque focus ring (`>= 3.88:1` even on strong-tinted overlays).
- Menu rows (`menu-item`, `menu-sub-trigger`, `select-item`, `combobox-item`, `command-item`, `[data-effort-row]`) use instant keyboard highlighting (`8px` radius, inset focus ring with zero neighbor overlap).
- Overlays use solid flat Onyx surfaces (`#1a1920` Dark / `#ffffff` Light) with zero backdrop blur.
- Modules: [05-controls.css](../src/styles/05-controls.css), [06-overlays.css](../src/styles/06-overlays.css), [07-settings.css](../src/styles/07-settings.css).

## 5. Concentric composer, dynamic scrollbar & Onyx toasts

![Concentric composer bezel and solid Onyx toast showcase](../assets/component-composer-toast.svg)

- **Concentric bezel:** `20px` outer shell with `4px` inset framing the `16px` inner composer card and top context strip (`Checkout local` / `main`).
- **Dynamic scrollbar mask:** `[data-chat-composer-overlay="true"]` masks 100% width right at the composer's live top edge so the `6px` pill scrollbar never extends alongside an expanded composer (attachments or multi-line prompts).
- **Stacked & anchored toasts:** solid Onyx overlay card with a single hairline (`:not(:has(> [data-slot="toast-popup"]))` prevents double framing) and `9999px` pill actions.
- Modules: [03-composer.css](../src/styles/03-composer.css), [04-chat.css](../src/styles/04-chat.css), [06-overlays.css](../src/styles/06-overlays.css).

## 6. Radius, motion & accessibility

| Token / Rule | Value | Scope |
|---|---|---|
| Row radius | `8px` | Menu items, split rows, tooltips |
| Card radius | `12px` | Workspace canvas, popovers, toasts |
| Dialog radius | `16px` | Modals, composer inner card |
| Pill radius | `9999px` | Standalone buttons, search fields |
| Motion | `120ms ease` | Paint-only (`0ms` in `prefers-reduced-motion`) |
| Forced colors | `CanvasText` / `Highlight` | Borders, active tabs, pressed toggles, switches |

See [Architecture](architecture.md) for the complete 13-module manifest and selector ownership rules.
