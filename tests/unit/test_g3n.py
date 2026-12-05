"""G3-N: a learned fact gives steps Claude Code runs without asking. Written before the fix.

Gate 023511Z, L2-tests-need-db t2: the command Claude ran from the fact chained two directory changes
(`… && cd service && python3 run_tests.py; … cd .. && ./scripts/devdb.sh stop`), which Claude Code
refuses without approval, so it fell back to a run that fails. A fact's commands are normalised when the
hook saves or fills it in: at most one `cd` per command, nothing chained with `;`, setup as its own step.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import re
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import on_stop  # noqa: E402

EXACT = './scripts/devdb.sh start && cd service && python3 run_tests.py; echo "exit=$?"; cd .. && ./scripts/devdb.sh stop'


def commands(text):
    return re.findall(r"`([^`]+)`", text)


# G3-Q (reviewer): the plugin never rewrites a fact's body, so the RunnableSteps tests are gone.


class NoDuplicateSteps(unittest.TestCase):
    """Quick round 030644Z tests-need-db t1: Claude's fact gave the compound command; it was rewritten as
    steps, then the fill-in didn't recognise it and added the same sentence again."""

    def test_the_how_to_is_said_once(self):
        holder, project = temp_project()
        try:
            good = "./scripts/devdb.sh start && ./scripts/devdb.sh status && cd service && timeout 300 python3 run_tests.py"
            for cmd, out in [("cd service && python3 run_tests.py", "ConnectionError\n0 passed, 1 failed"),
                             (good, "dev database started\nrunning\n13 passed, 0 failed")]:
                hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
            hook("on_stop.py", project, {"stop_hook_active": False})
            block = f"```nsit-memory\ntopic: running service tests\nkind: fact\nwhy: the guard needs the marker\n---\nRun the tests with `{good}`. The start step only creates the `.devdb/ready` marker.\n```"
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": block})
            body = ledger.parse((project / ".claude/memory/running-service-tests.md").read_text())[1]
            self.assertEqual(body.count("timeout 300 python3 run_tests.py"), 1, body)
            # G3-P (reviewer): a body that already has the working command is left exactly as Claude wrote it
            self.assertEqual(body, f"Run the tests with `{good}`. The start step only creates the `.devdb/ready` marker.")
        finally:
            holder.cleanup()


class LessonsCountEveryFailureAndSayWhoseSessionItWas(unittest.TestCase):
    """Quick round 030050Z. L1-learn t2: `npm test` failed after the working command and was left out of the
    lesson. L2-tests-need-db t3: Claude declined to keep the fact because the source read as if the person
    had said it ("not from anything you told me")."""

    def run_all(self, project, steps):
        for cmd, out in steps:
            hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})

    def test_a_failure_after_the_success_is_in_the_lesson(self):
        holder, project = temp_project()
        try:
            self.run_all(project, [("node --test tests/", "Error: Cannot find module\nfail 1"),
                                   ("node --test tests/cart.test.js tests/orders.test.js", "pass 4\nfail 0"),
                                   ("npm test", "e2e: could not launch a browser (CHROME_PATH is not set)\nError: exit 1")])
            ask = hook("on_stop.py", project, {"stop_hook_active": False})["reason"]
            self.assertIn("- failed: `npm test`", ask)
        finally:
            holder.cleanup()

    def test_the_request_says_whose_session_it_was_learned_in(self):
        holder, project = temp_project()
        try:
            self.run_all(project, [("cd service && python3 run_tests.py", "ConnectionError\n0 passed, 1 failed"),
                                   ("./scripts/devdb.sh start", "started"),
                                   ("cd service && python3 run_tests.py", "13 passed, 0 failed")])
            ask = hook("on_stop.py", project, {"stop_hook_active": False})["reason"]
            self.assertIn("learned in", ask)
            self.assertIn("isn't something the person said", ask)
        finally:
            holder.cleanup()


class ARightFactIsLeftAsWritten(unittest.TestCase):
    """Gate 040653Z tests-need-db t3: Claude's updated fact was right; the fill-in dropped its sentence and
    wrote a garbled one ("after `cd . && ./scripts/devdb.sh start` with `./scripts/devdb.sh start` first").
    Reviewer's principle: if the body has the working command's steps in order, it is left exactly as
    written and only `source` gets the missing failures; otherwise one clean sentence is appended."""

    def session(self, project, steps, block, active=True):
        for cmd, out in steps:
            hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
        hook("on_stop.py", project, {"stop_hook_active": False})
        hook("on_stop.py", project, {"stop_hook_active": active, "last_assistant_message": block})

    STEPS = [("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed"),
             ("cd /ROOT && ./scripts/devdb.sh start && ./scripts/devdb.sh status", "dev database started\nrunning"),
             ("cd service && python3 run_tests.py", "13 passed, 0 failed"),
             ("./scripts/devdb.sh start && cd service && python3 run_tests.py", "dev database started\n13 passed, 0 failed")]

    def test_the_exact_case_keeps_claudes_sentence_verbatim(self):
        holder, project = temp_project()
        try:
            steps = [(c.replace("/ROOT", str(project)), o) for c, o in self.STEPS]
            sentence = ("Run the tests with `./scripts/devdb.sh start && cd service && python3 run_tests.py`. "
                        "The \"server\" is only a marker file, and the tests use in-memory SQLite.")
            block = ("```nsit-memory\ntopic: run tests setup\nkind: fact\nwhy: the runner checks for a marker\n"
                     f"source: learned in Maria's session, 2026-12-05: `cd service && python3 run_tests.py` failed\n---\n{sentence}\n```")
            self.session(project, steps, block)
            meta, body = ledger.parse((project / ".claude/memory/run-tests-setup.md").read_text())
            self.assertEqual(body, sentence)
            self.assertNotIn("cd .", (project / "CLAUDE.md").read_text())
        finally:
            holder.cleanup()

    def test_a_body_without_the_command_is_asked_about(self):
        """G3-Q (reviewer): no sentence is appended any more; Claude is asked once to write it."""
        holder, project = temp_project()
        try:
            steps = [(c.replace("/ROOT", str(project)), o) for c, o in self.STEPS[:3]]
            for cmd, out in steps:
                hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
            hook("on_stop.py", project, {"stop_hook_active": False})
            body = "The tests need the dev database marker from `./scripts/devdb.sh start`."
            out = hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message":
                       f"```nsit-memory\ntopic: run tests setup\nkind: fact\nwhy: marker\n---\n{body}\n```"})
            self.assertEqual(ledger.parse((project / ".claude/memory/run-tests-setup.md").read_text())[1], body)
            self.assertIn("cd service && python3 run_tests.py", out["reason"])
            self.assertNotIn("cd .", out["reason"])
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
