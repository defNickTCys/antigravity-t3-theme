[English](../components.md) | Português (BR)

# Anatomia dos componentes e detalhes de UX

[← README](../../README.pt-BR.md)

Cada componente principal customizado pelo **Antigravity for T3 Code** é apresentado abaixo com sua referência visual otimizada para leitura em mobile e link direto para o módulo CSS responsável.

## 1. Interface e área de trabalho unificadas

![Shell multiplataforma unificado — Antigravity Dark](../../assets/component-shell.svg)

- Funde a barra superior ao chrome da janela acima do canvas emoldurado (`12px`) da conversa + painel direito, separados por uma única divisória reta de `1px`.
- **Windows Fluent** (`.electron-windows`) e **Electron WCO** (`.electron.wco`) posicionam as abas do painel dentro do card (`40px`), abaixo dos botões da janela, preservando a margem de redimensionamento de `6px` no Windows.
- **Web e Linux nativo** (sem `.wco`) alinham as abas diretamente na faixa superior respeitando `--workspace-titlebar-content-left` quando o painel está maximizado.
![Comparação entre o aplicativo desktop e o shell web](../../assets/component-shells-compare.svg)

- As abas do cabeçalho do painel direito usam pílulas Onyx elevadas de `9999px` (`--agy-key` / `--agy-key-shadow`), botões de ação circulares de `28px` e subcabeçalhos equilibrados no Side Chat.
- Módulos: [02-workspace.css](../../src/styles/02-workspace.css), [windows.css](../../src/styles/windows.css), [linux.css](../../src/styles/linux.css).

## 2. Compositor de prompts e scrollbar dinâmica

![Compositor de prompts, aviso e scrollbar](../../assets/component-composer.svg)

- Uma moldura externa concêntrica de `20px` com recuo de `4px` envolve o cartão interno de `16px`; o aviso fica anexado ao compositor.
- A faixa superior de anexos usa cartões compactos com borda de `34px` e botão de remover de `16px` sempre visível (replicando o Antigravity), enquanto arquivos referenciados inline no fluxo textual do prompt usam chips Onyx compactos de `22px` com ícone de tipo suavemente destacado; o editor repousa em uma linha, com controles de contexto e rodapé de `28px`.
- `[data-chat-composer-overlay="true"]` mascara a scrollbar em 100% da largura na borda superior atual do compositor, inclusive quando anexos ou prompts de várias linhas o expandem. O botão circular Scroll to end continua disponível.
- Módulos: [03-composer.css](../../src/styles/03-composer.css), [04-chat.css](../../src/styles/04-chat.css).

## 3. Linha do tempo, Markdown e cartões nativos de agentes

![Linha do tempo e cartões nativos de agentes](../../assets/component-chat-agents.svg)

- Mensagens do usuário usam balões de `18px`; blocos de código e tabelas Markdown usam superfícies Onyx. Reasoning e Work usam acordeões.
- Elementos nativos do T3 Code sem equivalente no Antigravity, incluindo grupos de subagentes, cartões de solicitação de aprovação e ações do Side Chat, são harmonizados ao Onyx sem ocultar ou remover controles nativos.
- Módulo: [04-chat.css](../../src/styles/04-chat.css).

## 4. Linhas divididas do ThreadDetailsCard

![Linhas divididas do ThreadDetailsCard](../../assets/component-split-rows.svg)

- Escopo cirúrgico em `[role="group"][class~="group/details-split"]`, preservando intactas as seções recolhíveis de repositório (`ThreadRepositorySections`).
- Cantos externos de `8px` com junções internas retas tanto nos segmentos quanto nos pseudo-elementos `::before`, sem `overflow: hidden` cortando o foco de teclado.
- **Hover sem empilhamento:** o segmento irmão recebe `--agy-tint` (`6%`) e apenas o segmento ativo/aberto recebe `--agy-tint-strong` (`11%`), divididos por uma única linha `--agy-line-strong`.
- O seletor de branch (`main`) e os controles de contexto do compositor usam linhas planas de `8px` transparentes em repouso.
- Módulo: [05-controls.css](../../src/styles/05-controls.css).

## 5. Splits do cabeçalho, toggles segmentados, pílulas e Material Symbols

![Splits do cabeçalho, toggles segmentados, pílulas e Material Symbols](../../assets/component-controls-icons.svg)

