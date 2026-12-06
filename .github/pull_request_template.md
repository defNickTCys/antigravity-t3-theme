## Resumo

<!-- Descreva o objetivo do PR em 1–3 frases, em pt-BR. -->

Closes #N <!-- substitua N pelo número da issue; remova a linha se não houver -->

## O que mudou

<!-- Liste as mudanças por área (`src/`, `scripts/`, `tests/`, `dist/`, `assets/`, `docs/`, CI) e destaque breaking changes ou migrações. -->

-

## Verificação

- [ ] `python -I -X utf8 scripts/build.py --check --strict` — 0 avisos de contraste, limite de 100.000 unidades UTF-16 respeitado e artefatos `dist/` sincronizados
- [ ] `python -I -X utf8 -m unittest discover -s tests -v` — suite completa verde
- [ ] `gitleaks dir --redact -v .` — 0 findings (sem segredos, caminhos pessoais, usernames, hosts ou e-mails no diff)
- [ ] CSS conforme o contrato do tema: zero hex hardcoded em `src/styles/*.css`, tokens `--agy-*` preservados e ícones nativos do T3 Code mantidos
- [ ] CI verde no job agregador `Verify theme build, tests & docs` (fail-closed; build dispensado apenas por decisão válida docs-only)

<!-- Anexe evidências quando aplicável: prints pós-sync no T3 Code real, `dist/contrast-report.md`, medições de DOM. -->

<!-- Trailers de governança (ADR-033): preencha os quatro campos e mantenha este bloco por último. -->

Actor: <!-- @usuário-GitHub do operador humano que solicitou o trabalho -->
Agent-Role: <!-- papel do agente executor, ex.: implementer, reviewer -->
Agent-Model: <!-- provider/modelo do agente executor -->
Reviewed-By-Model: <!-- provider/modelo do revisor independente -->
