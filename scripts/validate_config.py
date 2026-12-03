#!/usr/bin/env python3
"""Valida la configuración de IA del repo (lo usa CI). Solo librería estándar."""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors: list[str] = []


def check_json(rel: str) -> dict:
    try:
        return json.loads((ROOT / rel).read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{rel}: JSON inválido ({exc})")
        return {}


claude = check_json(".claude/settings.json")
copilot = check_json(".github/hooks/ai-sdlc.json")
check_json("opencode.json")
policy = check_json("scripts/ai-hooks/policy.json")

if copilot.get("version") != 1:
    errors.append(".github/hooks/ai-sdlc.json: falta \"version\": 1")
for event, entries in copilot.get("hooks", {}).items():
    for e in entries:
        if not (e.get("bash") or e.get("command") or e.get("powershell")):
            errors.append(f"Copilot hook {event}: necesita bash, powershell o command")

for event, groups in claude.get("hooks", {}).items():
    for g in groups:
        for h in g.get("hooks", []):
            if "CLAUDE_PROJECT_DIR:-" not in h.get("command", ""):
                errors.append(f"Claude hook {event}: usa ${{CLAUDE_PROJECT_DIR:-...}} (Copilot CLI también lee este archivo)")

for rule in policy.get("deny_shell", []):
    try:
        re.compile(rule["pattern"])
    except (re.error, KeyError) as exc:
        errors.append(f"policy.json: patrón inválido {rule!r} ({exc})")

for skill in sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md")):
    text = skill.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l) if m else {}
    name = meta.get("name", "").strip()
    if name != skill.parent.name:
        errors.append(f"{skill.relative_to(ROOT)}: name '{name}' debe ser igual al directorio '{skill.parent.name}'")
    if not meta.get("description", "").strip():
        errors.append(f"{skill.relative_to(ROOT)}: falta description")

if errors:
    print("Errores de configuración de IA:\n  " + "\n  ".join(errors))
    sys.exit(1)
print("Configuración de IA válida.")
