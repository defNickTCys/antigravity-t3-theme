# Claude Code Project Guide

Read and follow [AGENTS.md](AGENTS.md), [docs/architecture.md](docs/architecture.md), and [.specify/memory/constitution.md](.specify/memory/constitution.md) before making changes.

## Quick reminders
- Follow `Judgment Boundaries` (`NEVER` / `ASK` / `ALWAYS`) in [AGENTS.md](AGENTS.md): workers never commit/push/merge, `AV`/`AT` accounts are strictly sequential (`ADR-031`), no global `hooks.json` (`ADR-030`), PR descriptions in PT-BR (`## Resumo`, `## O que mudou`, `## Verificação`), and silent execution between human gates.
- Inspect live UI changes via the `chrome-devtools` MCP server (`http://127.0.0.1:9222`), checking console logs, network requests, and computed DOM styles side by side against live Antigravity and T3 Code.
- Never hardcode hex colors inside `src/styles/*.css`; derive all paint from `00-tokens.css` tokens.
- Run `python -I -X utf8 scripts/build.py --strict`, `scripts/build.py --check --strict`, `python -I -X utf8 -m unittest discover -s tests -v`, and `gitleaks dir --redact -v` before opening or updating any PR.
- Never push directly to `main` or merge PRs autonomously; always use a feature branch and PR with green CI for human approval/merge.
