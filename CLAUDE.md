# Claude Code Project Guide

@AGENTS.md

## Claude Code notes
- Also read [docs/architecture.md](docs/architecture.md) and [.specify/memory/constitution.md](.specify/memory/constitution.md) before making changes.
- The project ships a single theme, `antigravity`, with Dark and Light appearances.
- `AGENTS.md` (imported above) is the single source for judgment boundaries, live UI verification and the required gates before any PR; keep new rules there.
- Derive all paint in `src/styles/*.css` from `00-tokens.css` tokens.
