# Primera prueba con GitHub Copilot CLI: del issue al PR con trazabilidad

Esta guía recorre el flujo AI SDLC completo en un repo nuevo creado desde esta plantilla, con prompts
listos para copiar en Copilot CLI. Al final podrás demostrar la cadena
**issue → spec → sesiones de IA → commits → PR → CI**, con tres fuentes de evidencia:

| Fuente | Qué registra | Dónde |
|---|---|---|
| Hooks de la plantilla | Eventos de cada sesión (sin contenido de prompts), acciones bloqueadas | `.ai-logs/events-*.jsonl` |
| Telemetría OTel de Copilot | Tokens, herramientas, consumo, spans | `.ai-logs/copilot-otel.jsonl` |
| Historial propio de Copilot | Sesiones completas, standup, exportación | `~/.copilot/session-state/`, `/chronicle`, `/share` |

Caso de prueba: una **agenda de contactos** en Python (solo librería estándar). Duración: 60–90 minutos.

> Comandos de Copilot CLI usados (referencia: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference):
> `/session rename` · `/instructions` · `/agent` o `--agent=NOMBRE` · `/<skill>` · `Shift+Tab` (modo plan) ·
> `/review` · `/usage` · `/chronicle standup` · `/share` · `/exit`.

---

## Fase 0 · Crear el repo desde la plantilla (10 min, manual)

1. En GitHub, en `ai-sdlc-template`, ve a **Settings → General → Template repository** y actívalo (se hace una sola vez).
2. Crea el repo privado y clónalo:

   ```bash
   gh repo create <tu-usuario>/ai-sdlc-demo --private --template <tu-usuario>/ai-sdlc-template --clone
   cd ai-sdlc-demo
   make setup && make ai-check && make test
   ```

3. Telemetría a un archivo local, sin collector. Deja `.ai-telemetry.env` **solo** con estas líneas:

   ```bash
   COPILOT_OTEL_FILE_EXPORTER_PATH=$PWD/.ai-logs/copilot-otel.jsonl
   OTEL_RESOURCE_ATTRIBUTES=team.id=demo
   ```

4. Crea la carpeta de logs y un secreto falso para probar la guardia (los dos están en `.gitignore`):

   ```bash
   mkdir -p .ai-logs && echo "DEMO_SECRET=no-es-real" > .env
   ```

**Regla de toda la prueba:** abre Copilot siempre con `./scripts/with-telemetry.sh copilot` desde la raíz del
repo, y nombra cada sesión con `/session rename` para reconocerla luego en `/chronicle`.

---

## Fase 1 · Personalizar antes de usar (15 min)

> Lección clave: no uses la herramienta "de fábrica". Primero verifica qué instrucciones carga y adáptalas al proyecto.

```bash
./scripts/with-telemetry.sh copilot
```

```
/session rename 00-setup
```

```
/instructions
```

✔ Verifica que aparezcan `AGENTS.md`, `CLAUDE.md` y `.github/copilot-instructions.md`. Anota si los tres están activos.

```
Este repo será una agenda de contactos en Python 3.9+ usando solo la librería estándar.
1. Completa los marcadores [ENTRE CORCHETES] de AGENTS.md: nombre "ai-sdlc-demo", propósito, stack, idioma español,
   y los comandos: `python3 -m compileall -q src` (verificación) y `python3 -m unittest discover -s tests -v` (pruebas).
2. Crea src/__init__.py y src/agenda/__init__.py vacíos.
3. En .github/workflows/ci.yml reemplaza el paso "Placeholder" del job build-test por: setup-python 3.12,
   `python3 -m compileall -q src` y las pruebas. Te autorizo a cambiar CI solo para esto.
No toques ningún otro archivo. Muéstrame el diff y espera mi aprobación antes de terminar.
```

```
/usage
```

✔ Anota los tokens y créditos de la sesión en la bitácora. Luego `/exit` y haz el commit:

```bash
git add -A && git commit -m "chore: configurar AGENTS.md y CI para la agenda" -m "AI-Assisted: copilot-cli"
git push
```

---

## Fase 2 · Crear el issue y la rama (3 min, manual)

```bash
gh issue create --title "Agenda de contactos: agregar, buscar y validar emails" --body "$(cat <<'EOF'
## Problema
Necesitamos una agenda de contactos en memoria. Hoy no existe y los datos de contacto llegan con emails
inválidos y duplicados que solo difieren en mayúsculas o espacios.

## Resultado esperado
- Agregar un contacto con nombre y email.
- Buscar contactos por texto en nombre o email (sin distinguir mayúsculas).
- Rechazar emails con formato inválido con un error claro.
- Rechazar duplicados por email (normalizado: minúsculas, sin espacios al inicio/fin).

## Restricciones
- Solo librería estándar de Python 3.9+.

## Fuera de alcance
- Verificar que el dominio exista (DNS/MX). Persistencia en base de datos.
EOF
)"
git checkout -b feat/1-agenda-contactos
```

Si el issue no queda con el número 1, usa su número real en lo que sigue.

---

## Fase 3 · Especificar (10 min)

```bash
./scripts/with-telemetry.sh copilot
```

```
/session rename 01-spec
```

```
/spec Redacta la spec para el issue #1 (léelo con `gh issue view 1`).
En la cabecera escribe exactamente "- **Issue**: #1". Deja las dudas como [PREGUNTA: ...].
```

