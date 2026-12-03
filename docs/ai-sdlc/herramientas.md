# Qué lee cada herramienta en este repo

| Archivo / carpeta | Claude Code | Copilot CLI | OpenCode | Notas |
|---|---|---|---|---|
| `AGENTS.md` | vía `@AGENTS.md` en `CLAUDE.md` | ✓ | ✓ (prioridad sobre `CLAUDE.md`) | Fuente única de reglas |
| `CLAUDE.md` | ✓ | ✓ (también lo carga) | solo si no hay `AGENTS.md` | Solo agrega lo específico de Claude |
| `.github/copilot-instructions.md` | — | ✓ | — | Solo lo específico de Copilot |
| `.github/instructions/*.instructions.md` | — | ✓ (`applyTo`) | — | Reglas por ruta |
| `.claude/skills/*/SKILL.md` | ✓ | ✓ | ✓ | Skills compartidas; `name` = nombre del directorio |
| `.claude/agents/` | ✓ | — | — | Generado desde `ai/agents/` |
| `.github/agents/*.agent.md` | — | ✓ | — | Generado desde `ai/agents/` |
| `.opencode/agents/`, `.opencode/commands/` | — | — | ✓ | Generado desde `ai/agents/` y skills |
| `.claude/settings.json` (hooks, permisos) | ✓ | ✓ hooks (⚠ ver abajo) | — | Hooks detectan si no corren en Claude |
| `.github/hooks/ai-sdlc.json` | — | ✓ | — | Hooks de Copilot (formato `version: 1`) |
| `opencode.json` (`permissions`) | — | — | ✓ (V2) | Guardia nativa de OpenCode |
| `.opencode/plugins/ai-usage.ts` | — | — | ✓ (V2) | Registro de uso; V1 en `extras/` |

## Fuentes

- Claude Code — instrucciones e importación de `AGENTS.md`: https://code.claude.com/docs/en/memory
- Claude Code — hooks: https://code.claude.com/docs/en/hooks · subagentes: https://code.claude.com/docs/en/sub-agents
- Copilot CLI — instrucciones (AGENTS.md, CLAUDE.md, copilot-instructions.md): https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli
- Copilot CLI — skills (`.github/skills`, `.claude/skills`, `.agents/skills`): https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills
- Copilot — agentes (`tools`, alias): https://docs.github.com/en/copilot/reference/custom-agents-configuration
- Copilot — hooks (eventos, payloads, `permissionDecision`): https://docs.github.com/en/copilot/reference/hooks-reference
- OpenCode — reglas (AGENTS.md/CLAUDE.md): https://opencode.ai/docs/rules/ · skills: https://opencode.ai/docs/skills/
- OpenCode — agentes: https://opencode.ai/docs/agents/ · comandos: https://opencode.ai/docs/commands/ · permisos: https://opencode.ai/docs/permissions/
- OpenCode — plugins V2: https://opencode.ai/docs/build/plugins/server/ · migración V1→V2: https://opencode.ai/docs/migrate-v1/

## Trampas conocidas (lecciones aprendidas)

- **Copilot CLI lee `.claude/settings.json`.** Un hook escrito para Claude se ejecuta también en Copilot.
  Si la ruta del script depende de `$CLAUDE_PROJECT_DIR` y esa variable no existe, el comando falla; en Copilot
  un `preToolUse` que termina con error **deniega** la herramienta. Por eso los comandos usan
  `${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel)}` y `hook.py` sale sin hacer nada fuera de Claude.
  ⚠ El formato exacto del payload que Copilot envía a hooks leídos desde `.claude/` no está documentado.
- **Copilot carga varias fuentes de instrucciones a la vez** (`AGENTS.md`, `CLAUDE.md`, `copilot-instructions.md`):
  no repitas reglas entre ellas o se duplican en el contexto.
- **OpenCode V1 vs V2.** Los plugins V1 no corren en V2. El formato `permissions` de `opencode.json` es V2.
  ⚠ Verifica tu versión con `opencode --version`.
- **Variables de entorno sin definir en hooks de Copilot**: `|| true` en los comandos `bash` hace que un error
  del script no bloquee la sesión (la denegación se comunica por JSON, no por código de salida).
