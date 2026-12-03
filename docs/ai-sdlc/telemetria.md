# Telemetría y logs: qué se captura y cómo

Hay dos capas independientes. Puedes usar solo la primera.

## 1. Hooks → `.ai-logs/events-AAAA-MM.jsonl` (local, siempre activo)

Esquema `ai-usage-event/v1`, una línea por evento:

| Campo | Ejemplo | Nota |
|---|---|---|
| `ts` | `2026-12-03T16:20:11.123Z` | UTC |
| `tool` | `claude-code` · `copilot-cli` · `opencode` | |
| `event` | `session_start` · `prompt` · `pre_tool` · `post_tool` · `tool_failure` · `subagent_stop` · `stop` · `session_end` · `blocked` | |
| `session_id` | | De la herramienta |
| `repo`, `branch` | | Para cruzar con PRs |
| `dev` | `3f9a1c0b2e7d` | sha256 del email de git (12 caracteres); nunca el email |
| `tool_name` | `Bash`, `edit` | |
| `shell_cmd` | `npm` | Solo el programa; el comando completo solo con `AI_LOG_DETAILS=1` |
| `prompt_chars` | `412` | Longitud, **no** el contenido |
| `reason` | | Motivo de bloqueo o de fin de sesión |

Comandos útiles:

```bash
python3 scripts/ai_insights.py --since 7d     # tu resumen
python3 scripts/ai_insights.py --share        # agregado anónimo para el tech lead
```

## 2. OpenTelemetry → collector del tech lead (opcional, recomendado en equipo)

`ai-telemetry.env.example` + `scripts/with-telemetry.sh`. Señales principales por herramienta:

- **Claude Code**: métricas `claude_code.session.count`, `token.usage`, `cost.usage`, `lines_of_code.count`,
  `commit.count`, `pull_request.count`, `code_edit_tool.decision`, `active_time.total`; eventos `user_prompt`,
  `tool_result`, `api_request`. Prompts redactados por defecto. Fuente: https://code.claude.com/docs/en/monitoring-usage
- **Copilot CLI / app**: métricas GenAI de tokens, `github.copilot.tool.call.count`, `agent.turn.count`,
  `code.lines_added/removed`; spans `invoke_agent` / `chat` / `execute_tool`; consumo en `github.copilot.nano_aiu`
  (span raíz) y `total_premium_requests` (evento de cierre). Contenido apagado por defecto. Exportador a archivo
  con `COPILOT_OTEL_FILE_EXPORTER_PATH`. Fuente: https://docs.github.com/en/copilot/reference/enterprise-administrators/opentelemetry-reference
- **OpenCode**: ⚠ soporte experimental (`experimental.openTelemetry`), no confirmado en la documentación oficial;
  usa el plugin de este repo como fuente principal.

## Privacidad

- No se captura contenido de prompts, respuestas ni argumentos completos por defecto.
- `.ai-logs/` y `.ai-telemetry.env` están en `.gitignore`.
- El resumen `--share` no incluye IDs de sesión, ramas ni rutas.