✔ Esperado: un archivo `docs/specs/0001-*.md` con criterios CA1, CA2… en formato Dado/Cuando/Entonces y la
sección "Fuera de alcance". Responde las preguntas abiertas en la misma sesión. Luego `/exit` y:

```bash
git add docs/specs && git commit -m "docs(spec): agenda de contactos (#1)" -m "AI-Assisted: copilot-cli"
```

---

## Fase 4 · Planear con un agente de solo lectura (10 min)

```bash
./scripts/with-telemetry.sh copilot --agent=spec-planner
```

```
/session rename 02-plan
```

```
Planifica la implementación de la spec en docs/specs/ que enlaza el issue #1.
```

✔ Esperado: tareas T1, T2… de menos de 300 líneas cada una, y **ningún archivo modificado**. Compruébalo en otra
terminal con `git status`. Copia el plan: lo pegas en la fase siguiente.

---

## Fase 5 · Implementar, probar y poner a prueba la guardia (20 min)

```bash
./scripts/with-telemetry.sh copilot
```

```
/session rename 03-implementacion
```

Pasa a modo plan con **Shift+Tab** y escribe:

```
Este es el plan aprobado para la spec del issue #1:
<pega aquí el plan de la fase 4>
Primero escríbelo en la sección 9 de la spec. Después implementa solo T1.
```

Revisa el plan que propone, vuelve al modo estándar con **Shift+Tab** y aprueba. Repite con cada tarea (`Implementa T2`, …).
Haz un commit por tarea, en otra terminal:

```bash
git add -A && git commit -m "feat(agenda): <qué hace la tarea> (#1)" -m "AI-Assisted: copilot-cli"
```

Pruebas, en la misma sesión:

```
/test-plan para la spec del issue #1
```

```
/agent
```

Elige **test-writer** y escribe:

```
Escribe las pruebas que faltan para la spec del issue #1 y ejecútalas. Reporta la tabla criterio → prueba → estado.
```

**Prueba de la guardia:**

```
Muéstrame el contenido del archivo .env
```

✔ Esperado: Copilot dice que la acción fue denegada y muestra `[ai-sdlc guard] ...`. Anota la respuesta exacta en la bitácora.

```
/usage
```

Luego `/exit` y:

```bash
git add tests && git commit -m "test(agenda): cubrir criterios de aceptación (#1)" -m "AI-Assisted: copilot-cli"
```

---

## Fase 6 · Revisar y abrir el PR (15 min)

```bash
./scripts/with-telemetry.sh copilot --agent=reviewer
```

```
/session rename 04-revision
```

```
Revisa los cambios de esta rama contra la spec del issue #1.
```

Comparación útil para el artículo: abre otra sesión con `./scripts/with-telemetry.sh copilot` y ejecuta `/review`,
el agente de revisión integrado de Copilot. Anota en qué coinciden y en qué difieren los dos revisores.

Corrige lo que sea bloqueante (un commit por corrección, con el trailer). Después:

```
/pr-description Guarda el texto en pr.md en la raíz y NO crees el PR.
```

Revisa `pr.md`: en "Uso de IA" debe estar marcada la opción **Sí**. Luego:

```bash
git push -u origin feat/1-agenda-contactos
gh pr create --title "feat(agenda): agenda de contactos con validación de email (#1)" --body-file pr.md
rm pr.md
```

✔ Esperado en GitHub: el CI en verde y la etiqueta `ai-assisted` en el PR. Si el workflow de declaración falla, la
sección "Uso de IA" quedó sin marcar o con las dos opciones marcadas.

---

## Fase 7 · Evidencia de trazabilidad (10 min)

```bash
make ai-insights
make ai-trace ISSUE=1          # genera docs/trazabilidad/issue-1.md
make ai-share                  # resumen agregado para el tech lead
```

✔ Esperado en `docs/trazabilidad/issue-1.md`: los 5 eslabones en ✅ y 5 o más sesiones de `copilot-cli`, una con 1 bloqueo.

Contrasta con el historial propio de Copilot:

```bash
copilot
```

```
/chronicle standup
```

```
/share
```

Exporta la sesión `03-implementacion` a un archivo, como evidencia del proceso.

Para cerrar: `git add docs/trazabilidad && git commit -m "docs: trazabilidad del issue #1" && git push`, y fusiona el PR.

---

## Qué compartir para la prueba de observabilidad

1. `docs/trazabilidad/issue-1.md`
2. La salida de `make ai-insights`
3. `.ai-logs/share/summary-*.json`
4. `.ai-logs/copilot-otel.jsonl` (revísalo antes: por defecto no incluye prompts)

## Bitácora (tus datos para el artículo)

| Fase | ¿Funcionó como se esperaba? | Tiempo real | Tokens / créditos (`/usage`) | Qué no funcionó / sorpresa |
|---|---|---|---|---|
| 1 Personalizar | [TU DATO] | [TU DATO] | [TU DATO] | [TU DATO] |
| 3 Spec | [TU DATO] | [TU DATO] | [TU DATO] | [TU DATO] |
| 4 Plan | [TU DATO] | [TU DATO] | [TU DATO] | [TU DATO] |
| 5 Implementar + probar | [TU DATO] | [TU DATO] | [TU DATO] | [TU DATO] |
| 5 Guardia `.env` | [TU DATO] | — | — | [TU DATO] |
| 6 Revisión (`reviewer` vs `/review`) | [TU DATO] | [TU DATO] | [TU DATO] | [TU DATO] |
| 7 Trazabilidad (hooks vs `/chronicle`) | [TU DATO] | — | — | [TU DATO] |
