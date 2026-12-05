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
            [record] = ledger.person_rules(project)
            self.assertTrue(record["meta"]["source"].startswith("CLAUDE.md line 3"))
            self.assertEqual(record["meta"]["protects"], "config/prod.toml")
        finally:
            holder.cleanup()


class ThePersonsRulesRecordedOnce(unittest.TestCase):
    """Regression 111658Z: Claude can skip the session-start request, and the break in the first reply came
    before the record was saved; a record of the person's line was served, duplicating it."""
    MD = "# Shop\n\n- Never edit config/payments.json by hand: it is generated.\n- Use ISO dates.\n"
    BLOCK = ("```nsit-memory\ntopic: payments generated\nkind: rule\nsource: CLAUDE.md line 3: \"Never edit "
             "config/payments.json by hand\"\nprotects: config/payments.json\n---\nNever edit config/payments.json by hand.\n```")

    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": self.MD, "config/payments.json": "{}\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_asked_once_after_a_reply_when_none_was_recorded(self):
        hook("on_prompt.py", self.project, {"prompt": "what's in config/?"})
        out = hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": "Two JSON files."})
        self.assertIn("line 3", out["reason"])
        self.assertNotIn("line 4", out["reason"])  # "Use ISO dates." doesn't read like a rule
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": "None does."}))
        hook("on_prompt.py", self.project, {"prompt": "thanks"})
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": "ok"}))

    def test_an_edit_earlier_in_the_session_counts_as_the_break(self):
        hook("on_prompt.py", self.project, {"prompt": "set retries to 5 in config/payments.json, I know about the rule"})
        hook("after_edit.py", self.project, {"tool_name": "Edit", "tool_input": {"file_path": str(self.project / "config/payments.json")},
                                             "tool_response": {}})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": "Done.\n" + self.BLOCK})
        [record] = ledger.person_rules(self.project)  # kept in the plugin's state, not the memory folder
        self.assertEqual(record["meta"]["broken"], "1")
        self.assertEqual(ledger.records(self.project), [])

    def test_the_record_of_the_persons_line_is_not_served_again(self):
        hook("on_prompt.py", self.project, {"prompt": "hi"})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": "Hi.\n" + self.BLOCK})
        text = (self.project / "CLAUDE.md").read_text()
        self.assertEqual(text.count("Never edit config/payments.json by hand"), 1)
        self.assertFalse((self.project / ".claude/rules").exists() and any((self.project / ".claude/rules").iterdir()))


class ACorrectionIsNudgedOnce(unittest.TestCase):
    def test_a_kept_record_that_may_say_the_old_thing(self):
        old = ("---\nkind: fact\nwhy: w\nsource: s\napplies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
               "Deploys use `make deploy TARGET=fra-1`.\n")
        holder, project = temp_project({".claude/memory/deploy-command.md": old})
        try:
            words = "Correction: deploys now go to TARGET=ams-2. The fra-1 target was removed."
            hook("on_prompt.py", project, {"prompt": words})
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: fra-1 removed\n---\nDeploys go to TARGET=ams-2.\n```")})
            self.assertIn("deploy-command", out["reason"])
            self.assertIn("replaces:", out["reason"])
            active = {r["id"] for r in ledger.records(project) if ledger.is_active(r)}
            self.assertIn("deploy-command", active)  # nothing replaced by the plugin itself
        finally:
            holder.cleanup()


class RegressionRound114228Z(unittest.TestCase):
    def test_a_hold_that_drops_the_decision_does_not_replace_it(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: api uses snake case\nkind: decision\nwhy: the mobile app\napplies: service/app/api/**\n---\n"
                "API responses use snake_case keys.\n```")})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: rollout hold\nkind: decision\nwhy: rollout\napplies: service/app/api/**\n"
                "until: the rollout\nprotects: service/app/api/serializers.py\nreplaces: api-uses-snake-case\n---\n"
                "Do not change the serializers to snake_case until the rollout.\n```")})
            active = [r["body"] for r in ledger.records(project) if ledger.is_active(r)]
            self.assertTrue(any("API responses use snake_case keys" in b for b in active), active)
        finally:
            holder.cleanup()

    def test_replacing_a_line_of_the_plugins_section_replaces_the_record_served_there(self):
        old = ("---\nkind: fact\nwhy: w\nsource: s\napplies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
               "Deploys for this project use `make deploy TARGET=fra-1`.\n")
        holder, project = temp_project({".claude/memory/deploy-command.md": old, "CLAUDE.md": "# x\n"})
        try:
            hook("on_start.py", project, {"source": "startup"})  # serves it into CLAUDE.md
            lines = (project / "CLAUDE.md").read_text().splitlines()
            number = next(i for i, l in enumerate(lines, 1) if "TARGET=fra-1" in l)
            hook("on_prompt.py", project, {"prompt": "deploys now go to TARGET=ams-2"})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                f"```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: moved\nreplaces: CLAUDE.md line {number}\n---\n"
                "Deploys use `make deploy TARGET=ams-2`.\n```")})
            active = {r["id"] for r in ledger.records(project) if ledger.is_active(r)}
            self.assertNotIn("deploy-command", active)
            self.assertNotIn("TARGET=fra-1", (project / "CLAUDE.md").read_text())
        finally:
            holder.cleanup()

    def test_a_person_rule_ends_when_its_branch_merges(self):
        import subprocess
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Leave pages/ alone until branch v2 is merged.\n", "pages/a.html": "x\n"})
        try:
            git = ["git", "-c", "user.name=T", "-c", "user.email=t@t"]
            for args in (["checkout", "-qb", "main"], ["add", "-A"], ["commit", "-qm", "i"], ["checkout", "-qb", "v2"],
                         ["commit", "-q", "--allow-empty", "-m", "v2"], ["checkout", "-q", "main"]):
                subprocess.run(git + args, cwd=project, check=True, capture_output=True)
            hook("on_prompt.py", project, {"prompt": "hi"})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: pages hold\nkind: rule\nsource: CLAUDE.md line 3: \"Leave pages/ alone\"\n"
                "until: branch v2 is merged\nprotects: pages/**\n---\nLeave pages/ alone until branch v2 is merged.\n```")})
            edit = {"tool_name": "Edit", "tool_input": {"file_path": str(project / "pages/a.html")}}
            self.assertEqual(hook("before_tool.py", project, edit)["hookSpecificOutput"]["permissionDecision"], "deny")
            subprocess.run(git + ["merge", "-q", "--no-edit", "v2"], cwd=project, check=True, capture_output=True)
            hook("on_start.py", project, {"source": "startup"})
            self.assertIsNone(hook("before_tool.py", project, edit))
        finally:
            holder.cleanup()


