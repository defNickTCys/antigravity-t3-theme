English | [Português (BR)](pt-BR/palette.md)

# Color Palette & Contrast

[← README](../README.md)

![Antigravity Dark and Light theme preview](../assets/preview-antigravity.svg)

## Core palette — Antigravity

| Role | Dark | Light |
|---|---|---|
| `canvas` | `#050507` | `#ffffff` |
| `chrome` | `#121116` | `#f3f3f3` |
| `surface` | `#0b0b0e` | `#f8f8f9` |
| `surfaceRaised` | `#16151b` | `#ffffff` |
| `surfaceOverlay` | `#1a1920` | `#ffffff` |
| `border` | `#1b1b22` | `#e4e4e8` |
| `input` | `#25242d` | `#d4d4da` |
| `accent` | `#2f71e3` | `#2f75c3` |
| `focus` | `#2f71e3` | `#2f75c3` |
| `text` | `#ffffff` | `#0a0a0c` |
| `textMuted` | `#87888f` | `#6e6e77` |
| `codeBackground` | `#0d0d11` | `#f6f6f7` |

<details>
<summary>All 61 color roles — Antigravity (Dark &amp; Light)</summary>

| Role | Dark | Light |
|---|---|---|
| `canvas` | `#050507` | `#ffffff` |
| `chrome` | `#121116` | `#f3f3f3` |
| `toolbar` | `#121116` | `#f3f3f3` |
| `toolbarForeground` | `#bcbdc6` | `#3f3f46` |
| `toolbarBorder` | `#1b1b22` | `#e4e4e8` |
| `toolbarControl` | `#1c1b22` | `#e8e8ec` |
| `toolbarControlForeground` | `#e4e4e8` | `#18181b` |
| `toolbarControlHover` | `#26252d` | `#dfdfe4` |
| `surface` | `#0b0b0e` | `#f8f8f9` |
| `surfaceRaised` | `#16151b` | `#ffffff` |
| `surfaceOverlay` | `#1a1920` | `#ffffff` |
| `text` | `#ffffff` | `#0a0a0c` |
| `textMuted` | `#87888f` | `#6e6e77` |
| `border` | `#1b1b22` | `#e4e4e8` |
| `input` | `#25242d` | `#d4d4da` |
| `focus` | `#2f71e3` | `#2f75c3` |
| `accent` | `#2f71e3` | `#2f75c3` |
| `accentForeground` | `#ffffff` | `#ffffff` |
| `accentSurface` | `#201f24` | `#e8e8ec` |
| `accentSurfaceForeground` | `#f4f4f6` | `#18181b` |
| `secondary` | `#1a1920` | `#ececf0` |
| `secondaryForeground` | `#bcbdc6` | `#27272a` |
| `muted` | `#141319` | `#f2f2f5` |
| `mutedForeground` | `#87888f` | `#62626a` |
| `placeholder` | `#797a82` | `#76767f` |
| `secondaryLabel` | `#bcbdc6` | `#3f3f46` |
| `iconMuted` | `#87888f` | `#6e6e77` |
| `error` | `#de5555` | `#cb3d3d` |
| `errorForeground` | `#ff9b94` | `#a3262a` |
| `errorSurface` | `#2a1315` | `#fbeaea` |
| `warning` | `#cab43e` | `#c29b27` |
| `warningForeground` | `#e9d77a` | `#6e5209` |
| `warningSurface` | `#272412` | `#fdf6e3` |
| `update` | `#4a8af4` | `#2f75c3` |
| `updateForeground` | `#a9c7ff` | `#1f5a9e` |
| `updateSurface` | `#0e1a30` | `#e8f0fb` |
| `messageSurface` | `#16151b` | `#f0f0f2` |
| `messageForeground` | `#ffffff` | `#0a0a0c` |
| `messageAction` | `#2f71e3` | `#2f75c3` |
| `messageActionForeground` | `#ffffff` | `#ffffff` |
| `messageActionHover` | `#2a66cf` | `#2766ad` |
| `codeBackground` | `#0d0d11` | `#f6f6f7` |
| `codeForeground` | `#e4e4e8` | `#1f1f23` |
| `searchMatchBackground` | `#623f00` | `#ffe7a3` |
| `searchMatchForeground` | `#ffe2a8` | `#3d2e00` |
| `searchMatchActiveBackground` | `#9e6a03` | `#f2b600` |
| `searchMatchActiveForeground` | `#ffffff` | `#1a1200` |
| `sidebar` | `#121116` | `#f3f3f3` |
| `sidebarForeground` | `#e4e4e8` | `#18181b` |
| `sidebarMutedForeground` | `#9a9ba3` | `#62626a` |
| `sidebarControlSurface` | `#201f24` | `#e8e8ec` |
| `sidebarRowHover` | `#201f24` | `#e8e8ec` |
| `sidebarRowActive` | `#26252c` | `#e2e2e7` |
| `sidebarRowSelected` | `#2e2d36` | `#dadae0` |
| `sidebarBorder` | `#1a1920` | `#e4e4e8` |
| `terminalBackground` | `#050507` | `#ffffff` |
| `terminalForeground` | `#d4d5db` | `#27272a` |
| `terminalCursor` | `#a9c7ff` | `#2f75c3` |
| `terminalSelection` | `#264f78` | `#b6d3f5` |
| `terminalScrollbar` | `#2a2a2f` | `#d4d4d8` |
| `terminalScrollbarHover` | `#3a3a41` | `#b4b4bb` |

</details>

## Focus-ring contrast (WCAG >= 3.0:1)

Dark uses an opaque mix of `72%` focus + `28%` text; Light uses `focus` directly. Tinted overlays mix foreground into the overlay (`6%` / `11%` Dark, `5%` / `9%` Light).

| Surface | Dark | Light |
|---|---:|---:|
| Canvas | 7.12:1 | 4.72:1 |
| Surface | 6.87:1 | 4.44:1 |
| Overlay | 6.10:1 | 4.72:1 |
| Tinted overlay | 5.19:1 | 4.24:1 |
| Strong tint | 4.42:1 | 3.88:1 |

All 10 focus measurements pass (`0 contrast warnings`). See the [full contrast report](../dist/contrast-report.md) for every UI pair and syntax token.
