# ADR 0002 — Observabilidad del uso de IA en un repositorio separado

- **Estado**: Propuesto
- **Fecha**: 2026-12-03
- **Decisores**: [TU NOMBRE / EQUIPO]
- **Asistido por IA**: sí

## Contexto

Queremos medir adopción, costo, calidad, tiempo de ciclo y retrabajo asociados al uso de IA. Los devs
necesitan una plantilla liviana; el tech lead necesita un stack de recolección y reportes que agregue
varios repositorios.

## Opciones consideradas

1. **Todo en la plantilla** — pros: un solo clon · contras: cada repo hereda collector y dashboards; riesgo de versionar logs; no agrega entre repos.
2. **Repositorio separado** (`ai-sdlc-observability`) **+ capa delgada de captura en la plantilla** — pros: un stack para N repos, ciclo de vida propio, datos fuera del código · contras: dos repos que mantener.

## Decisión

**Opción 2.** La plantilla (repo del dev) solo contiene: hooks que escriben JSONL local, `ai-telemetry.env.example`,
el wrapper `with-telemetry.sh` y `ai_insights.py --share`. El repo del tech lead contiene el collector OTel,
la ingesta, la recolección desde GitHub/git y el reporte semanal.

## Consecuencias

- La interacción del dev (hooks + telemetría activa + PR con sección "Uso de IA") es condición para que el
  lead tenga métricas. Se documenta en el README.
- `.ai-logs/` está en `.gitignore`: los logs nunca se versionan.
- Las métricas se reportan a nivel de equipo; no se usan para evaluar personas (ver privacidad en el repo de observabilidad).