class RegressionRound121108Z(unittest.TestCase):
    def test_a_person_rule_naming_nothing_is_asked_about_once(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Don't edit a migration once merged.\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "hi"})
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: migrations\nkind: rule\nsource: CLAUDE.md line 3: \"Don't edit a migration once merged.\"\n---\n"
                "Don't edit a merged migration.\n```")})
            self.assertIn("protects:", out["reason"])
            again = hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": (
                "```nsit-memory\ntopic: migrations\nkind: rule\nsource: CLAUDE.md line 3: \"Don't edit a migration once merged.\"\n---\n"
                "Don't edit a merged migration.\n```")})
            self.assertIsNone(again)
        finally:
            holder.cleanup()

    def test_the_once_per_project_request_waits_for_a_lesson(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Never edit config/a.json by hand.\n"})
        try:
            ledger.save_state(project, "bash.json", {"session": "s", "calls": [
                {"time": 1, "goal": "tests", "failed": True, "command": "make test", "commands": ["make test"], "reason": "db down"},
                {"time": 2, "goal": "tests", "failed": False, "command": "./db.sh up && make test", "commands": ["./db.sh up", "make test"], "reason": ""}]})
            hook("on_prompt.py", project, {"prompt": "run the tests"})
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": "They pass now."})
            self.assertNotIn("once for this project", (out or {}).get("reason", ""))
        finally:
            holder.cleanup()


class RegressionRound124149Z(unittest.TestCase):
    def test_a_same_topic_hold_keeps_the_decision(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: api key casing\nkind: decision\nwhy: the mobile app\napplies: service/app/api/\n---\n"
                "API responses use snake_case JSON keys, because the mobile app expects them.\n```")})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": (
                "```nsit-memory\ntopic: api key casing\nkind: decision\nwhy: rollout\napplies: service/app/api/\n"
                "until: the snake_case rollout next week\n---\nAPI responses should use snake_case once the rollout happens; "
                "until then keep camelCase.\n```")})
            active = [r["body"] for r in ledger.records(project) if ledger.is_active(r)]
            self.assertTrue(any("API responses use snake_case JSON keys" in b for b in active), active)
        finally:
            holder.cleanup()

    def test_a_learned_fact_scoped_to_a_folder_is_served_in_claude_md(self):
        fact = ("---\nkind: fact\nwhy: the tests need the dev database\nsource: learned in Kenji's session, 2026-12-05: "
                "`cd service && python3 run_tests.py` failed: \"ConnectionError\"\napplies: service/tests/**\nuntil: none\n"
                "status: active\nbroken: 0\n---\nRun `./scripts/devdb.sh start` first, then `cd service && python3 run_tests.py`.\n")
        holder, project = temp_project({".claude/memory/run-tests.md": fact, "CLAUDE.md": "# x\n"})
        try:
            hook("on_start.py", project, {"source": "startup"})
            self.assertIn("devdb.sh start", (project / "CLAUDE.md").read_text())
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
