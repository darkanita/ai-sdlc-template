---
name: ai-insights
description: Resume el uso de agentes de IA registrado por los hooks en .ai-logs/ (sesiones, herramientas, fallos, acciones bloqueadas) y sugiere mejoras a las instrucciones del repo. Úsala en retrospectivas o cuando el usuario pregunte cómo está usando la IA.
---

# Insights del uso de IA

1. Ejecuta `python3 scripts/ai_insights.py --since 7d` (o el periodo que pida el usuario).
2. Interpreta el resultado sin inventar cifras: cita solo lo que imprime el script.
3. Busca señales accionables, por ejemplo:
   - herramientas con tasa de fallo alta → ¿falta un comando en AGENTS.md o una skill?
   - acciones bloqueadas repetidas → ¿la política es demasiado estricta o falta una instrucción?
   - sesiones muy largas en una rama → ¿la spec era ambigua?
4. Propón como máximo 3 cambios concretos a `AGENTS.md`, skills o `policy.json`, y espera aprobación.

El script no lee contenido de prompts (los hooks no lo guardan por defecto).
