# AGENTS.md — Instrucciones para agentes de IA

> Fuente única de verdad para Claude Code, GitHub Copilot CLI y OpenCode.
> `CLAUDE.md` importa este archivo; Copilot CLI y OpenCode lo leen directamente.
> Mantén este archivo por debajo de ~150 líneas: lo procedimental va en skills (`.claude/skills/`).

## Proyecto

- Nombre: [TU PROYECTO]
- Propósito en una línea: [QUÉ HACE Y PARA QUIÉN]
- Stack: [LENGUAJE / FRAMEWORK / BASE DE DATOS]
- Estructura: `src/` código · `tests/` pruebas · `docs/specs/` especificaciones · `docs/adr/` decisiones

## Comandos

```bash
# Reemplaza con los comandos reales de tu proyecto
[CMD_INSTALAR]      # instalar dependencias
[CMD_LINT]          # lint / formato
[CMD_TEST]          # pruebas unitarias
[CMD_BUILD]         # build
```

Antes de declarar una tarea terminada, ejecuta lint y pruebas y reporta el resultado real.

## Flujo AI SDLC (obligatorio)

1. **Especificar**: toda funcionalidad nueva parte de una spec en `docs/specs/` (skill `spec`).
   Si la spec no existe o es ambigua, pregunta antes de escribir código.
2. **Planear**: propone un plan corto (archivos a tocar, riesgos, pruebas) y espera aprobación
   para cambios de más de un archivo.
3. **Implementar**: incrementos pequeños (idealmente < 300 líneas por PR). Una intención por commit.
4. **Probar**: escribe o actualiza pruebas que cubran los criterios de aceptación (skill `test-plan`).
5. **Revisar**: usa el agente `reviewer` antes de abrir el PR.
6. **Documentar**: abre el PR con la plantilla (skill `pr-description`). Decisiones de arquitectura → ADR (skill `adr`).

## Reglas

- Nunca leas, imprimas ni modifiques `.env`, `*.pem`, llaves o la carpeta `secrets/`. Usa `.env.example`.
- Nunca hagas `git push --force` a `main`, ni borres ramas remotas, ni cambies la configuración de CI sin pedirlo.
- No agregues dependencias nuevas sin justificarlas en el PR (y en un ADR si son estructurales).
- No inventes APIs, rutas ni resultados: si no puedes verificar algo, dilo explícitamente.
- Commits en formato Conventional Commits y con el trailer de atribución:

  ```
  feat(api): validar email en registro

  AI-Assisted: claude-code | copilot-cli | opencode
  ```

- Mensajes, comentarios y docs en [IDIOMA DEL EQUIPO].

## Definición de terminado

- [ ] Criterios de aceptación de la spec cubiertos por pruebas
- [ ] Lint y pruebas pasan localmente
- [ ] PR con la sección "Uso de IA" completa
- [ ] ADR creado si hubo una decisión de arquitectura

## Recursos para el agente

| Tipo | Nombre | Para qué |
|---|---|---|
| Skill | `spec` | Redactar una spec desde un issue |
| Skill | `test-plan` | Derivar pruebas de los criterios de aceptación |
| Skill | `pr-description` | Redactar la descripción del PR con la plantilla |
| Skill | `adr` | Registrar una decisión de arquitectura |
| Skill | `ai-insights` | Resumir el uso de IA registrado por los hooks |
| Agente | `reviewer` | Revisión de solo lectura antes del PR |
| Agente | `test-writer` | Escribir y ejecutar pruebas |
| Agente | `spec-planner` | Convertir una spec en plan de tareas |
