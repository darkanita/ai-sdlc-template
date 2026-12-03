#!/usr/bin/env python3
"""Hook unificado de AI SDLC para Claude Code, GitHub Copilot CLI y OpenCode.

Dos responsabilidades:
  1. Registrar cada evento en `.ai-logs/events-AAAA-MM.jsonl` con un esquema común
     (`ai-usage-event/v1`), SIN contenido de prompts ni respuestas por defecto.
  2. (con --guard) Denegar acciones peligrosas definidas en `policy.json`.

Uso (lo invocan los archivos de configuración de cada herramienta):
  python3 hook.py --source claude  --event pre_tool --guard   < payload.json
  python3 hook.py --source copilot --event post_tool          < payload.json

Variables de entorno:
  AI_LOG_DISABLED=1   no registra nada (la guardia sigue activa)
  AI_LOG_DIR=ruta     carpeta de logs (por defecto <raíz del repo>/.ai-logs)
  AI_LOG_DETAILS=1    guarda comandos completos y mensajes de error (cuidado: pueden tener datos sensibles)

Diseño:
  - Solo librería estándar de Python 3.9+.
  - Registrar nunca rompe la sesión: cualquier error de logging sale con código 0.
  - La guardia solo deniega ante coincidencias explícitas de la política.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import fnmatch
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

SCHEMA = "ai-usage-event/v1"
HERE = pathlib.Path(__file__).resolve().parent

TOOL_IDS = {"claude": "claude-code", "copilot": "copilot-cli", "opencode": "opencode"}

# Nombres de herramientas de shell y de archivos en las tres herramientas (comparación en minúsculas).
SHELL_TOOLS = {"bash", "shell", "powershell", "execute", "run_shell_command", "terminal"}
FILE_TOOLS = {"read", "view", "edit", "multiedit", "write", "create", "notebookedit",
              "notebookread", "str_replace", "str_replace_editor", "apply_patch"}
PATH_KEYS = ("file_path", "filePath", "path", "filename", "notebook_path")


# --------------------------------------------------------------------------- utilidades

def _run_git(args: list[str], cwd: str) -> str | None:
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=3)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except Exception:
        return None


def repo_root(cwd: str) -> str:
    return _run_git(["rev-parse", "--show-toplevel"], cwd) or cwd


def pseudonym(root: str) -> str | None:
    """Identificador seudónimo estable del dev: sha256(email de git)[:12]. Nunca se guarda el email."""
    email = _run_git(["config", "user.email"], root)
    if not email:
        return None
    salt = os.environ.get("AI_LOG_USER_SALT", "")
    return hashlib.sha256((salt + email.lower()).encode()).hexdigest()[:12]


def first(d: dict, *keys, default=None):
    for k in keys:
        if isinstance(d, dict) and d.get(k) is not None:
            return d[k]
    return default


def as_dict(value) -> dict:
    """Copilot puede enviar toolArgs como string JSON; lo normalizamos a dict."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, dict) else {"command": value}
        except ValueError:
            return {"command": value}
    return {}


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def load_policy() -> dict:
    try:
        return json.loads((HERE / "policy.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


# --------------------------------------------------------------------------- normalización

def extract_tool(payload: dict) -> tuple[str | None, dict]:
    name = first(payload, "tool_name", "toolName", "tool")
    tool_input = as_dict(first(payload, "tool_input", "toolArgs", "args", "input", default={}))
    return name, tool_input


def shell_command(tool_name: str | None, tool_input: dict) -> str | None:
    if tool_name and tool_name.lower() in SHELL_TOOLS:
        cmd = first(tool_input, "command", "cmd", "script")
        return cmd if isinstance(cmd, str) else None
    return None


def file_path(tool_name: str | None, tool_input: dict) -> str | None:
    if tool_name and tool_name.lower() in FILE_TOOLS:
        p = first(tool_input, *PATH_KEYS)
        return p if isinstance(p, str) else None
    return None


def build_event(source: str, event: str, payload: dict, root: str) -> dict:
    details = os.environ.get("AI_LOG_DETAILS") == "1"
    tool_name, tool_input = extract_tool(payload)
    cmd = shell_command(tool_name, tool_input)
    path = file_path(tool_name, tool_input)
    prompt = first(payload, "prompt", "userPrompt", "user_prompt", "initialPrompt", "initial_prompt")
    result = first(payload, "tool_result", "toolResult", default={})
    error = first(payload, "error")

    rec = {
        "schema": SCHEMA,
        "ts": now_iso(),
        "tool": TOOL_IDS.get(source, source),
        "event": event,
        "session_id": first(payload, "session_id", "sessionId", "sessionID"),
        "repo": pathlib.Path(root).name,
        "branch": _run_git(["rev-parse", "--abbrev-ref", "HEAD"], root),
        "dev": pseudonym(root),
        "tool_name": tool_name,
        # Por defecto solo el programa invocado (p. ej. "npm"), no sus argumentos.
        "shell_cmd": (cmd if details else cmd.split()[0]) if cmd else None,
        "file_ext": pathlib.Path(path).suffix or pathlib.Path(path).name if path else None,
        "prompt_chars": len(prompt) if isinstance(prompt, str) else None,
        "status": first(result, "result_type", "resultType") if isinstance(result, dict) else None,
        "error": (str(error)[:300] if details else True) if error else None,
        "reason": first(payload, "reason", "stop_reason", "stopReason", "source"),
        "agent_type": first(payload, "agent_type", "agentType"),
        "transcript_path": first(payload, "transcript_path", "transcriptPath"),
    }
    return {k: v for k, v in rec.items() if v is not None}


def write_event(rec: dict, root: str) -> None:
    if os.environ.get("AI_LOG_DISABLED") == "1":
        return
    log_dir = pathlib.Path(os.environ.get("AI_LOG_DIR") or pathlib.Path(root) / ".ai-logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    fname = log_dir / f"events-{rec['ts'][:7]}.jsonl"
    with fname.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


# --------------------------------------------------------------------------- guardia

def _path_denied(path: str, policy: dict) -> bool:
    name = pathlib.PurePosixPath(path.replace("\\", "/"))
    allow = policy.get("allow_paths", [])
    if any(fnmatch.fnmatch(name.name, g) or fnmatch.fnmatch(str(name), g) for g in allow):
        return False
    return any(fnmatch.fnmatch(name.name, g) or fnmatch.fnmatch(str(name), g)
               for g in policy.get("deny_paths", []))


def check_policy(tool_name: str | None, tool_input: dict, policy: dict) -> str | None:
    """Devuelve el motivo de denegación o None si la acción está permitida."""
    cmd = shell_command(tool_name, tool_input)
    if cmd:
        for rule in policy.get("deny_shell", []):
            if re.search(rule["pattern"], cmd):
                return rule["reason"]
        for token in re.split(r"[\s;|&<>()'\"]+", cmd):
            if token and _path_denied(token, policy):
                return f"El comando accede a un archivo protegido ({pathlib.Path(token).name})."
    path = file_path(tool_name, tool_input)
    if path and _path_denied(path, policy):
        return f"Archivo protegido por la política del repo: {pathlib.Path(path).name}. Usa .env.example o pide el valor al equipo."
    return None


def emit_denial(source: str, reason: str) -> int:
    msg = f"[ai-sdlc guard] {reason}"
    if source == "copilot":
        # Copilot CLI: JSON en stdout con permissionDecision=deny (requiere permissionDecisionReason).
        print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": msg}))
        return 0
    # Claude Code: código de salida 2 bloquea la llamada y envía stderr al modelo.
    print(msg, file=sys.stderr)
    return 2


# --------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, choices=sorted(TOOL_IDS))
    ap.add_argument("--event", required=True)
    ap.add_argument("--guard", action="store_true")
    args = ap.parse_args(argv)

    # Copilot CLI también lee .claude/settings.json. Si este hook "de Claude" se ejecuta fuera de
    # Claude Code (no existe CLAUDE_PROJECT_DIR), salimos sin hacer nada para no duplicar eventos:
    # el hook propio de Copilot (.github/hooks/) ya cubre esa sesión.
    if args.source == "claude" and not os.environ.get("CLAUDE_PROJECT_DIR"):
        return 0

    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ""
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
    except Exception:
        payload = {}

    cwd = first(payload, "cwd", default=os.getcwd())
    root = os.environ.get("CLAUDE_PROJECT_DIR") or repo_root(cwd if os.path.isdir(str(cwd)) else os.getcwd())

    try:
        write_event(build_event(args.source, args.event, payload, root), root)
    except Exception:
        pass  # registrar nunca debe interrumpir la sesión

    if args.guard:
        tool_name, tool_input = extract_tool(payload)
        reason = check_policy(tool_name, tool_input, load_policy())
        if reason:
            try:
                blocked = build_event(args.source, "blocked", payload, root)
                blocked["reason"] = reason
                write_event(blocked, root)
            except Exception:
                pass
            return emit_denial(args.source, reason)
    return 0


if __name__ == "__main__":
    sys.exit(main())
