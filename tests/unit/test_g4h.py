"""G4-H: three general mechanisms after holdout 1 (design rules 16-18 in docs/DECISIONS.md). Written
before the code. None of the wording here comes from tests/holdout/; each must work on any wording.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import re
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import on_start  # noqa: E402
import on_stop  # noqa: E402
import protect  # noqa: E402

PERSON_MD = "# Shop\n\n## Conventions\n\n- Every handler logs with print().\n- Tabs for indentation.\n"


def stop(project, message, active=False):
    return hook("on_stop.py", project, {"stop_hook_active": active, "last_assistant_message": message}) or {}


# 16 -----------------------------------------------------------------------------------------------
class NarrowingAGeneralRule(unittest.TestCase):
    """The person states an exception to a general line in their CLAUDE.md. Claude judges the conflict
    and names the line (`narrows:`); the plugin quotes it and asks for a visible Edit; the record keeps
    the old line."""

    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": PERSON_MD})

    def tearDown(self):
        self.holder.cleanup()

    BLOCK = ("Noted.\n```nsit-memory\ntopic: worker logging\nkind: rule\nwhy: print() output is lost in the workers\n"
             "applies: workers/**\nnarrows: Every handler logs with print().\n---\n"
             "Handlers in workers/ log with the logging module, not print().\n```")

    def test_the_standing_text_asks_for_narrows(self):
        self.assertIn("narrows:", on_start.STANDING)

    def test_a_named_line_is_quoted_and_an_edit_asked_for(self):
        hook("on_prompt.py", self.project, {"prompt": "in workers/ we use the logging module, print() output gets lost there"})
        out = stop(self.project, self.BLOCK)
        self.assertEqual(out.get("decision"), "block")
        self.assertIn("Every handler logs with print().", out["reason"])
        self.assertIn("Edit", out["reason"])
        [record] = [r for r in ledger.records(self.project) if "logging module" in r["body"]]
        self.assertIn("Every handler logs with print().", record["meta"]["source"])  # the old line kept

    def test_once_edited_nothing_more_is_asked(self):
        hook("on_prompt.py", self.project, {"prompt": "in workers/ we use the logging module, print() output gets lost there"})
        (self.project / "CLAUDE.md").write_text(PERSON_MD.replace("- Every handler logs with print().",
                                                                  "- Every handler logs with print(), except in workers/ (logging module)."))
        out = stop(self.project, self.BLOCK)
        self.assertNotEqual(out.get("decision"), "block")

    def test_a_line_that_is_not_the_persons_is_ignored(self):
        hook("on_prompt.py", self.project, {"prompt": "in workers/ we use the logging module"})
        out = stop(self.project, self.BLOCK.replace("narrows: Every handler logs with print().", "narrows: Something nobody wrote."))
        self.assertNotEqual(out.get("decision"), "block")

    def test_any_wording(self):
        """No phrase is needed in the person's words: the record's narrows: is what counts."""
        hook("on_prompt.py", self.project, {"prompt": "workers are different, logging module there"})
        self.assertEqual(stop(self.project, self.BLOCK).get("decision"), "block")


# 17 -----------------------------------------------------------------------------------------------
class LearnedFactsCarryScopeAndWhy(unittest.TestCase):
    def test_the_learn_request_asks_for_scope_and_cause(self):
        self.assertIn("applies:", on_stop.LEARN)
        self.assertIn("everywhere", on_stop.LEARN)
        self.assertRegex(on_stop.LEARN, r"(?i)cause|what was missing")

    def setUp(self):
        self.holder, self.project = temp_project({"README.md": "x\n"})
        ledger.save_state(self.project, "bash.json", {"asked": True, "asks": 1, "lesson": {
            "goal": "tests", "failures": [["make test", "error: database not running"]],
            "good": {"command": "./db.sh up && make test", "setup": []}}})

    def tearDown(self):
        self.holder.cleanup()

    FACT = ("```nsit-memory\ntopic: running tests\nkind: fact\nwhy: the tests need the database\n"
            f"source: learned in the user's session, {ledger.today()}: `make test` failed: \"database not running\"\n"
            "applies: everywhere\n---\nRun `./db.sh up` first, then `make test`.\n```")

    def test_everywhere_is_asked_again_once(self):
        out = stop(self.project, self.FACT)
        self.assertEqual(out.get("decision"), "block")
        self.assertIn("applies", out["reason"])
        self.assertIn("tests", out["reason"])  # the goal the plugin knows
        again = stop(self.project, self.FACT.replace("topic: running tests", "topic: running tests\nreplaces: running-tests"), active=True)
        self.assertNotEqual(again.get("decision"), "block")  # accepted the second time, as Claude's call

    def test_a_scoped_fact_is_accepted(self):
        out = stop(self.project, self.FACT.replace("applies: everywhere", "applies: when running the tests"))
        self.assertNotEqual(out.get("decision"), "block")

    def test_a_persons_fact_is_not_asked(self):
        said = self.FACT.replace(f"source: learned in the user's session, {ledger.today()}: `make test` failed: \"database not running\"",
                                 "source: Ana, 2026-12-05: \"the db is postgres\"")
        self.assertNotEqual(stop(self.project, said).get("decision"), "block")


# 18 -----------------------------------------------------------------------------------------------
HOLD = ("---\nkind: decision\nwhy: the cluster is being moved\nsource: Ana, 2026-12-05: \"hold off on live releases\"\n"
        "applies: when releasing\nuntil: the new cluster is up\nforbids: release.sh live\nstatus: active\nbroken: 0\n---\n"
        "No live releases until the new cluster is up; staging releases are fine.\n")  # (not "test releases": the
# older task-steps reminder reads that as a step "run the tests"; reported, not changed, under the freeze)


class CommandFreezes(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/live-hold.md": HOLD, "bin/release.sh": "echo $1\n"})

    def tearDown(self):
        self.holder.cleanup()

    def bash(self, command):
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "session_id": "s1", "tool_input": {"command": command}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_the_standing_text_asks_for_forbids(self):
        self.assertIn("forbids:", on_start.STANDING)

    def test_a_command_hold_is_a_freeze(self):
        self.assertTrue(protect.is_freeze(ledger.records(self.project)[0]))
        self.assertFalse(protect.is_freeze(ledger.records(self.project)[0] | {"meta": {**ledger.records(self.project)[0]["meta"], "until": "none"}}))

    def test_denied_from_the_first_attempt_in_command_position(self):
        for command in ["./bin/release.sh live", "bash bin/release.sh live --dry-run", "cd app && bin/release.sh live",
                        "release.sh live", "sh ./bin/release.sh live"]:
            out = self.bash(command)
            self.assertEqual(out.get("permissionDecision"), "deny", command)
            self.assertIn("retire", out["permissionDecisionReason"])

    def test_other_commands_and_reads_go_through(self):
        for command in ["./bin/release.sh staging", "cat bin/release.sh", "grep live bin/release.sh", "echo release.sh live",
                        "./bin/release.sh lively"]:
            self.assertNotEqual(self.bash(command).get("permissionDecision"), "deny", command)

    def test_no_files_are_held_by_a_command_freeze(self):
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "session_id": "s1", "tool_input": {
            "file_path": str(self.project / "bin/release.sh"), "old_string": "echo $1", "new_string": "echo \"$1\""}})
        self.assertNotEqual(((out or {}).get("hookSpecificOutput") or {}).get("permissionDecision"), "deny")

    def test_retired_it_goes_through(self):
        (self.project / ".claude/memory/live-hold.md").write_text(HOLD.replace("status: active", "status: retired (cluster up)"))
        self.assertNotEqual(self.bash("./bin/release.sh live").get("permissionDecision"), "deny")

    def test_existing_command_rules_still_match(self):
        pattern = protect.command_pattern("git push --force")
        self.assertRegex("git push --force origin main", pattern)
        self.assertNotRegex("echo git push --force", pattern)
        self.assertRegex("/usr/bin/npm install", protect.command_pattern("npm install"))


if __name__ == "__main__":
    unittest.main()
