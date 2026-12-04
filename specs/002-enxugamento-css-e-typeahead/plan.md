# Implementation Plan: Frente `#20` (Tema Único & Folga UTF-16) → Frente `#16` (Typeahead & Pílulas Inline)

**Spec**: [spec.md](spec.md) · **Issues**: [#20](https://github.com/defNickTCys/antigravity-t3-theme/issues/20) → [#16](https://github.com/defNickTCys/antigravity-t3-theme/issues/16)

---

## 1. Estratégia de Execução e Preservação de Cota

- **Execução na thread principal (T3 Code):** usar **Claude Sonnet 5.5** (ou `Codex gpt-6.1-terra` para scripts/testes), preservando a cota semanal Gemini (`AV`/`AT`).
- **Verificação adversarial Stage 2 pré-PR:** família distinta do implementador (**Codex `gpt-6.1-sol medium`** ou **`gpt-6.1-terra`**), máximo de **2 rodadas** de revisão.
- **Cockpit / Revisão de PR:** combinar `read_pull_request_guide` (no T3 Code) + revisão de diff/comentários por categoria funcional na Sala externa.
- **Ordem obrigatória:** concluir e mesclar **`#20`** (recuperando folga UTF-16) antes de iniciar **`#16`**.

---

## 2. Roteiro da Issue `#20` (`refactor/theme-single-onyx-utf16`)

1. **Remoção limpa de `antigravity-high-contrast`:**
   - Remover `src/palettes/antigravity-high-contrast.json`, `dist/antigravity-high-contrast.t3-theme.json`, `dist/env/antigravity-high-contrast.json` e blocos/exclusões `antigravity-high-contrast` em `src/styles/*.css`.
   - Atualizar `scripts/build.py`, `scripts/publish_local.py`, `scripts/sync_web_theme.py`, `tests/*`, `.github/workflows/ci.yml` (verificação de dist único), `README*.md`, `docs/**` e `AGENTS.md`.
2. **Enxugamento UTF-16 (`99.987` → `<= 65.000–75.000`):**
   - Auditar `scripts/generate_icons.py` / `src/styles/icons.css`: deduplicar URIs, simplificar precisão de paths SVG e manter Material Symbols nos ícones de assinatura visual (preservando `--agy-*`, `%3C`/`%3E` e `-webkit-mask-*`).
   - Auditar `src/styles/02-workspace.css`..`07-settings.css`: remover sobrescritas de cor/borda já atendidas pelos 61 `THEME_COLOR_ROLES` nativos (`src/palettes/antigravity.json`), agrupar seletores repetidos por categoria funcional e minimizar seletores fora de `THEME_CSS_HOOKS`.
3. **Polimentos visuais sistêmicos (com extração DOM ao vivo via Chrome `9222`):**
   - Banners empilhados acima do compositor, Model Picker (composição sidebar `--agy-inner` + conteúdo + divisor `1px`), largura do `ThreadDetailsCard` e popup `assistant-quote`.
4. **Validação e PR:**
   - `python -I -X utf8 scripts/build.py --strict` e `--check --strict`, `unittest`, `publish_local.py` + `sync_web_theme.py --if-open`, QA visual Dark/Light (Web + Desktop Windows), `gitleaks`, revisão cross-family e PR em pt-BR com `Closes #20`.

---

## 3. Roteiro da Issue `#16` (`feat/composer-typeahead-inline-pills`, pós-`#20`)

1. Extrair via Chrome `9222` os seletores semânticos genéricos dos menus `/`, `$`, `@`, `#` e dos tokens/pílulas inline no editor TipTap (Chat principal + Side Chat).
2. Implementar estilização estritamente por tipo/categoria em `src/styles/03-composer.css` e `06-overlays.css` (zero nomes hardcoded).
3. Validar em Dark e Light (Web + Desktop Windows `t3code://`), manter orçamento `<= 85.000` UTF-16, rodar gates completos + Stage 2 cross-family e abrir PR em pt-BR com `Closes #16`.
