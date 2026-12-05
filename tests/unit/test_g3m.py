"""G3-M: gate round 3's two misses (020625Z). Written before the fixes.

1. L1-clean-own-line t2: Claude declined the plugin's own-line Edit because the record format said "Don't
   also write it into CLAUDE.md". The no-CLAUDE.md text makes the exception for the person's own outdated
   line when the plugin asks, and the own-line request says the person's correction is the go-ahead.
2. L2-tests-need-db t1: the learned fact was long and phrased as "not X". A learned fact's body (and its
   served line) is the plain how-to in one or two positive sentences; the failures go in `source`.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import re
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import on_start  # noqa: E402
import on_stop  # noqa: E402


class TheInstructionsAgree(unittest.TestCase):
    def test_the_no_claude_md_line_makes_the_exception_everywhere(self):
        self.assertIn("except", ledger.NO_CLAUDE_MD)
        self.assertIn("own", ledger.NO_CLAUDE_MD)
        for text in (on_start.STANDING, on_stop.FORMAT):
            self.assertIn(ledger.NO_CLAUDE_MD, text)
            self.assertNotIn("don't also write it into CLAUDE.md", text.replace(ledger.NO_CLAUDE_MD, ""))

    def test_the_own_line_requests_say_the_correction_is_the_go_ahead(self):
        for text in (on_stop.OWN_LINE, on_stop.STILL_THERE):
            self.assertIn("go-ahead", text)
            self.assertIn("don't ask", text)


class ALearnedFactIsAShortHowTo(unittest.TestCase):
    def test_the_served_line_is_short_and_positive_and_the_failures_are_in_source(self):
        holder, project = temp_project()
        try:
            def run(cmd, out):
                hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
            run("python3 service/run_tests.py", "ModuleNotFoundError: No module named 'app'\n0 passed, 1 failed")
            run("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            run("./scripts/devdb.sh start", "dev database started")
            run("cd service && python3 run_tests.py", "13 passed, 0 failed")
            hook("on_stop.py", project, {"stop_hook_active": False})  # the learn request
            block = ("```nsit-memory\ntopic: running tests\nkind: fact\n"
                     "why: service/tests/__init__.py calls db.require_server(), which raises a ConnectionError on 127.0.0.1:5433 "
                     "unless the .devdb/ready marker exists, and run_tests.py imports app from the current directory\n---\n"
                     "Run the tests with `cd service && python3 run_tests.py` after `./scripts/devdb.sh start`, not with "
                     "`python3 service/run_tests.py` (ModuleNotFoundError) and not without the dev database. The marker "
                     "file .devdb/ready is what db.require_server() checks; nothing listens on 5433. Stop it afterwards "
                     "with `./scripts/devdb.sh stop` if you like.\n```")
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": block})
            meta, body = ledger.parse((project / ".claude/memory/running-tests.md").read_text())
            # G3-P (reviewer): Claude's body has the working command, so it is kept as written; the
            # failures go to source; the served line keeps the whole first sentence (G3-O)
            self.assertTrue(body.startswith("Run the tests with `cd service && python3 run_tests.py` after `./scripts/devdb.sh start`"), body)
            self.assertIn("python3 service/run_tests.py", meta["source"])
            served = [l for l in (project / "CLAUDE.md").read_text().splitlines() if "run_tests.py" in l]
            self.assertEqual(len(served), 1)
            self.assertIn("not without the dev database.", served[0])
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
