.PHONY: help ai-sync ai-check ai-insights ai-share ai-trace test setup

help: ## Muestra esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup: ## Prepara el entorno local (telemetría y permisos de scripts)
	@test -f .ai-telemetry.env || cp ai-telemetry.env.example .ai-telemetry.env
	@chmod +x scripts/*.sh scripts/*.py scripts/ai-hooks/*.py
	@echo "Listo. Edita .ai-telemetry.env y usa: ./scripts/with-telemetry.sh copilot"

ai-sync: ## Regenera agentes y comandos desde ai/agents/ y .claude/skills/
	python3 scripts/sync_agents.py

ai-check: ## Valida configuración y sincronía (igual que CI)
	python3 scripts/validate_config.py
	python3 scripts/sync_agents.py --check

ai-insights: ## Resumen de uso de IA de los últimos 7 días
	python3 scripts/ai_insights.py --since 7d

ai-share: ## Genera el resumen agregado para el tech lead
	python3 scripts/ai_insights.py --share --since 7d

ai-trace: ## Trazabilidad issue → spec → sesiones → commits → PR: make ai-trace ISSUE=1
	python3 scripts/check_trace.py --issue $(ISSUE) --out docs/trazabilidad/issue-$(ISSUE).md

test: ## Pruebas de los scripts de IA
	python3 -m unittest discover -s tests -v
