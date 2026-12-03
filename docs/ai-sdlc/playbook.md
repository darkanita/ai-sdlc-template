# Playbook AI SDLC — buenas prácticas por fase

Principio rector: **la IA acelera lo que ya está bien definido y amplifica lo que está mal definido.**
Por eso este repo invierte en contexto (specs, AGENTS.md), en controles deterministas (hooks, CI)
y en medición (logs + telemetría), no solo en prompts.

| Fase | Práctica | Artefacto en este repo | Control |
|---|---|---|---|
| Descubrimiento | Convertir el issue en una spec con criterios verificables y "fuera de alcance" | skill `spec`, `docs/specs/` | Revisión humana de la spec en su propio PR |
| Diseño | Plan antes de código; decisiones con opciones y consecuencias | agente `spec-planner`, skill `adr` | ADR en estado *Propuesto* hasta que un humano lo acepta |
| Implementación | Incrementos < 300 líneas, una intención por commit, trailer `AI-Assisted` | `AGENTS.md` | Hooks de guardia (`policy.json`), permisos por herramienta |
| Pruebas | Una prueba por criterio de aceptación; ejecutar, no suponer | skill `test-plan`, agente `test-writer` | Job `ai-config` + tus pruebas en CI |
| Revisión | Revisor de IA de solo lectura + revisión humana obligatoria | agente `reviewer` | PR template con verificación humana |
| Entrega | Declarar el uso de IA en el PR | `pull_request_template.md` | Workflow `pr-ai-disclosure` (etiquetas) |
| Operación y mejora | Revisar insights y ajustar instrucciones | skill `ai-insights`, `scripts/ai_insights.py` | Retro mensual con datos |

## Reglas de oro

1. **No uses las herramientas "de fábrica".** Sin `AGENTS.md`, skills y hooks, cada sesión empieza de cero
   y cada dev obtiene resultados distintos. Personalizar es la diferencia entre un autocompletado caro y un
   proceso repetible.
2. **Instrucciones cortas, procedimientos en skills.** `AGENTS.md` < 150 líneas con hechos estables
   (comandos, convenciones, reglas). Los pasos largos van en skills que se cargan solo cuando se necesitan.
3. **Lo que debe pasar siempre, va en un hook, no en una instrucción.** Las instrucciones son contexto; los
   hooks son deterministas. Bloquear `.env` o un `push --force` no se le pide al modelo: se impone.
4. **Una fuente de verdad.** Si una regla está en dos archivos, tarde o temprano se contradicen.
   Aquí: `AGENTS.md` (reglas), `.claude/skills/` (procedimientos), `ai/agents/` (agentes).
5. **Mide antes de opinar.** Sin línea base no hay impacto que mostrar. Activa los hooks y la telemetría
   desde el primer día, aunque todavía no mires los datos.
6. **El humano firma.** La IA propone; una persona entiende, prueba y aprueba cada PR.

## Antipatrones

- Pegar el mismo contexto en el chat cada sesión → muévelo a `AGENTS.md` o a una skill.
- Pedir "arregla los tests" sin spec ni criterio → el agente "arregla" el test, no el código.
- PRs gigantes generados de una sola vez → imposible revisar; divide con `spec-planner`.
- Medir líneas de código generadas como productividad → mide tiempo de ciclo, CI verde y retrabajo.
- Activar captura de contenido de prompts "por si acaso" → riesgo de privacidad sin acuerdo del equipo.
