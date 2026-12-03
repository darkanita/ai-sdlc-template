---
name: spec
description: Redacta o completa una especificación (spec) en docs/specs/ a partir de un issue o una idea, usando la plantilla del repo. Úsala antes de implementar cualquier funcionalidad nueva.
---

# Redactar una spec

1. Obtén el contexto: el texto del issue (si hay número, usa `gh issue view <n>`), la idea del usuario
   y el código relacionado (solo lectura).
2. Copia `docs/specs/0000-template.md` a `docs/specs/NNNN-titulo-corto.md` usando el siguiente número libre.
3. Completa todas las secciones. Reglas:
   - Los criterios de aceptación van numerados (CA1, CA2, ...) y en formato Dado / Cuando / Entonces.
   - Cada criterio debe ser verificable con una prueba automatizada o con un paso manual explícito.
   - "Fuera de alcance" es obligatorio: escribe al menos un punto.
   - Lo que no sepas, déjalo como `[PREGUNTA: ...]` en vez de inventarlo.
4. Termina con la lista de preguntas abiertas para el humano. No empieces a implementar.
