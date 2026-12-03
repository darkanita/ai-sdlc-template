"""Prueba de extremo a extremo de scripts/check_trace.py en un repo git temporal."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class CheckTrace(unittest.TestCase):
    def test_full_chain_except_pr(self):
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d)
            shutil.copytree(ROOT / "scripts", repo / "scripts")
            (repo / "docs" / "specs").mkdir(parents=True)
            (repo / "tests").mkdir()
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x", "PATH": os.environ["PATH"]}
            env.pop("CLAUDE_PROJECT_DIR", None)
            git = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, env=env)
            git("init", "-q", "-b", "main")
            (repo / "README.md").write_text("demo\n")
            git("add", "-A"); git("commit", "-qm", "init")
            git("update-ref", "refs/remotes/origin/main", "HEAD")
            git("checkout", "-qb", "feat/1-x")
            (repo / "docs" / "specs" / "0001-x.md").write_text("# 0001\n\n- **Issue**: #1\n")
            git("add", "-A"); git("commit", "-qm", "docs(spec): x", "-m", "AI-Assisted: copilot-cli")
            (repo / "tests" / "test_x.py").write_text("# prueba\n")
            git("add", "-A"); git("commit", "-qm", "test: x", "-m", "AI-Assisted: copilot-cli")
            hook = repo / "scripts" / "ai-hooks" / "hook.py"
            for event in ("session_start", "prompt", "post_tool", "session_end"):
                subprocess.run([sys.executable, str(hook), "--source", "copilot", "--event", event], cwd=d, env=env,
                               input=json.dumps({"sessionId": "sesion-1", "toolName": "bash", "toolArgs": {"command": "ls"}}),
                               capture_output=True, text=True, check=True)
            bin_dir = repo / "bin"  # PATH solo con git: sin gh, el eslabón del PR no se consulta
            bin_dir.mkdir()
            (bin_dir / "git").symlink_to(shutil.which("git"))
            env_no_gh = {**env, "PATH": str(bin_dir)}
            proc = subprocess.run([sys.executable, str(repo / "scripts" / "check_trace.py"), "--issue", "1"],
                                  cwd=d, env=env_no_gh, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("2/2 commit(s)", proc.stdout)
            self.assertIn("1 sesión(es)", proc.stdout)
            self.assertIn("docs/specs/0001-x.md", proc.stdout)


if __name__ == "__main__":
    unittest.main()
