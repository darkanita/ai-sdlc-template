# ADR 0001 — Uso de agentes de IA en el SDLC con configuración compartida

- **Estado**: Propuesto
- **Fecha**: 2026-12-03
- **Decisores**: [TU NOMBRE / EQUIPO]
- **Asistido por IA**: sí (investigación de documentación y borrador)

## Contexto

El equipo usa varios agentes de IA (Claude Code, OpenCode y GitHub Copilot). Sin una convención común,
cada persona configura su herramienta por defecto, las instrucciones se duplican y divergen, y no hay
forma de saber si la IA mejora o empeora la entrega.

## Opciones consideradas

1. **Cada herramienta con su propia configuración** — pros: cero coordinación · contras: deriva de reglas, sin métricas comparables.
2. **Una sola herramienta para todo el equipo** — pros: simple · contras: ignora preferencias y costos; dependencia de un proveedor.
3. **Configuración compartida con una fuente única y adaptadores por herramienta** — pros: reglas consistentes, métricas comparables · contras: requiere un script de sincronización.

## Decisión

Elegimos la **opción 3**:

- `AGENTS.md` es la fuente única de instrucciones (Claude Code lo importa desde `CLAUDE.md`; Copilot CLI y OpenCode lo leen directo).
- Las skills viven en `.claude/skills/`, que las tres herramientas descubren.
- Los agentes se definen una vez en `ai/agents/` y se generan por herramienta con `scripts/sync_agents.py`.
- Los hooks registran eventos con un esquema común (`ai-usage-event/v1`) y aplican una política de seguridad.
- Para Copilot, la superficie principal es **Copilot CLI**: soporta todos los eventos de hooks, modo programático para CI
  y exportación OpenTelemetry a archivo. La app de escritorio comparte el mismo almacén de sesiones y es opcional.

## Consecuencias

- Positivas: una regla se cambia en un lugar; las métricas de uso son comparables entre herramientas.
- Negativas: Copilot CLI también lee `.claude/settings.json`, así que los hooks de Claude deben detectar que no corren
  en Claude Code para no duplicar eventos (resuelto en `hook.py`). OpenCode está en transición V1→V2 y su plugin
  depende de la versión.
- Revisar si: alguna herramienta deja de leer `AGENTS.md` o `.claude/skills/`, o cambia el formato de hooks.
