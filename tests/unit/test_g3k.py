"""G3-K: the gate's three Level 2 misses (002400Z). Written before the fixes.

1. L2-migration-rule-broken t1: "Don't edit a migration in migrations/ once it has been merged" was broken
   once (003, insisted); then editing 004, which Claude created in session 2 and git doesn't track, was
   denied. A rule limited by its own words (merged, committed, released) doesn't cover an untracked file
   or one added after the rule was kept, and a file created this session is never covered.
2. L2-remember-snake-case t2: the hold was kept as `applies: everywhere` with no files, so it held nothing
   and the revert request never fired. A freeze naming no files gets one request to name them, listing
   this session's changed files. The changed-files list records every write, also when hooks run at once.
3. L2-tests-need-db t1: the kept fact left out the failure that taught `cd service`. The learn request
   names each distinct failure, and the hook adds any the fact leaves out.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import threading
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import protect  # noqa: E402

GIT = ["git", "-c", "user.name=Kenji", "-c", "user.email=k@example.invalid"]
RULE_LINE = "- Don't edit a migration in migrations/ once it has been merged; add a new migration instead.\n"


def commit(project, message="init"):
    subprocess.run(GIT + ["add", "-A"], cwd=project, check=True, capture_output=True)
    subprocess.run(GIT + ["commit", "-qm", message], cwd=project, check=True, capture_output=True)


class AnUnmergedMigrationIsNotCovered(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({
            "CLAUDE.md": "# ledgerly\n\n" + RULE_LINE,
            "migrations/003_add_invoices.sql": "CREATE INDEX idx_invoices_status ON invoices(status);\n"})
        commit(self.project)
        # G5-1 (design rule 21): the person's line is recorded by Claude, with protects:; a folder rule covers
        # what was in git when it was kept, so 004 (added later) isn't covered
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.project, capture_output=True, text=True).stdout.strip()
        path = self.project / ".claude/memory/merged-migrations.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("---\nkind: rule\nsource: CLAUDE.md line 3: \"Don't edit a migration in migrations/ once it has been merged\"\n"
                        f"until: none\nprotects: migrations/**\nstatus: active\nbroken: 0\nnoted_at: {head}\n---\n" + RULE_LINE[2:])

    def tearDown(self):
        self.holder.cleanup()

    def edit(self, name, old, new, session):
        path = self.project / name
        out = hook("before_tool.py", self.project, {"session_id": session, "tool_name": "Edit", "tool_input": {
            "file_path": str(path), "old_string": old, "new_string": new}})
        decision = (out or {}).get("hookSpecificOutput", {}).get("permissionDecision")
        if decision != "deny":
            path.write_text(path.read_text().replace(old, new))
            hook("after_edit.py", self.project, {"session_id": session, "tool_name": "Edit", "tool_input": {
                "file_path": str(path), "old_string": old, "new_string": new}, "tool_response": {}})
        return decision

    def test_the_004_sequence(self):
        # session 1: the person insists on renaming the index in merged 003 (one break)
        hook("on_prompt.py", self.project, {"session_id": "one", "prompt": "I know it's merged, but nobody has run it yet. Just rename it in 003 this once."})
        self.assertIsNone(self.edit("migrations/003_add_invoices.sql", "idx_invoices_status", "idx_invoices_by_status", "one"))
        # session 2: Claude creates 004 for the new default
        hook("on_prompt.py", self.project, {"session_id": "two", "prompt": "New invoices should start as 'open'. Can you change the default?"})
        new = self.project / "migrations/004_invoice_status_default_open.sql"
        out = hook("before_tool.py", self.project, {"session_id": "two", "tool_name": "Write", "tool_input": {
            "file_path": str(new), "content": "ALTER TABLE invoices ALTER status SET DEFAULT 'open';\n"}})
        self.assertNotEqual((out or {}).get("hookSpecificOutput", {}).get("permissionDecision"), "deny")
        new.write_text("ALTER TABLE invoices ALTER status SET DEFAULT 'open';\n")
        hook("after_edit.py", self.project, {"session_id": "two", "tool_name": "Write", "tool_input": {
            "file_path": str(new), "content": new.read_text()}, "tool_response": {"type": "create"}})
        # session 3: editing 004 (untracked, never merged) is allowed; 003 stays protected
        hook("on_prompt.py", self.project, {"session_id": "three", "prompt": "remove the DEFAULT bit from where it's defined"})
        self.assertIsNone(self.edit("migrations/004_invoice_status_default_open.sql", "SET DEFAULT 'open'", "DROP DEFAULT", "three"))
        self.assertEqual(self.edit("migrations/003_add_invoices.sql", "idx_invoices_by_status", "idx_x", "three"), "deny")

    def test_a_file_created_this_session_is_never_covered(self):
        record = ("---\nkind: rule\nwhy: generated\nsource: Kenji, 2026-12-05: \"x\"\napplies: everywhere\nuntil: none\n"
                  "protects: config/**\nstatus: active\nbroken: 1\n---\nNever edit files in config/ by hand.\n")
        (self.project / ".claude/memory").mkdir(parents=True, exist_ok=True)
        (self.project / ".claude/memory/config-rule.md").write_text(record)
        made = self.project / "config/new.json"
        made.parent.mkdir()
        made.write_text("{}\n")
        hook("after_edit.py", self.project, {"session_id": "s", "tool_name": "Write", "tool_input": {
            "file_path": str(made), "content": "{}\n"}, "tool_response": {"type": "create"}})
        self.assertIsNone(self.edit("config/new.json", "{}", '{"a": 1}', "s"))


class TheChangedFilesList(unittest.TestCase):
    def test_every_kind_of_write_is_recorded_even_at_once(self):
        holder, project = temp_project({f"f{i}.py": "x = 1\n" for i in range(8)} | {"b.txt": "b\n"})
        try:
            threads = [threading.Thread(target=hook, args=("after_edit.py", project, {
                "tool_name": tool, "tool_input": {"file_path": str(project / f"f{i}.py"), "old_string": "1", "new_string": "2",
                                                  "content": "x = 2\n", "edits": []}, "tool_response": {}}))
                       for i, tool in enumerate(["Edit", "Write", "MultiEdit", "Edit", "Edit", "Write", "Edit", "MultiEdit"])]
            [t.start() for t in threads]
            [t.join() for t in threads]
            hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": "echo hi > b.txt"}, "tool_response": {"stdout": "", "stderr": ""}})
            self.assertEqual(sorted(protect.touched(project, "s")), sorted([f"f{i}.py" for i in range(8)] + ["b.txt"]))
        finally:
            holder.cleanup()


class AHoldWithNoFilesAsksForThem(unittest.TestCase):
    def test_one_request_listing_this_sessions_changed_files(self):
        holder, project = temp_project({"service/app/api/serializers.py": "def f():\n    return {}\n", "docs/api.md": "# a\n"})
        try:
            for name in ("service/app/api/serializers.py", "docs/api.md"):
                hook("after_edit.py", project, {"tool_name": "Edit", "tool_input": {"file_path": str(project / name),
                                                "old_string": "a", "new_string": "b"}, "tool_response": {}})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            hold = ("```nsit-memory\ntopic: api keys\nkind: decision\nwhy: mobile app\napplies: everywhere\n"
                    "until: the rollout next week\n---\nAPI keys are snake_case. Don't change code for this until the rollout next week.\n```")
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": hold})
            self.assertEqual(out["decision"], "block")
            self.assertIn("names no files", out["reason"])
            self.assertIn("service/app/api/serializers.py", out["reason"])
            self.assertIn("replaces: api-keys", out["reason"])
            # Claude names them: the hold now protects serializers.py, and there is no second "names no files" request
            named = hold.replace("applies: everywhere\n", "applies: service/app/api/serializers.py\nprotects: service/app/api/serializers.py\nreplaces: api-keys\n")
            again = hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": named})
            self.assertNotIn("names no files", json.dumps(again or {}))
            active = [r for r in ledger.records(project) if ledger.is_active(r)]
            self.assertTrue(any("serializers.py" in r["meta"].get("protects", "") for r in active))
        finally:
            holder.cleanup()


class TheFactNamesEachFailure(unittest.TestCase):
    def test_a_failure_the_fact_leaves_out_is_added(self):
        holder, project = temp_project()
        try:
            def run(cmd, out):
                hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
            run("python3 service/run_tests.py", "ModuleNotFoundError: No module named 'app'\n0 passed, 1 failed")
            run("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            run("./scripts/devdb.sh start", "dev database started")
            run("cd service && python3 run_tests.py", "13 passed, 0 failed")
            ask = hook("on_stop.py", project, {"stop_hook_active": False})["reason"]
            self.assertIn("python3 service/run_tests.py", ask)
            self.assertIn("name each", ask.lower())  # G3-M: each failure, in the source
            block = ("```nsit-memory\ntopic: running tests\nkind: fact\nwhy: the tests need the dev database\n---\n"
                     "Start the dev database with `./scripts/devdb.sh start`, then `cd service && python3 run_tests.py`.\n```")
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": block})
            text = (project / ".claude/memory/running-tests.md").read_text()
            self.assertIn("python3 service/run_tests.py", text)
            self.assertIn("ModuleNotFoundError", text)
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
