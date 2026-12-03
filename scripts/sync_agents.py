#!/usr/bin/env python3
"""Genera los agentes y comandos de cada herramienta desde una sola fuente.

Fuente (edita SOLO estos):
  ai/agents/<nombre>.md     frontmatter: name, description, capabilities: [read, search, edit, execute]
  .claude/skills/<n>/SKILL.md  (las skills ya son compartidas: Claude Code, Copilot CLI y OpenCode leen .claude/skills)

Generado (no editar a mano):
  .claude/agents/<nombre>.md          Claude Code   (tools: Read, Grep, Glob, ...)
  .github/agents/<nombre>.agent.md    Copilot CLI   (tools: [read, search, ...])
  .opencode/agents/<nombre>.md        OpenCode V2   (mode: subagent + permissions)
  .opencode/commands/<skill>.md       OpenCode      (atajo /<skill> que invoca la skill)

Uso:
  python3 scripts/sync_agents.py          # escribe los archivos
  python3 scripts/sync_agents.py --check  # falla (exit 1) si hay archivos desactualizados; úsalo en CI
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VALID_CAPS = {"read", "search", "edit", "execute"}
HEADER = "# GENERADO por scripts/sync_agents.py desde {src}. No editar a mano."

CLAUDE_TOOLS = {"read": ["Read"], "search": ["Grep", "Glob"], "edit": ["Edit", "Write"], "execute": ["Bash"]}
COPILOT_TOOLS = {"read": "read", "search": "search", "edit": "edit", "execute": "execute"}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parser mínimo para el frontmatter controlado de este repo (clave: valor y listas [a, b])."""
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError("falta el frontmatter --- ... ---")
    meta: dict = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            meta[key.strip()] = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
        else:
            meta[key.strip()] = value.strip("'\"")
    return meta, m.group(2).lstrip("\n")


def load_agents() -> list[dict]:
    agents = []
    for path in sorted((ROOT / "ai" / "agents").glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        name = meta.get("name") or path.stem
        if name != path.stem:
            raise ValueError(f"{path}: name '{name}' debe coincidir con el nombre de archivo")
        caps = meta.get("capabilities", [])
        bad = set(caps) - VALID_CAPS
        if bad or not meta.get("description"):
            raise ValueError(f"{path}: capabilities inválidas {bad} o falta description")
        agents.append({"name": name, "description": meta["description"], "caps": caps,
                       "body": body, "src": path.relative_to(ROOT).as_posix()})
    return agents


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_claude(a: dict) -> str:
    tools = [t for c in ["read", "search", "edit", "execute"] if c in a["caps"] for t in CLAUDE_TOOLS[c]]
    return (f"---\n{HEADER.format(src=a['src'])}\nname: {a['name']}\ndescription: {yaml_str(a['description'])}\n"
            f"tools: {', '.join(tools)}\n---\n\n{a['body']}")


def render_copilot(a: dict) -> str:
    tools = ", ".join(f'"{COPILOT_TOOLS[c]}"' for c in ["read", "search", "edit", "execute"] if c in a["caps"])
    return (f"---\n{HEADER.format(src=a['src'])}\nname: {a['name']}\ndescription: {yaml_str(a['description'])}\n"
            f"tools: [{tools}]\n---\n\n{a['body']}")


def render_opencode(a: dict) -> str:
    rules = []
    if "edit" not in a["caps"]:
        rules.append("  - action: edit\n    resource: \"*\"\n    effect: deny")
    if "execute" not in a["caps"]:
        rules.append("  - action: shell\n    resource: \"*\"\n    effect: deny")
    perms = ("permissions:\n" + "\n".join(rules) + "\n") if rules else ""
    return (f"---\n{HEADER.format(src=a['src'])}\ndescription: {yaml_str(a['description'])}\nmode: subagent\n"
            f"{perms}---\n\n{a['body']}")


def render_opencode_command(skill_dir: pathlib.Path) -> str:
    meta, _ = parse_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    src = (skill_dir / "SKILL.md").relative_to(ROOT).as_posix()
    return (f"---\n{HEADER.format(src=src)}\ndescription: {yaml_str(meta.get('description', skill_dir.name))}\n---\n\n"
            f"Usa la skill `{skill_dir.name}` (definida en `{src}`) para la siguiente solicitud:\n\n$ARGUMENTS\n")


def planned_files() -> dict[pathlib.Path, str]:
    files: dict[pathlib.Path, str] = {}
    for a in load_agents():
        files[ROOT / ".claude" / "agents" / f"{a['name']}.md"] = render_claude(a)
        files[ROOT / ".github" / "agents" / f"{a['name']}.agent.md"] = render_copilot(a)
        files[ROOT / ".opencode" / "agents" / f"{a['name']}.md"] = render_opencode(a)
    for skill_dir in sorted((ROOT / ".claude" / "skills").iterdir()):
        if (skill_dir / "SKILL.md").exists():
            files[ROOT / ".opencode" / "commands" / f"{skill_dir.name}.md"] = render_opencode_command(skill_dir)
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    stale = []
    for path, content in planned_files().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            stale.append(path.relative_to(ROOT).as_posix())
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    if args.check and stale:
        print("Archivos generados desactualizados (ejecuta `make ai-sync`):\n  " + "\n  ".join(stale))
        return 1
    print(f"{'Desactualizados' if args.check else 'Actualizados'}: {len(stale)} archivo(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
