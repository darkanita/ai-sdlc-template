---
name: pr-description
description: Redacta la descripción de un pull request con la plantilla del repo, incluida la sección obligatoria "Uso de IA". Úsala al terminar una tarea y antes de abrir el PR.
---

# Descripción de PR

1. Reúne la evidencia: `git log --oneline origin/main..HEAD`, `git diff --stat origin/main...HEAD`
   y la spec enlazada.
2. Llena `.github/pull_request_template.md` sección por sección:
   - **Qué y por qué**: 2–4 frases, enlazando la spec (`docs/specs/...`) y el issue.
   - **Cómo probarlo**: comandos exactos y resultado esperado.
   - **Uso de IA**: marca honestamente si hubo asistencia, qué herramienta(s) y en qué fases;
     describe qué verificó un humano. No infles ni minimices el aporte.
3. Muestra el texto al usuario para revisión. Solo crea el PR (`gh pr create --body-file ...`)
   si el usuario lo pide explícitamente.
