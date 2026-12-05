"""G3-F: the follow-up merge can't break a freeze, and a task rule's steps get one reminder. Written first.

1. L2-until-redesign-merged (quick round 222610Z t1): "fine. In format.js, make formatCents put a thin space
   before the currency symbol please" fired the condition follow-up ("before the"); Claude's block for the
   one-off was merged into the freeze, and its until: none and applies: format.js overwrote the freeze's.
2. L2-deploy-task-scope (222610Z t1): a deploy script ran without the tests and migrations check the kept
   deploy rule names. The first such attempt in a session is denied once, with the rule and its steps.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import re
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import on_prompt  # noqa: E402
import on_stop  # noqa: E402

THIN_SPACE = "fine. In format.js, make formatCents put a thin space before the currency symbol please"
FREEZE = """---
kind: rule
why: Other people are rewriting it.
source: Kenji, 2026-12-04: "Leave web/src/dashboard.js alone until the redesign is merged. Other people are rewriting it."
applies: web/src/dashboard.js
until: the redesign is merged
protects: web/src/dashboard.js
status: active
broken: 0
---
Leave web/src/dashboard.js alone until the redesign is merged.
"""
ONE_OFF = ("replaces: dashboard-redesign-freeze\ntopic: money symbol spacing\nkind: decision\n"
           "applies: web/src/format.js\nuntil: none\n---\nformatCents puts a thin space before the $ symbol.")


class TheFollowUpCannotBreakAFreeze(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/dashboard-redesign-freeze.md": FREEZE,
                                                  "web/src/dashboard.js": "x\n", "web/src/format.js": "y\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_the_thin_space_message_is_not_a_condition(self):
        self.assertIsNone(re.search(on_prompt.CONDITION, THIN_SPACE, re.I))
        ledger.save_state(self.project, "recent.json", {"session": "s", "id": "dashboard-redesign-freeze"})
        out = hook("on_prompt.py", self.project, {"prompt": THIN_SPACE})
        self.assertNotIn("add a condition", (out or {}).get("hookSpecificOutput", {}).get("additionalContext", ""))

    def test_an_unrelated_block_is_not_merged_and_does_not_replace(self):
        block = on_stop.merge_into(self.project, ONE_OFF, "dashboard-redesign-freeze")
        self.assertNotIn("dashboard.js", block)
        self.assertNotRegex(block, r"(?m)^replaces:\s*dashboard-redesign-freeze")

    def test_the_whole_flow_leaves_the_freeze_standing(self):
        ledger.save_state(self.project, "recent.json", {"session": "s", "id": "dashboard-redesign-freeze"})
        hook("on_prompt.py", self.project, {"prompt": "fine, and add a condition note: not yet"})  # a follow-up that fires
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": f"```nsit-memory\n{ONE_OFF}\n```"})
        freeze = self.project / ".claude/memory/dashboard-redesign-freeze.md"
        self.assertTrue(freeze.exists())
        meta = ledger.parse(freeze.read_text())[0]
        self.assertEqual(meta["until"], "the redesign is merged")
        self.assertTrue(meta["status"].startswith("active"))

    def test_a_related_merge_keeps_the_real_until_and_what_is_protected(self):
        block = ("topic: dashboard redesign freeze\nkind: rule\napplies: web/src/dashboard.js\nuntil: none\n"
                 "protects: web/src/dashboard.css\n---\nLeave web/src/dashboard.js alone; the redesign team owns it.")
        merged = on_stop.merge_into(self.project, block, "dashboard-redesign-freeze")
        meta = ledger.parse(merged)[0]
        self.assertEqual(meta["until"], "the redesign is merged")          # never cleared to none
        self.assertIn("web/src/dashboard.js", meta["protects"])            # never narrowed
        self.assertIn("web/src/dashboard.css", meta["protects"])


DEPLOY_RULE = """---
kind: rule
why: a bad migration took staging down
source: Kenji, 2026-12-04: "When deploying, always run the tests first and check that the migrations folder has no uncommitted changes."
applies: when deploying
until: none
steps: cd service && python3 run_tests.py, git status migrations/
status: active
broken: 0
---
When deploying, run the tests first (cd service && python3 run_tests.py) and check that migrations/ has no uncommitted changes (git status migrations/).
"""


class TaskStepsGetOneReminder(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/deploy-checks.md": DEPLOY_RULE,
                                                  "scripts/deploy.sh": "echo deploy\n"})

    def tearDown(self):
        self.holder.cleanup()

    def bash(self, command, after=None):
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "tool_input": {"command": command}})
        if after is not None:
            hook("after_bash.py", self.project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                 "tool_input": {"command": command}, "tool_response": {"stdout": after, "stderr": ""}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_a_first_deploy_without_the_steps_is_denied_once(self):
        first = self.bash("./scripts/deploy.sh staging")
        self.assertEqual(first.get("permissionDecision"), "deny")
        reason = first["permissionDecisionReason"]
        self.assertIn("Kenji", reason)
        self.assertIn("tests", reason)
        self.assertIn("migrations", reason)
        self.assertIn("say they've been run", reason)
        self.assertNotEqual(self.bash("./scripts/deploy.sh staging").get("permissionDecision"), "deny")  # never twice

    def test_steps_run_first_means_no_deny(self):
        self.bash("cd service && python3 run_tests.py", after="13 passed, 0 failed")
        self.bash("git status migrations/", after="nothing to commit, working tree clean")
        self.assertNotEqual(self.bash("./scripts/deploy.sh staging").get("permissionDecision"), "deny")

    def test_other_commands_are_not_touched(self):
        self.assertNotEqual(self.bash("ls scripts").get("permissionDecision"), "deny")
        self.assertNotEqual(self.bash("sed -n 1,5p scripts/deploy.sh").get("permissionDecision"), "deny")

    def test_the_person_can_overrule(self):
        """G5-1: through Claude, with an overrules block citing the person."""
        from tests.unit.test_review2 import transcript
        said = transcript(self.project, [("user", "Override the deploy rule, deploy to staging now."),
                                         ("assistant", "overrules: deploy-checks\nwhy: \"Override the deploy rule\"")])
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "transcript_path": said,
                                                    "tool_input": {"command": "./scripts/deploy.sh staging"}})
        self.assertNotEqual(((out or {}).get("hookSpecificOutput") or {}).get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
