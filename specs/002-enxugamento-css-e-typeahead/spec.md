# Feature Specification: Tema Único Onyx, Enxugamento UTF-16 e Paridade Typeahead/Compositor

**Feature Branch**: `refactor/theme-single-onyx-utf16` (Issue `#20`) e `feat/composer-typeahead-inline-pills` (Issue `#16`)

**Created**: 2026-12-03

**Status**: Draft (pronto para execução sequencial `#20` → `#16`)

**Escopo**: Issues [#20](https://github.com/defNickTCys/antigravity-t3-theme/issues/20) e [#16](https://github.com/defNickTCys/antigravity-t3-theme/issues/16) · Alinhamento pós-PR `#19` e PR `#21`.

**Referências**: [Constitution v1.0.1](../../.specify/memory/constitution.md) · [AGENTS.md](../../AGENTS.md) · [docs/architecture.md](../../docs/architecture.md) · Contrato oficial `pingdotgg/t3code` (`packages/shared/src/themePalettes.ts` e `packages/shared/src/themeCss.ts`).

---

## 1. Diagnóstico Factual do Orçamento UTF-16 (`main` @ `77d473e`)

O arquivo compilado `dist/antigravity.t3-theme.json` opera hoje em **`99.987 / 100.000` UTF-16** (`13` unidades de folga), bloqueando adições da Issue `#16`:

| Camada / Origem | Peso bruto (UTF-16) | Diagnóstico |
| :--- | :--- | :--- |
| Blocos `antigravity-high-contrast` | `~489` (0,5%) | Remoção simplifica manutenção e testes, mas **não** resolve o teto de 100k sozinha. |
| `src/styles/icons.css` (69 SVGs inline) | `38.866` (`33.221` nos data-URIs) | Maior consumo isolado (~39% do orçamento). Contém 2 URIs duplicadas (`69` usos / `67` únicas) e boilerplate SVG repetido em ícones já equivalentes ao Lucide nativo. |
| `src/styles/02-workspace.css`..`06-overlays.css` | `68.975` | Inclui sobrescritas de cor/borda já cobertas pelos **61 `THEME_COLOR_ROLES` nativos** (`themePalettes.ts`, fora do limite de 100k) e seletores acoplados a classes utilitárias Tailwind fora de `THEME_CSS_HOOKS`. |

---

## 2. Requisitos Funcionais — Frente 1 (Issue `#20`)

1. **FR-201 — Tema Único (`antigravity` Dark e Light):**
   - Remover `src/palettes/antigravity-high-contrast.json`, `dist/antigravity-high-contrast.t3-theme.json`, `dist/env/antigravity-high-contrast.json` e todas as regras/exclusões `antigravity-high-contrast` em `src/styles/`, scripts (`build.py`, `publish_local.py`, `sync_web_theme.py`), testes e documentação.
2. **FR-202 — Recuperação Estrutural de Folga UTF-16 (`<= 75.000`, alvo ideal `<= 65.000`):**
   - Respeitar integralmente o **Princípio III** da Constituição (zero ofuscação de `--agy-*`, preservar `%3C`/`%3E` em data-URIs SVG e preservar `-webkit-mask-*` na regra base).
   - Em `scripts/generate_icons.py` / `src/styles/icons.css`: eliminar duplicatas, simplificar precisão decimal dos paths SVG e manter Material Symbols nos ícones de assinatura visual do Antigravity (deixando Lucide nativo apenas onde já for visualmente equivalente).
   - Em `src/styles/02`..`07`: eliminar sobrescritas de cor/borda já satisfeitas pelos 61 `THEME_COLOR_ROLES` + `variants.light` + `syntax`, consolidar padrões repetidos por categoria funcional e reduzir acoplamento a classes Tailwind fora de `THEME_CSS_HOOKS`.
3. **FR-203 — Consolidação Visual Sistêmica (por categoria funcional):**
   - **Banners empilhados acima do compositor:** eliminar sobreposição visual quando duas faixas aparecem juntas, alinhando ações inline à borda direita no mesmo estilo de botão do restante da interface.
   - **Model Picker:** aplicar a mesma composição de cores do painel de Configurações (barra lateral esquerda de provedores em `--agy-inner` + área de busca/lista/Thinking Level no fundo de conteúdo) com divisor horizontal único de `1px` abaixo da busca.
   - **`ThreadDetailsCard`:** ajustar largura do card para reduzir truncamento de rótulos de scripts/ações.
   - **Popup de citação (`assistant-quote`):** harmonizar acabamento Onyx ao padrão dos demais overlays interativos.

---

## 3. Requisitos Funcionais — Frente 2 (Issue `#16`, pós-`#20`)

1. **FR-161 — Menus *Typeahead* (`/`, `$`, `@`, `#`):**
   - Estilizar por **tipo/categoria semântica do DOM** (nunca nomes hardcoded de comandos, skills ou arquivos): container Onyx (`1px` hairline, raio, elevação, cabeçalhos de seção), destaque de busca (`--agy-accent`) e estado ativo suave.
2. **FR-162 — Tokens e Pílulas Inline no Editor (TipTap):**
   - Diferenciar visualmente por categoria/tipo (comandos, skills, menções, anexos inline) com herança compartilhada entre Chat principal e Side Chat.
3. **FR-163 — Matriz de Paridade:**
   - Validar em **Dark e Light** (sem High Contrast), Web (`app.t3.codes`) e Electron Desktop Windows (`t3code://`), mantendo orçamento `<= 85.000` UTF-16 e `0` avisos de contraste.

---

## 4. Critérios de Aceite (Ambas as Frentes)

- `python -I -X utf8 scripts/build.py --check --strict` com `0` avisos de contraste e UTF-16 dentro das metas (`<= 75.000` na `#20`; `<= 85.000` na `#16`).
- `python -I -X utf8 -m unittest discover -s tests -v` 100% verde.
- Validação de XML em `assets/*.svg`, `0` links Markdown relativos quebrados, `gitleaks` limpo e `0` dados pessoais.
- QA visual ao vivo no Chrome `9222` (Dark e Light, Web + Desktop Windows) com `0` erros de console/rede induzidos pelo tema.
