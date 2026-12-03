#!/usr/bin/env bash
# Ejecuta una herramienta de IA con la telemetría del equipo activada.
#   ./scripts/with-telemetry.sh copilot
#   ./scripts/with-telemetry.sh claude
#   ./scripts/with-telemetry.sh opencode
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
env_file="${AI_TELEMETRY_ENV:-$root/.ai-telemetry.env}"

if [[ ! -f "$env_file" ]]; then
  echo "No existe $env_file. Copia ai-telemetry.env.example a .ai-telemetry.env y ajústalo." >&2
  exit 1
fi

set -a
# shellcheck disable=SC1090
source "$env_file"
set +a

# Seudónimo estable del dev (nunca el email): sha256(email)[:12], igual que los hooks.
email="$(git config user.email || true)"
if [[ -n "$email" ]]; then
  dev_id="$(python3 -c 'import hashlib,os,sys; print(hashlib.sha256((os.environ.get("AI_LOG_USER_SALT","")+sys.argv[1].lower()).encode()).hexdigest()[:12])' "$email")"
  export OTEL_RESOURCE_ATTRIBUTES="${OTEL_RESOURCE_ATTRIBUTES:+$OTEL_RESOURCE_ATTRIBUTES,}dev.id=$dev_id,repo=$(basename "$root")"
fi

exec "$@"
