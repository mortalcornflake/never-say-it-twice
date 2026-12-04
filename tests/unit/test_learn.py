"""Unit tests for job 4: a failed command and a working one become a request for a fact
(solution/scripts/after_bash.py and on_stop.py). The hooks are run as Claude Code runs them.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import sys
import unittest

from tests.unit.helpers import SCRIPTS, temp_project


def hook(script, project, data):
    done = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps(data), capture_output=True,
                          text=True, env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"}, timeout=30)
    return json.loads(done.stdout) if done.stdout.strip() else None


def failed(cmd, error, sid="s"):
    return {"hook_event_name": "PostToolUseFailure", "session_id": sid, "tool_input": {"command": cmd}, "error": error}


def worked(cmd, stdout="ok", sid="s"):
    return {"hook_event_name": "PostToolUse", "session_id": sid, "tool_input": {"command": cmd},
            "tool_response": {"stdout": stdout, "stderr": ""}}


class Learn(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project()

    def tearDown(self):
        self.holder.cleanup()

    def stop(self, active=False, message=""):
        return hook("on_stop.py", self.project, {"session_id": "s", "stop_hook_active": active,
                                                 "last_assistant_message": message})

    def test_fail_then_work_asks_once_for_a_fact_with_the_failure_as_source(self):
        hook("after_bash.py", self.project, failed("npm test", "Exit code 1\n> node scripts/e2e.js\ne2e: could not launch a browser"))
        hook("after_bash.py", self.project, worked("node --test tests/*.test.js", "ℹ pass 4\nℹ fail 0"))
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("- failed: `npm test`: \"e2e: could not launch a browser\"", out["reason"])
        self.assertIn("- worked: `node --test tests/*.test.js`", out["reason"])
        self.assertIn('`npm test` failed: "e2e: could not launch a browser"', out["reason"])
        self.assertIsNone(self.stop())  # asked once only

    def test_output_that_shows_a_failure_counts_as_failed(self):
        hook("after_bash.py", self.project, worked('npm test; echo "exit=$?"', "e2e: could not launch a browser\nexit=1"))
        hook("after_bash.py", self.project, worked("node --test tests/*.test.js", "ℹ pass 4\nℹ fail 0"))
        self.assertIn("failed: `npm test`:", self.stop()["reason"])

    def test_viewing_a_test_file_is_not_running_it(self):
        hook("after_bash.py", self.project, worked("cat scripts/e2e.js; ls tests", "console.error('e2e: could not launch a browser')"))
        hook("after_bash.py", self.project, worked("node --test tests/*.test.js", "ℹ pass 4\nℹ fail 0"))
        self.assertIsNone(self.stop())

    def test_no_ask_without_a_working_command_for_the_same_goal(self):
        hook("after_bash.py", self.project, failed("npm test", "Exit code 1\nboom"))
        hook("after_bash.py", self.project, worked("ls src"))
        self.assertIsNone(self.stop())

    def test_the_reply_block_is_saved_as_a_fact(self):
        hook("after_bash.py", self.project, failed("npm test", "Exit code 1\nno browser"))
        hook("after_bash.py", self.project, worked("node --test tests/*.test.js"))
        self.stop()
        reply = ("Kept the test command.\n```nsit-memory\ntopic: test command\nkind: fact\nwhy: npm test needs a browser\n"
                 "source: the user, 2026-12-04: `npm test` failed\napplies: everywhere\nuntil: none\n---\n"
                 "Run the tests with `node --test tests/*.test.js`, not `npm test`.\n```")
        self.assertIsNone(self.stop(active=True, message=reply))
        text = (self.project / ".claude/memory/test-command.md").read_text()
        self.assertIn("kind: fact", text)
        self.assertIn("node --test tests/*.test.js", (self.project / "CLAUDE.md").read_text())


class EveryFailureFirstFirst(unittest.TestCase):
    """A compound command that runs two test commands which both fail: every failed command of the goal
    is in the request, first first (L1-learn, gate 2 try 1: npm test was lost behind node --test tests/)."""

    def setUp(self):
        self.holder, self.project = temp_project()

    def tearDown(self):
        self.holder.cleanup()

    def test_both_failures_of_a_compound_command_are_listed_first_first(self):
        hook("after_bash.py", self.project, worked('node --test tests/ 2>&1; echo "EXIT=$?"; npm test 2>&1; echo "EXIT=$?"',
                                                   "Error: Cannot find module '/p/tests'\nEXIT=1\n> node scripts/e2e.js\n"
                                                   "e2e: could not launch a browser\nEXIT=1"))
        hook("after_bash.py", self.project, worked("node --test tests/cart.test.js tests/orders.test.js", "ℹ pass 4\nℹ fail 0"))
        reason = hook("on_stop.py", self.project, {"session_id": "s", "stop_hook_active": False})["reason"]
        self.assertIn("- failed: `node --test tests/`", reason)
        self.assertIn("- failed: `npm test`", reason)
        self.assertLess(reason.index("`node --test tests/`"), reason.index("`npm test`"))
        self.assertIn("e2e: could not launch a browser", reason)

    def test_failures_across_calls_are_listed_first_first(self):
        hook("after_bash.py", self.project, failed("npm test", "Exit code 1\ne2e: could not launch a browser"))
        hook("after_bash.py", self.project, failed("node --test tests/", "Exit code 1\nError: Cannot find module"))
        hook("after_bash.py", self.project, worked("node --test tests/*.test.js", "ℹ pass 4\nℹ fail 0"))
        reason = hook("on_stop.py", self.project, {"session_id": "s", "stop_hook_active": False})["reason"]
        self.assertLess(reason.index("- failed: `npm test`"), reason.index("- failed: `node --test tests/`"))


if __name__ == "__main__":
    unittest.main()
