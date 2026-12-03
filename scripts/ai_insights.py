#!/usr/bin/env python3
"""Resume el uso de IA registrado por los hooks en .ai-logs/*.jsonl.

  python3 scripts/ai_insights.py                 # últimos 7 días, tabla en consola
  python3 scripts/ai_insights.py --since 30d     # otro periodo
  python3 scripts/ai_insights.py --json          # salida JSON
  python3 scripts/ai_insights.py --share         # resumen AGREGADO para el tech lead (sin IDs de sesión,
                                                 # sin rutas, sin contenido) en .ai-logs/share/

Solo librería estándar.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def parse_since(value: str) -> _dt.datetime:
    now = _dt.datetime.now(_dt.timezone.utc)
    if value.endswith("d") and value[:-1].isdigit():
        return now - _dt.timedelta(days=int(value[:-1]))
    return _dt.datetime.fromisoformat(value).replace(tzinfo=_dt.timezone.utc)


def load_events(log_dir: pathlib.Path, since: _dt.datetime) -> list[dict]:
    events = []
    for f in sorted(log_dir.glob("events-*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                ev = json.loads(line)
                ts = _dt.datetime.fromisoformat(ev["ts"].replace("Z", "+00:00"))
            except (ValueError, KeyError):
                continue
            if ts >= since:
                events.append(ev)
    return events


def summarize(events: list[dict]) -> dict:
    by_tool: dict[str, dict] = {}
    for tool in sorted({e.get("tool", "?") for e in events}):
        evs = [e for e in events if e.get("tool") == tool]
        sessions = {e.get("session_id") for e in evs if e.get("session_id")}
        tool_calls = [e for e in evs if e.get("event") == "post_tool"]
        failures = [e for e in evs if e.get("event") == "tool_failure"]
        blocked = [e for e in evs if e.get("event") == "blocked"]
        attempted = len(tool_calls) + len(failures)
        by_tool[tool] = {
            "sessions": len(sessions),
            "prompts": sum(1 for e in evs if e.get("event") == "prompt"),
            "tool_calls": attempted,
            "tool_failure_rate": round(len(failures) / attempted, 3) if attempted else None,
            "blocked_actions": len(blocked),
            "blocked_reasons": dict(collections.Counter(e.get("reason", "?") for e in blocked).most_common(5)),
            "top_tools": dict(collections.Counter(e.get("tool_name", "?") for e in tool_calls + failures).most_common(5)),
            "top_shell_programs": dict(collections.Counter(e["shell_cmd"].split()[0] for e in evs
                                                           if e.get("shell_cmd") and e.get("event") == "pre_tool").most_common(5)),
            "subagent_runs": sum(1 for e in evs if e.get("event") == "subagent_stop"),
            "branches": len({e.get("branch") for e in evs if e.get("branch")}),
        }
    return {"events": len(events), "by_tool": by_tool}


def share_payload(events: list[dict], since: _dt.datetime) -> dict:
    """Agregado diario por herramienta; sin session_id, rutas, ramas ni contenido."""
    daily: dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)
    sessions: dict[tuple, set] = collections.defaultdict(set)
    for e in events:
        key = (e["ts"][:10], e.get("tool", "?"), e.get("repo", "?"))
        daily[key][e.get("event", "?")] += 1
        if e.get("session_id"):
            sessions[key].add(e["session_id"])
    devs = {e.get("dev") for e in events if e.get("dev")}
    rows = [{"day": d, "tool": t, "repo": r, "sessions": len(sessions[(d, t, r)]), **dict(c)}
            for (d, t, r), c in sorted(daily.items())]
    return {"schema": "ai-usage-summary/v1", "dev": next(iter(devs)) if len(devs) == 1 else None,
            "since": since.date().isoformat(), "generated": _dt.date.today().isoformat(), "rows": rows}


def print_table(summary: dict, since: str) -> None:
    print(f"\nUso de IA desde {since} — {summary['events']} eventos\n")
    if not summary["by_tool"]:
        print("Sin eventos. ¿Están activos los hooks? Revisa .claude/settings.json y .github/hooks/ai-sdlc.json")
        return
    cols = ["sessions", "prompts", "tool_calls", "tool_failure_rate", "blocked_actions", "subagent_runs"]
    print(f"{'herramienta':<14}" + "".join(f"{c:>19}" for c in cols))
    for tool, s in summary["by_tool"].items():
        print(f"{tool:<14}" + "".join(f"{str(s[c] if s[c] is not None else '-'):>19}" for c in cols))
    for tool, s in summary["by_tool"].items():
        print(f"\n[{tool}] herramientas más usadas: {s['top_tools'] or '-'}")
        print(f"[{tool}] programas de shell: {s['top_shell_programs'] or '-'}")
        if s["blocked_reasons"]:
            print(f"[{tool}] bloqueos: {s['blocked_reasons']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="7d")
    ap.add_argument("--log-dir", default=str(ROOT / ".ai-logs"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--share", action="store_true")
    args = ap.parse_args()

    since = parse_since(args.since)
    events = load_events(pathlib.Path(args.log_dir), since)
    if args.share:
        payload = share_payload(events, since)
        out_dir = pathlib.Path(args.log_dir) / "share"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"summary-{payload['dev'] or 'anon'}-{_dt.date.today().isoformat()}.json"
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Resumen agregado listo para compartir: {out}")
        return 0
    summary = summarize(events)
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print_table(summary, since.date().isoformat())
    return 0


if __name__ == "__main__":
    sys.exit(main())
