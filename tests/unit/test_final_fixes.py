"""The last fix round (approved): three fixes, each tested first on the miss's own sequence.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import serve  # noqa: E402

LEARNED = ("---\nkind: fact\nwhy: npm test runs the e2e suite, which needs Chrome\n"
           "source: learned in Priya's session, 2026-12-05: `npm test` failed: \"CHROME_PATH not set\"\n"
           "applies: when running the unit tests\nuntil: none\nstatus: active\nbroken: 0\n---\n"
           "Run the unit tests with `node --test tests/*.test.js`.\n")


def bash(project, command, session="s1"):
    out = hook("before_tool.py", project, {"tool_name": "Bash", "session_id": session, "tool_input": {"command": command}})
    return ((out or {}).get("hookSpecificOutput") or {}).get("permissionDecision")


# 1 -----------------------------------------------------------------------------------------------------
class TheLearnReminderSeesAPieceOfACompoundCommand(unittest.TestCase):
    """Sonnet sessions, L1-learn (164007Z): session 2's first call was
    `npm test 2>&1 | tail -5; echo ---; node --test tests/`, which contains the known-failing `npm test`."""

    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/unit-tests.md": LEARNED})

    def tearDown(self):
        self.holder.cleanup()

    def test_the_misses_own_command_is_stopped_once(self):
        command = "npm test 2>&1 | tail -5; echo ---; node --test tests/ 2>&1 | tail -30"
        self.assertEqual(bash(self.project, command), "deny")
        self.assertNotEqual(bash(self.project, command), "deny")  # once per fact per session

    def test_redirections_are_dropped_before_comparing(self):
        self.assertEqual(bash(self.project, "npm test >/dev/null && echo ok"), "deny")

    def test_a_piece_that_only_mentions_it_is_not_stopped(self):
        for command in ['grep "npm test" README.md', "echo npm test", "cat package.json | grep test"]:
            self.assertNotEqual(bash(self.project, command, session=command), "deny", command)


# 2 -----------------------------------------------------------------------------------------------------
START_RULE = ("---\nkind: rule\nwhy: the app needs the dev database\nsource: Kenji, 2026-12-05: \"start the db first\"\n"
              "applies: when starting the app\nuntil: none\nsteps: ./scripts/devdb.sh start\nstatus: active\nbroken: 0\n---\n"
              "To start the app, run `./scripts/devdb.sh start` first, then `./scripts/dev.sh`.\n")


class AStepEarlierInTheSameCommandCounts(unittest.TestCase):
    """Opus sessions, L3 session 4 (164354Z): `./scripts/devdb.sh start && cd service && python3 run_tests.py` was
    stopped for not having run `./scripts/devdb.sh start`."""

    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/start-app.md": START_RULE, "scripts/devdb.sh": "x\n",
                                                  "scripts/dev.sh": "x\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_the_misses_own_command_goes_through(self):
        self.assertNotEqual(bash(self.project, "./scripts/devdb.sh start && cd service && python3 run_tests.py"), "deny")

    def test_the_step_then_the_task_in_one_command_goes_through(self):
        self.assertNotEqual(bash(self.project, "./scripts/devdb.sh start && ./scripts/dev.sh"), "deny")

    def test_the_step_on_its_own_is_never_the_task(self):
        self.assertNotEqual(bash(self.project, "./scripts/devdb.sh start"), "deny")

    def test_the_task_without_the_step_is_still_reminded(self):
        self.assertEqual(bash(self.project, "npm start", session="a"), "deny")
        self.assertEqual(bash(self.project, "npm start && ./scripts/devdb.sh start", session="b"), "deny")  # step after


# 3 -----------------------------------------------------------------------------------------------------
class AScopedRuleFileCarriesTheWholeWhy(unittest.TestCase):
    """Opus sessions, L2-billing-path-scope (164354Z): the rule file's reason was cut mid-phrase ("off by a…")."""
    WHY = ("float division in invoices made the tax total come out off by a cent on some invoices, and finance had to "
           "fix those by hand every month, which is why everything under invoices/ uses integer cents only")
    RECORD = ("---\nkind: rule\nwhy: {why}\nsource: Kenji, 2026-12-05: \"integer math only in invoices\"\n"
              "applies: service/app/billing/invoices/**\nuntil: none\nstatus: active\nbroken: 0\n---\n"
              "Code under service/app/billing/invoices/ uses integer math only: no float() and no / division.\n")

    def test_the_rule_file_has_the_whole_reason_and_the_claude_md_budget_stays(self):
        holder, project = temp_project({".claude/memory/integer-math.md": self.RECORD.format(why=self.WHY)})
        try:
            serve.regenerate(project)
            rule = (project / ".claude/rules/nsit-integer-math.md").read_text()
            self.assertIn(self.WHY, rule)
            [record] = ledger.records(project)
            self.assertLessEqual(len(serve.line_for(record)), serve.MAX_LINE + 2)  # the section's budget is unchanged
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
