# Instrucciones para GitHub Copilot

Las reglas del proyecto están en `AGENTS.md` (Copilot CLI lo carga automáticamente). Este archivo
solo agrega lo específico de Copilot; no dupliques aquí lo que ya dice `AGENTS.md`.

- Para tareas de más de un archivo, empieza en modo plan (Shift+Tab en Copilot CLI) y espera aprobación.
- Agentes personalizados en `.github/agents/` (se generan desde `ai/agents/`; no los edites a mano).
- Skills compartidas con Claude Code y OpenCode en `.claude/skills/`; invócalas con `/nombre-de-la-skill`.
- Los hooks de `.github/hooks/ai-sdlc.json` registran el uso y pueden denegar acciones peligrosas;
  si una acción es denegada, explica el motivo y propone una alternativa.
- En los commits usa el trailer `AI-Assisted: copilot-cli`.
