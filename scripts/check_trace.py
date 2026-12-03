#!/usr/bin/env python3
"""Verifica y reporta la trazabilidad de una funcionalidad: issue → spec → sesiones de IA → commits → PR.

  python3 scripts/check_trace.py --issue 1                       # rama actual vs origin/main
  python3 scripts/check_trace.py --issue 1 --out docs/trazabilidad/issue-1.md

Fuentes: docs/specs/ (enlace al issue), .ai-logs/*.jsonl (hooks, filtrados por rama), git log
(trailer AI-Assisted) y, si `gh` está disponible y autenticado, el PR de la rama.
Solo librería estándar. Sale con código 1 si falta algún eslabón obligatorio.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TRAILER = re.compile(r"^AI-Assisted:\s*(\S+)", re.I | re.M)


def sh(*args: str, strip: bool = True) -> str:
    out = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        return ""
    # Ojo: str.strip() también elimina \x1e (separador de registros) y rompería el parseo de git log.
    return out.stdout.strip() if strip else out.stdout


def find_specs(issue: int) -> list[pathlib.Path]:
    pat = re.compile(rf"\*\*Issue\*\*:\s*#{issue}\b")
    return [p for p in sorted((ROOT / "docs" / "specs").glob("[0-9]*.md"))
            if not p.name.startswith("0000") and pat.search(p.read_text(encoding="utf-8"))]


def branch_commits(base: str) -> list[dict]:
    raw = sh("git", "log", "--reverse", f"{base}..HEAD", "--format=%x1e%h%x1f%s%x1f%B%x1f", "--name-only", strip=False)
    commits = []
    for chunk in raw.split("\x1e")[1:]:
        sha, subject, body, files = chunk.split("\x1f", 3)
        commits.append({"sha": sha, "subject": subject, "tools": TRAILER.findall(body),
                        "files": [f for f in files.strip().splitlines() if f]})
    return commits


def sessions_for(branch: str) -> dict[str, dict]:
    sessions: dict[str, dict] = {}
    for f in sorted((ROOT / ".ai-logs").glob("events-*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("branch") != branch or not e.get("session_id"):
                continue
            s = sessions.setdefault(e["session_id"], {"tool": e.get("tool"), "start": e["ts"], "end": e["ts"],
                                                      "events": collections.Counter(), "agents": set(), "blocked": []})
            s["end"] = max(s["end"], e["ts"])
            s["events"][e.get("event")] += 1
            if e.get("agent_type"):
                s["agents"].add(e["agent_type"])
            if e.get("event") == "blocked":
                s["blocked"].append(e.get("reason", "?"))
    return sessions


def pr_info(branch: str) -> dict | None:
    if not shutil.which("gh"):
        return None
    raw = sh("gh", "pr", "view", branch, "--json", "number,url,state,labels")
    return json.loads(raw) if raw else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue", type=int, required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--out")
    args = ap.parse_args()

    branch = sh("git", "rev-parse", "--abbrev-ref", "HEAD")
    specs = find_specs(args.issue)
    commits = branch_commits(args.base)
    sessions = sessions_for(branch)
    pr = pr_info(branch)

    ai_commits = [c for c in commits if c["tools"]]
    test_files = sorted({f for c in commits for f in c["files"] if f.startswith("tests/")})
    checks = [
        ("Spec enlazada al issue", bool(specs), ", ".join(p.relative_to(ROOT).as_posix() for p in specs) or "no hay spec con **Issue**: #N"),
        ("Sesiones de IA registradas en la rama", bool(sessions), f"{len(sessions)} sesión(es)"),
        ("Commits con trailer AI-Assisted", bool(ai_commits), f"{len(ai_commits)}/{len(commits)} commit(s)"),
        ("Pruebas modificadas", bool(test_files), ", ".join(test_files) or "ninguna"),
        ("PR abierto y etiquetado", bool(pr and any(l["name"] in ("ai-assisted", "no-ai") for l in pr.get("labels", []))),
         (f"#{pr['number']} {pr['state']} {[l['name'] for l in pr.get('labels', [])]}" if pr else "sin PR o sin `gh`")),
    ]

    lines = [f"# Trazabilidad · issue #{args.issue} · rama `{branch}`", "", "## Verificación", "",
             "| Eslabón | Estado | Evidencia |", "|---|---|---|"]
    lines += [f"| {name} | {'✅' if ok else '❌'} | {ev} |" for name, ok, ev in checks]
    lines += ["", "## Sesiones de IA (hooks)", "",
              "| Sesión | Herramienta | Inicio → fin (UTC) | Prompts | Herramientas | Fallos | Bloqueos | Subagentes |",
              "|---|---|---|---|---|---|---|---|"]
    for sid, s in sorted(sessions.items(), key=lambda kv: kv[1]["start"]):
        ev = s["events"]
        lines.append(f"| `{sid[:8]}` | {s['tool']} | {s['start'][:16]} → {s['end'][11:16]} | {ev['prompt']} | "
                     f"{ev['post_tool'] + ev['tool_failure']} | {ev['tool_failure']} | {len(s['blocked'])} | "
                     f"{', '.join(sorted(s['agents'])) or '-'} |")
    lines += ["", "## Commits", "", "| Commit | Mensaje | AI-Assisted | Archivos |", "|---|---|---|---|"]
    lines += [f"| `{c['sha']}` | {c['subject']} | {', '.join(c['tools']) or '-'} | {len(c['files'])} |" for c in commits]
    blocked = [(sid[:8], r) for sid, s in sessions.items() for r in s["blocked"]]
    if blocked:
        lines += ["", "## Acciones bloqueadas por la política", ""] + [f"- `{sid}`: {r}" for sid, r in blocked]
    report = "\n".join(lines) + "\n"

    print(report)
    if args.out:
        pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(args.out).write_text(report, encoding="utf-8")
    required = checks[:3]
    return 0 if all(ok for _, ok, _ in required) else 1


if __name__ == "__main__":
    sys.exit(main())
