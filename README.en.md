# ai-sdlc-template (English)

A starter template for using AI agents across the software development lifecycle (AI SDLC) with
**Claude Code**, **GitHub Copilot CLI** and **OpenCode** — with good practices, guardrails and measurement from day one.
This is the **developer** repo; team metrics live in the tech lead repo `ai-sdlc-observability`.

## Design in one paragraph

`AGENTS.md` is the single source of instructions (Claude Code imports it from `CLAUDE.md`; Copilot CLI and
OpenCode read it directly). Skills live in `.claude/skills/`, which all three tools discover. Agents are defined
once in `ai/agents/` and generated per tool by `scripts/sync_agents.py` (CI fails if they drift). A single hook
script (`scripts/ai-hooks/hook.py`) logs a common event schema (`ai-usage-event/v1`) to `.ai-logs/` — no prompt
content — and enforces a deny policy (`policy.json`). Pull requests must declare AI usage; a workflow labels them
`ai-assisted` / `no-ai`, which is what the tech lead uses for attribution.

## Quick start

```bash
make setup && make ai-check && make test
# fill in the [PLACEHOLDERS] in AGENTS.md
./scripts/with-telemetry.sh copilot   # or claude / opencode (telemetry optional)
make ai-insights
```

## Known pitfalls

- Copilot CLI also reads `.claude/settings.json`; Claude hooks therefore use
  `${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel)}` and exit early outside Claude Code. In Copilot, a failing
  `preToolUse` command denies the tool call.
- OpenCode V1 plugins do not run on V2; the V1 variant is in `extras/opencode-v1/`.

See `docs/ai-sdlc/herramientas.md` for sources (Spanish).
