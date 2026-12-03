@AGENTS.md

## Claude Code

- Usa plan mode para cambios que toquen más de un archivo.
- Los hooks de `.claude/settings.json` registran el uso en `.ai-logs/` y bloquean acciones peligrosas;
  si un hook bloquea una acción, explica por qué y propone una alternativa segura.
- Los subagentes viven en `.claude/agents/` y se GENERAN desde `ai/agents/` (`make ai-sync`). No los edites a mano.
