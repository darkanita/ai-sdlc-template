# ai-sdlc-template

Plantilla para empezar a usar agentes de IA en el ciclo de vida de desarrollo (AI SDLC) con
**Claude Code**, **GitHub Copilot CLI** y **OpenCode**, con buenas prácticas, controles y medición desde el día uno.

> Es el repo **del dev**. Las métricas de equipo viven en el repo del tech lead:
> [`ai-sdlc-observability`](../ai-sdlc-observability). [English version](README.en.md)

## Qué incluye

| Área | Archivos |
|---|---|
| Instrucciones (una sola fuente) | `AGENTS.md` · `CLAUDE.md` (importa AGENTS.md) · `.github/copilot-instructions.md` |
| Skills compartidas por las 3 herramientas | `.claude/skills/{spec,test-plan,pr-description,adr,ai-insights}` |
| Agentes (definidos una vez, generados por herramienta) | `ai/agents/` → `.claude/agents/` · `.github/agents/` · `.opencode/agents/` |
| Hooks: registro de uso + guardia de seguridad | `scripts/ai-hooks/hook.py` · `policy.json` · `.claude/settings.json` · `.github/hooks/ai-sdlc.json` · `.opencode/plugins/ai-usage.ts` |
| Plantillas | `docs/specs/0000-template.md` · `docs/adr/0000-template.md` · `.github/pull_request_template.md` · issue template |
| CI | `ci.yml` (valida config + pruebas) · `pr-ai-disclosure.yml` (etiqueta `ai-assisted`) · `copilot-pr-summary.yml` (opcional) |
| Trazabilidad | `scripts/check_trace.py` (`make ai-trace ISSUE=N`): issue → spec → sesiones → commits → PR |
| Telemetría (opcional) | `ai-telemetry.env.example` · `scripts/with-telemetry.sh` |
| Guías | `docs/ai-sdlc/guia-copilot-cli.md` (primera prueba paso a paso) · `playbook.md` · `herramientas.md` · `telemetria.md` |

## Inicio rápido (10 minutos)

Requisitos: `git`, `python3` (3.9+), y al menos una de: Claude Code, Copilot CLI (`npm install -g @github/copilot`) u OpenCode.

```bash
# 1. Crea tu repo desde esta plantilla (botón "Use this template" en GitHub) o copia los archivos a tu proyecto
git clone <tu-repo> && cd <tu-repo>

# 2. Completa los marcadores [ENTRE CORCHETES] de AGENTS.md (proyecto, comandos, idioma)

# 3. Prepara el entorno local y verifica
make setup
make ai-check      # valida configuración y sincronía de agentes
make test          # pruebas de los scripts

# 4. Trabaja con tu herramienta favorita (la telemetría es opcional)
./scripts/with-telemetry.sh copilot     # o: claude / opencode
#    > /spec Agregar validación de email en el registro

# 5. Mira tu uso y la trazabilidad
make ai-insights
make ai-trace ISSUE=1
```

### Flujo de trabajo recomendado

```
issue → /spec → spec-planner → implementar (incrementos pequeños) → /test-plan + test-writer
      → reviewer → /pr-description → PR (sección "Uso de IA") → CI + revisión humana → merge
```

## Personalizar

- **Una regla nueva** → `AGENTS.md` (si debe cumplirse siempre, mejor un hook en `policy.json`).
- **Un procedimiento** → nueva carpeta en `.claude/skills/<nombre>/SKILL.md` (`name` = nombre de la carpeta) y `make ai-sync`.
- **Un agente** → `ai/agents/<nombre>.md` con `capabilities: [read, search, edit, execute]` y `make ai-sync`.
  Nunca edites los archivos generados: CI falla si están desactualizados.
- **Política de seguridad** → `scripts/ai-hooks/policy.json` (regex para shell, globs para rutas).

## Lo que el tech lead necesita de ti

Las métricas del equipo dependen de tres hábitos del dev:

1. **Hooks activos** (vienen activos en el repo; no los desactives).
2. **PR con la sección "Uso de IA"** completa (el workflow etiqueta `ai-assisted` / `no-ai`).
3. **Telemetría** con `./scripts/with-telemetry.sh` si el equipo tiene collector, o `make ai-share` semanal si no.

No se captura el contenido de tus prompts ni tu email (ver `docs/ai-sdlc/telemetria.md`).

## Compatibilidad verificada (3 de diciembre de 2026)

Formatos validados contra la documentación oficial de cada herramienta; fuentes en `docs/ai-sdlc/herramientas.md`.
El plugin de OpenCode se verificó con los tipos de `@opencode/plugin` 2.4.4 (V2) y `@opencode-ai/plugin` 1.19.6 (V1).
Lo marcado con ⚠ no pudo verificarse en una fuente oficial.

## Licencia

MIT — ver `LICENSE`.
