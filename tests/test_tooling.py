"""Pruebas de sync_agents.py, validate_config.py y ai_insights.py."""
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SyncAgents(unittest.TestCase):
    def test_generated_files_are_in_sync(self):
        proc = subprocess.run([sys.executable, "scripts/sync_agents.py", "--check"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_capability_mapping(self):
        sync = load("sync_agents")
        a = {"name": "x", "description": "d", "caps": ["read", "search"], "body": "b\n", "src": "ai/agents/x.md"}
        self.assertIn("tools: Read, Grep, Glob", sync.render_claude(a))
        self.assertIn('tools: ["read", "search"]', sync.render_copilot(a))
        oc = sync.render_opencode(a)
        self.assertIn("mode: subagent", oc)
        self.assertIn("action: edit", oc)
        self.assertIn("action: shell", oc)


class ValidateConfig(unittest.TestCase):
    def test_repo_config_is_valid(self):
        proc = subprocess.run([sys.executable, "scripts/validate_config.py"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)


class Insights(unittest.TestCase):
    def test_summary_and_share(self):
        ins = load("ai_insights")
        ev = lambda **k: {"schema": "ai-usage-event/v1", "ts": "2026-12-01T10:00:00.000Z", "repo": "r", "dev": "abc", **k}
        events = [
            ev(tool="copilot-cli", event="session_start", session_id="s1"),
            ev(tool="copilot-cli", event="post_tool", session_id="s1", tool_name="bash"),
            ev(tool="copilot-cli", event="tool_failure", session_id="s1", tool_name="bash"),
            ev(tool="copilot-cli", event="blocked", session_id="s1", reason="Push forzado a la rama principal."),
            ev(tool="claude-code", event="prompt", session_id="s2"),
        ]
        s = ins.summarize(events)
        self.assertEqual(s["by_tool"]["copilot-cli"]["tool_failure_rate"], 0.5)
        self.assertEqual(s["by_tool"]["copilot-cli"]["blocked_actions"], 1)
        self.assertEqual(s["by_tool"]["claude-code"]["prompts"], 1)
        shared = ins.share_payload(events, ins.parse_since("30d"))
        dumped = json.dumps(shared)
        self.assertNotIn("s1", dumped)  # sin IDs de sesión
        self.assertEqual(shared["dev"], "abc")

    def test_load_events_filters_by_date(self):
        ins = load("ai_insights")
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "events-2026-01.jsonl"
            p.write_text(json.dumps({"ts": "2020-01-01T00:00:00.000Z", "tool": "x", "event": "prompt"}) + "\nbasura\n")
            self.assertEqual(ins.load_events(pathlib.Path(d), ins.parse_since("7d")), [])


if __name__ == "__main__":
    unittest.main()
