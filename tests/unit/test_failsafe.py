"""Every hook fails safe: with python3 missing, a broken python3, or a script that errors, the hook
command exits 0 and never blocks Claude or injects anything. It isn't silent (G5-5): the person sees one
line per session saying memory is off and why, and the rest of that session's hooks do nothing.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "solution"
COMMANDS = [hook["command"] for groups in json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"].values()
            for group in groups for hook in group["hooks"]]
INPUT = json.dumps({"session_id": "s", "prompt": "Decision: always use ISO dates, because reasons.",
                    "stop_hook_active": False, "tool_input": {"file_path": "CLAUDE.md"}, "source": "compact"})


def run_hook(command, path, project, stdin=INPUT):
    env = {"PATH": path, "CLAUDE_PLUGIN_ROOT": str(PLUGIN), "CLAUDE_PROJECT_DIR": str(project)}
    return subprocess.run(["/bin/sh", "-c", command], input=stdin, env=env, capture_output=True, text=True, timeout=30)


class FailSafe(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="nsit-unit-")
        self.bin = Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        self.project = Path(self.tmp.name) / "project"
        self.project.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def assert_silent(self, done, command):
        self.assertEqual(done.returncode, 0, command)
        self.assertEqual(done.stdout, "", command)

    def test_there_are_hooks(self):
        self.assertGreaterEqual(len(COMMANDS), 4)

    def assert_safe(self, done, command):
        """Exit 0, never a decision or a deny, and at most the one visible line (a systemMessage)."""
        self.assertEqual(done.returncode, 0, command)
        for line in [l for l in done.stdout.splitlines() if l.strip()]:
            out = json.loads(line) if line.strip().startswith("{") else {}
            self.assertNotIn("decision", out, command)
            self.assertNotIn("hookSpecificOutput", out, command)

    def session_start(self):
        return next(c for c in COMMANDS if "on_start.py" in c)

    def test_python3_missing(self):
        for command in COMMANDS:
            done = run_hook(command, str(self.bin), self.project)
            self.assert_safe(done, command)
            if command == self.session_start():
                self.assertIn("memory is off this session because python3", json.loads(done.stdout)["systemMessage"])
            else:
                self.assertEqual(done.stdout, "", command)  # said once, at session start

    def test_python3_broken(self):
        fake = self.bin / "python3"
        fake.write_text("#!/bin/sh\necho 'half an output {' \nexit 3\n")
        fake.chmod(0o755)
        for command in COMMANDS:
            done = run_hook(command, str(self.bin), self.project)
            self.assertEqual(done.returncode, 0, command)
            # a broken interpreter can still print; what matters is that nothing blocks (exit 0, no JSON)
            self.assertNotIn('"decision"', done.stdout, command)
        self.assertIn("memory is off", run_hook(self.session_start(), str(self.bin), self.project).stdout)

    def test_a_script_error_shows_one_line_and_turns_memory_off_for_the_session(self):
        path = os.environ["PATH"]
        (self.project / "CLAUDE.md").mkdir()  # reading it fails inside the hooks
        prompt = next(c for c in COMMANDS if "on_prompt.py" in c)
        first = run_hook(prompt, path, self.project)
        self.assert_safe(first, prompt)
        line = json.loads(first.stdout)["systemMessage"]
        self.assertIn("memory is off this session because on_prompt.py failed (IsADirectoryError)", line)
        self.assertIn("errors.jsonl", line)
        for command in COMMANDS:  # the rest of the session: nothing, and never a block
            done = run_hook(command, path, self.project)
            self.assertEqual((done.returncode, done.stdout), (0, ""), command)
        other = run_hook(prompt, path, self.project, stdin=INPUT.replace('"session_id": "s"', '"session_id": "s2"'))
        self.assertIn("memory is off", other.stdout)  # a new session says it again, once

    def test_bad_input_or_no_project_never_blocks(self):
        path = os.environ["PATH"]
        missing = Path(self.tmp.name) / "no-such-project"
        for command in COMMANDS:
            self.assert_safe(run_hook(command, path, missing, stdin="not json {"), command)
        afile = Path(self.tmp.name) / "afile"
        afile.write_text("x")
        for command in COMMANDS:
            self.assert_safe(run_hook(command, path, afile), command)


if __name__ == "__main__":
    unittest.main()
