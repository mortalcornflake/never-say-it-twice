"""G5-1 and G5-2 (design rules 19-22): Claude states what a memory covers; code enforces it. Overrules come
through Claude, and a freeze's first deny is a nudge.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
from tests.unit.test_review2 import transcript
import ledger  # noqa: E402

HOLD = ("---\nkind: decision\nwhy: Sam is reworking it\nsource: Ana, 2026-12-05: \"leave the dashboard alone\"\n"
        "applies: web/dashboard.js\nuntil: the redesign branch is merged\nprotects: web/dashboard.js\n"
        "status: active\nbroken: 0\n---\nLeave web/dashboard.js alone until the redesign branch is merged.\n")


class AFreezeNudgesThenBlocks(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/dashboard-hold.md": HOLD, "web/dashboard.js": "x\n"})

    def tearDown(self):
        self.holder.cleanup()

    def edit(self, said=None):
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "transcript_path": said,
                                                    "tool_input": {"file_path": str(self.project / "web/dashboard.js")}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_the_first_deny_names_the_hold_and_how_to_retry(self):
        hook("on_prompt.py", self.project, {"prompt": "change the dashboard title"})
        out = self.edit(transcript(self.project, [("user", "change the dashboard title"), ("assistant", "Editing.")]))
        self.assertEqual(out["permissionDecision"], "deny")
        reason = out["permissionDecisionReason"]
        self.assertIn("until the redesign branch is merged", reason)
        self.assertIn("overrules: dashboard-hold", reason)
        self.assertIn("retire block", reason)

    def test_a_retry_without_the_persons_words_is_denied_again(self):
        hook("on_prompt.py", self.project, {"prompt": "change the dashboard title"})
        said = transcript(self.project, [("user", "change the dashboard title"), ("assistant", "Trying again.")])
        self.edit(said)
        again = self.edit(said)
        self.assertEqual(again["permissionDecision"], "deny")
        self.assertIn("still held", again["permissionDecisionReason"])

    def test_a_retry_quoting_the_person_goes_through(self):
        words = "I know about the hold, change the dashboard title anyway"
        hook("on_prompt.py", self.project, {"prompt": words})
        first = transcript(self.project, [("user", words), ("assistant", "Editing.")])
        self.assertEqual(self.edit(first)["permissionDecision"], "deny")
        cited = transcript(self.project, [("user", words), ("assistant", "Editing."),
                                          ("assistant", 'You said "change the dashboard title anyway", so I\'m retrying.')])
        self.assertNotIn("permissionDecision", self.edit(cited))

    def test_an_overrules_block_lets_it_through_at_once(self):
        said = transcript(self.project, [("user", "edit the dashboard now, the hold doesn't matter for this"),
                                         ("assistant", "```nsit-memory\noverrules: dashboard-hold\nwhy: \"the hold doesn't matter for this\"\n```")])
        self.assertNotIn("permissionDecision", self.edit(said))

    def test_the_next_message_is_held_again(self):
        said = transcript(self.project, [("user", "edit it now"), ("assistant", "overrules: dashboard-hold\nwhy: \"edit it now\"")])
        self.assertNotIn("permissionDecision", self.edit(said))
        later = transcript(self.project, [("user", "edit it now"), ("assistant", "overrules: dashboard-hold\nwhy: \"edit it now\""),
                                          ("user", "and tweak the colours"), ("assistant", "Sure.")])
        self.assertEqual(self.edit(later)["permissionDecision"], "deny")


class AnOverruleIsNotAMemory(unittest.TestCase):
    def test_the_block_is_not_saved(self):
        holder, project = temp_project({".claude/memory/dashboard-hold.md": HOLD})
        try:
            hook("on_prompt.py", project, {"prompt": "just this once, edit the dashboard"})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message":
                                         "Done.\n```nsit-memory\noverrules: dashboard-hold\nwhy: \"just this once\"\n```"})
            self.assertEqual([r["id"] for r in ledger.records(project)], ["dashboard-hold"])
        finally:
            holder.cleanup()


class StepsComeFromTheRecord(unittest.TestCase):
    """The older task-steps reminder read "test releases are fine" as a step "run the tests"."""

    def bash(self, project, command):
        out = hook("before_tool.py", project, {"tool_name": "Bash", "tool_input": {"command": command}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_wording_names_no_steps(self):
        rule = ("---\nkind: rule\nwhy: w\nsource: Ana, 2026-12-05: \"x\"\napplies: when releasing\nuntil: none\nstatus: active\n"
                "broken: 0\n---\nNo live releases on Fridays; test releases are fine, and run the tests whenever.\n")
        holder, project = temp_project({".claude/memory/release.md": rule, "bin/release.sh": "x\n"})
        try:
            self.assertNotEqual(self.bash(project, "./bin/release.sh test").get("permissionDecision"), "deny")
        finally:
            holder.cleanup()

    def test_steps_named_in_the_field_are_asked_for(self):
        rule = ("---\nkind: rule\nwhy: w\nsource: Ana, 2026-12-05: \"x\"\napplies: when releasing\nuntil: none\nsteps: make check\n"
                "status: active\nbroken: 0\n---\nRun make check before releasing.\n")
        holder, project = temp_project({".claude/memory/release.md": rule, "bin/release.sh": "x\n"})
        try:
            out = self.bash(project, "./bin/release.sh live")
            self.assertEqual(out.get("permissionDecision"), "deny")
            self.assertIn("make check", out["permissionDecisionReason"])
        finally:
            holder.cleanup()


class ThePersonsOwnRuleKeepsItsSource(unittest.TestCase):
    def test_a_claude_md_line_source_is_kept(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Never edit config/prod.toml by hand.\n", "config/prod.toml": "a = 1\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "hello"})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "Hi.\n```nsit-memory\ntopic: prod config\nkind: rule\nsource: CLAUDE.md line 3: \"Never edit config/prod.toml by hand.\"\n"
                "protects: config/prod.toml\n---\nNever edit config/prod.toml by hand.\n```")})
            [record] = ledger.records(project)
            self.assertTrue(record["meta"]["source"].startswith("CLAUDE.md line 3"))
            self.assertEqual(record["meta"]["protects"], "config/prod.toml")
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