- **Botões divididos do cabeçalho** (`[data-slot="group"]` em `OpenInPicker`, `FilePreviewPanel`, `ProjectScriptsControl`) mantêm os cantos unidos e o separador único `[data-slot="separator"]`.
- **Grupos de alternância segmentados** (`[data-slot="toggle-group"]`, ex.: Diff `Stacked | Split`) e permissões do compositor (`[data-composer-permissions]`) usam um fundo em pílula de `9999px` (`--agy-well`) e uma pílula ativa elevada (`--agy-key`), com contorno `Highlight` em `forced-colors: active`.
- **Pacote Material Symbols peso 400:** 64 máscaras locais `data:image/svg+xml` (mais 2 substituições de contexto) pintadas via `currentColor` (zero URLs externas, Apache-2.0, retorno automático aos traços Lucide em `forced-colors`).
- Módulos: [05-controls.css](../../src/styles/05-controls.css), [icons.css](../../src/styles/icons.css), [08-chrome-details.css](../../src/styles/08-chrome-details.css).

## 6. Pílulas de busca 360°, seletor de modelos, configurações e terminal

![Pílula de busca com foco 360 graus e linhas de menu](../../assets/component-search-menu.svg)

![Seletor de modelos, configurações e gaveta do terminal](../../assets/component-picker-settings.svg)

- O seletor de modelos de três colunas usa superfície sólida `#1a1920` e pílula de busca 360°. As configurações em dois tons incluem avatar circular do Clerk e teclas; o terminal abre em uma gaveta.

- Contêineres de busca em popovers, comboboxes, paleta de comandos, sidebar, `[data-workspace-area="settings-nav"]` e `[data-thread-find-bar]` exibem um único anel de foco 360° opaco (`>= 3.88:1` mesmo sobre overlays tingidos).
- Os contornos de foco pertencem estritamente ao contêiner externo ativo: inputs internos nunca recebem um segundo anel, e controles em repouso ou inativos não recebem contorno.
- Itens de menu (`menu-item`, `menu-sub-trigger`, `select-item`, `combobox-item`, `command-item`, `[data-effort-row]`) têm resposta instantânea no teclado (`8px` de raio, foco interno sem sobrepor vizinhos).
- Sobreposições usam superfícies Onyx sólidas (`#1a1920` Dark / `#ffffff` Light) sem desfoque de fundo.
- Módulos: [05-controls.css](../../src/styles/05-controls.css), [06-overlays.css](../../src/styles/06-overlays.css), [07-settings.css](../../src/styles/07-settings.css).

## 7. Detalhes do compositor e toasts Onyx

![Compositor concêntrico e toast Onyx empilhado](../../assets/component-composer-toast.svg)

- **Moldura concêntrica:** casca externa de `20px` com recuo de `4px` envolvendo o cartão interno de `16px` e a faixa de contexto (`Checkout local` / `main`).
- **Máscara dinâmica da scrollbar:** `[data-chat-composer-overlay="true"]` mascara 100% da largura exatamente no topo vivo do compositor, impedindo a barra de rolagem pílula de `6px` de ultrapassar um compositor expandido (anexos ou várias linhas).
- **Toasts empilhados e ancorados:** cartão Onyx sólido com borda única (`:not(:has(> [data-slot="toast-popup"]))` evita borda dupla) e ações em pílula `9999px`.
- Módulos: [03-composer.css](../../src/styles/03-composer.css), [04-chat.css](../../src/styles/04-chat.css), [06-overlays.css](../../src/styles/06-overlays.css).

## 8. Raios, movimento e acessibilidade

| Token / Regra | Valor | Escopo |
|---|---|---|
| Raio de linha | `8px` | Itens de menu, linhas divididas, tooltips |
| Raio de cartão | `12px` | Canvas da área de trabalho, popovers, toasts |
| Raio de diálogo | `16px` | Modais, cartão interno do compositor |
| Raio de pílula | `9999px` | Botões avulsos, campos de busca |
| Movimento | `120ms ease` | Apenas pintura (`0ms` em `prefers-reduced-motion`) |
| Cores forçadas | `CanvasText` / `Highlight` | Bordas, abas ativas, toggles e switches |

Consulte a [Arquitetura](../architecture.md) para o manifesto completo dos 13 módulos e regras de propriedade de seletores.
