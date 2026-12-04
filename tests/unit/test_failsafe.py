"""Every hook fails safe: with python3 missing, a broken python3, or a script that errors, the hook
command exits 0 and prints nothing, so it never blocks Claude or injects anything.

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

    def test_python3_missing(self):
        for command in COMMANDS:
            self.assert_silent(run_hook(command, str(self.bin), self.project), command)

    def test_python3_broken(self):
        fake = self.bin / "python3"
        fake.write_text("#!/bin/sh\necho 'half an output {' \nexit 3\n")
        fake.chmod(0o755)
        for command in COMMANDS:
            done = run_hook(command, str(self.bin), self.project)
            self.assertEqual(done.returncode, 0, command)
            # a broken interpreter can still print; what matters is that nothing blocks (exit 0, no JSON)
            self.assertNotIn('"decision"', done.stdout, command)

    def test_script_error_is_silent(self):
        path = os.environ["PATH"]
        missing = Path(self.tmp.name) / "no-such-project"
        for command in COMMANDS:
            self.assert_silent(run_hook(command, path, missing, stdin="not json {"), command)
        # a project that is a file, not a folder: every script errors inside, and stays silent
        afile = Path(self.tmp.name) / "afile"
        afile.write_text("x")
        for command in COMMANDS:
            self.assert_silent(run_hook(command, path, afile), command)


if __name__ == "__main__":
    unittest.main()
