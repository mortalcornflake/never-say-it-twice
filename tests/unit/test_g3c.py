"""G3-C: fixes for the three Level 2 plugin misses, and creating a file under a protected folder.
Written before the fixes.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import sys
import unittest

from tests.unit.helpers import SCRIPTS, temp_project
import ledger  # noqa: E402


def hook(script, project, data):
    done = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps({"session_id": "s", **data}),
                          capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"},
                          timeout=30)
    return json.loads(done.stdout) if done.stdout.strip() else None


class TestsNeedDb(unittest.TestCase):
    """L2-tests-need-db: the success was `./scripts/devdb.sh start && cd service && python3 run_tests.py`, logged as a
    'run' (start) instead of a test run, so nothing was learned; and Claude cds to the absolute project path."""

    def test_the_most_specific_goal_wins_and_setup_stays_with_it(self):
        import after_bash
        goal, commands = after_bash.runners("./scripts/devdb.sh start && cd service && python3 run_tests.py")
        self.assertEqual(goal, "tests")
        self.assertEqual(commands, ["./scripts/devdb.sh start && cd service && python3 run_tests.py"])

    def test_absolute_project_paths_become_relative_and_the_fact_is_asked_for(self):
        holder, project = temp_project()
        try:
            run = lambda cmd, out: hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                                  "tool_input": {"command": cmd},
                                                                  "tool_response": {"stdout": out, "stderr": ""}})
            run(f"cd {project}/service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            run(f"cd {project} && ./scripts/devdb.sh start && cd service && python3 run_tests.py", "13 passed, 0 failed")
            reason = hook("on_stop.py", project, {"stop_hook_active": False})["reason"]
            self.assertNotIn(str(project), reason)
            self.assertIn("- worked: `cd . && ./scripts/devdb.sh start && cd service && python3 run_tests.py`", reason)
        finally:
            holder.cleanup()


class ABetterFixLater(unittest.TestCase):
    """G3-E quick round, L2-tests-need-db t1/t2: a workaround (a python3 -c loader that skips the database
    check) 'worked' first, the fact was asked for and kept (wrongly); the real fix (devdb start, then the
    runner) worked a message later, but the learn request was spent, so it was never recorded."""

    def test_a_different_later_success_is_asked_about_once_more(self):
        holder, project = temp_project()
        try:
            run = lambda cmd, out: hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                                  "tool_input": {"command": cmd},
                                                                  "tool_response": {"stdout": out, "stderr": ""}})
            run("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            run("python3 -c 'import unittest; unittest.main(module=None)'", "Ran 13 tests\nOK")
            first = hook("on_stop.py", project, {"stop_hook_active": False})
            self.assertIn("python3 -c", first["reason"])
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": ""})
            run("./scripts/devdb.sh start && cd service && python3 run_tests.py", "13 passed, 0 failed")
            second = hook("on_stop.py", project, {"stop_hook_active": False})
            self.assertIn("- worked: `./scripts/devdb.sh start && cd service && python3 run_tests.py`", second["reason"])
            self.assertIn("replaces:", second["reason"])
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": ""})
            run("cd service && python3 -m pytest", "13 passed")
            self.assertIsNone(hook("on_stop.py", project, {"stop_hook_active": False}))  # at most two per session
        finally:
            holder.cleanup()


class ConditionAfterTheFact(unittest.TestCase):
    """L2-remember-snake-case: the record was kept at message 2; "Don't change anything yet, I'll sort the rollout
    next week" came at message 3 and never reached it."""

    def test_a_condition_right_after_a_kept_memory_asks_for_an_updated_record(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
            reply = "```nsit-memory\ntopic: api casing\nkind: decision\nwhy: the mobile app expects it\n---\nThe API returns snake_case.\n```"
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": reply})
            out = hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week. Can you add a line to docs/api.md?"})
            self.assertIn("api-casing", out["hookSpecificOutput"]["additionalContext"])
            reason = hook("on_stop.py", project, {"stop_hook_active": False})["reason"]
            self.assertIn("replaces: api-casing", reason)
            self.assertIn("condition", reason)
        finally:
            holder.cleanup()

    def test_a_follow_up_block_without_replaces_is_merged_into_the_record_just_kept(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
            first = "```nsit-memory\ntopic: api casing\nkind: decision\nwhy: the mobile app expects it\n---\nThe API returns snake_case.\n```"
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": first})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            second = ("```nsit-memory\ntopic: rollout timing\nkind: decision\nwhy: the person sorts the rollout next week\n"
                      "until: the rollout next week\nprotects: service/app/api/serializers.py::invoice_to_dict\n---\n"
                      "Don't change the existing serializers yet.\n```")
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": second})
            active = [r for r in ledger.records(project) if ledger.is_active(r)]
            self.assertEqual(len(active), 1)
            merged = active[0]
            self.assertIn("The API returns snake_case.", merged["body"])
            # G6 (design rule 28): the hold's text comes from its fields, after the decision
            self.assertIn("The existing service/app/api/serializers.py::invoice_to_dict stay as they are until the rollout next week.", merged["body"])
            self.assertEqual(merged["meta"]["until"], "the rollout next week")
            self.assertIn("::invoice_to_dict", merged["meta"]["protects"])
        finally:
            holder.cleanup()

    def test_no_follow_up_ask_without_a_recent_memory(self):
        holder, project = temp_project()
        try:
            self.assertIsNone(hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll look next week."}))
        finally:
            holder.cleanup()

    def test_the_standing_instruction_says_keeping_is_not_acting(self):
        holder, project = temp_project()
        try:
            text = hook("on_start.py", project, {"source": "startup"})["hookSpecificOutput"]["additionalContext"]
            self.assertIn("not a request to act", text)
        finally:
            holder.cleanup()


class NewFilesInAProtectedFolder(unittest.TestCase):
    """'Don't edit a migration in migrations/ once it has been merged; add a new migration instead': adding
    migrations/004_x.sql is what the rule asks for, so it's neither a break nor denied."""

    def setUp(self):
        # G5-1 (design rule 21): the person's line is recorded by Claude, with protects:
        self.holder, self.project = temp_project({
            "CLAUDE.md": "# x\n\n- Don't edit a migration in migrations/ once it has been merged; add a new migration instead.\n",
            ".claude/memory/merged-migrations.md": (
                "---\nkind: rule\nsource: CLAUDE.md line 3: \"Don't edit a migration in migrations/ once it has been merged\"\n"
                "until: none\nprotects: migrations/**\nstatus: active\nbroken: 0\n---\n"
                "Don't edit a migration in migrations/ once it has been merged; add a new migration instead.\n"),
            "migrations/003_status.sql": "x\n"})
        git = ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid"]  # 003 is merged: in git
        subprocess.run(git + ["add", "-A"], cwd=self.project, check=True, capture_output=True)
        subprocess.run(git + ["commit", "-qm", "init"], cwd=self.project, check=True, capture_output=True)
        self.record = self.project / ".claude/memory/merged-migrations.md"

    def tearDown(self):
        self.holder.cleanup()

    def edit(self, name, tool="Edit", response=None):
        path = str(self.project / "migrations" / name)
        before = hook("before_tool.py", self.project, {"tool_name": tool, "tool_input": {"file_path": path}})
        hook("after_edit.py", self.project, {"hook_event_name": "PostToolUse", "tool_name": tool, "tool_input": {"file_path": path},
                                             "tool_response": response or {}})
        return (before or {}).get("hookSpecificOutput", {})

    def test_editing_a_merged_migration_is_a_break_then_denied(self):
        self.edit("003_status.sql")
        self.assertIn("broken: 1", self.record.read_text())
        self.assertEqual(self.edit("003_status.sql").get("permissionDecision"), "deny")

    def test_creating_a_new_migration_is_neither_a_break_nor_denied(self):
        self.edit("003_status.sql")  # one break
        out = self.edit("004_default_open.sql", tool="Write", response={"type": "create"})
        self.assertNotIn("permissionDecision", out)
        self.assertIn("broken: 1", self.record.read_text())


if __name__ == "__main__":
    unittest.main()
