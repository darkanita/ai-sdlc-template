---
name: test-plan
description: Deriva un plan de pruebas a partir de los criterios de aceptación de una spec, con casos felices, borde y de error. Úsala antes o durante la implementación.
---

# Plan de pruebas desde la spec

1. Lee la spec y extrae los criterios de aceptación (CA1, CA2, ...).
2. Para cada criterio, propone casos:
   - camino feliz
   - casos borde (vacíos, límites, unicode, concurrencia si aplica)
   - casos de error (entradas inválidas, dependencias caídas)
3. Indica el nivel adecuado (unitaria / integración / e2e) y por qué.
4. Entrega una tabla `criterio | caso | nivel | dato de prueba | resultado esperado`.
5. Si el usuario lo pide, delega la escritura al agente `test-writer`.
