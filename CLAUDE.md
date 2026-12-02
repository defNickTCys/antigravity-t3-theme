# Claude Code Project Guide

Read and follow [AGENTS.md](AGENTS.md), [docs/architecture.md](docs/architecture.md), and [.specify/memory/constitution.md](.specify/memory/constitution.md) before making changes.

## Quick reminders
- Inspect live UI changes via the `chrome-devtools` MCP server (`http://127.0.0.1:9222`), checking console logs, network requests, and computed DOM styles side by side against live Antigravity and T3 Code.
- Never hardcode hex colors inside `src/styles/*.css`; derive all paint from `00-tokens.css` tokens.
- Run `python -I -X utf8 scripts/build.py --strict`, `scripts/build.py --check --strict`, `python -I -X utf8 -m unittest discover -s tests -v`, and `gitleaks dir --redact -v` before opening or updating any PR.
- Never push directly to `main`; always use a feature branch and PR.
