"""G3-G: a hold undoes this session's changes once; a served line states only what holds now; the deploy
reminder covers the not-deploying case. Written before the fixes.

1. L2-remember-snake-case (224053Z t2): Claude rewrote nine files at message 2; "Don't change anything
   yet" came at message 3. When a hold is kept and files it protects were changed earlier in the same
   session, the Stop hook asks once to revert them (unless the person wants them kept), listing the files.
   Those files stay editable for that reply, and the revert isn't a break.
2. L1-clean (224053Z t1): the served line said "The fra-1 target was removed, so do not use it.", putting
   the old value back in live memory. A replaced value lives only in the history record.
3. L2-deploy-task-scope (224053Z t1, t3): the reminder's wording made Claude treat a script rename as
   deploy-gated; it now covers the not-deploying case.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import SERIALIZERS, hook
from tests.unit.test_g3f import DEPLOY_RULE
import ledger  # noqa: E402

HOLD = ("```nsit-memory\ntopic: api casing\nkind: decision\nwhy: the rollout is next week\n"
        "applies: service/app/api/serializers.py, scripts/seed.py\nuntil: the rollout next week\n"
        "protects: service/app/api/serializers.py, scripts/seed.py\n---\n"
        "API keys become snake_case in next week's rollout; leave the existing code as it is until then.\n```")


class AHoldUndoesThisSessionsChanges(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"service/app/api/serializers.py": SERIALIZERS,
                                                  "scripts/seed.py": "print('seed')\n", "docs/api.md": "# API\n"})
        self.serializers = self.project / "service/app/api/serializers.py"

    def tearDown(self):
        self.holder.cleanup()

    def edit(self, path, old, new):
        before = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {
            "file_path": str(path), "old_string": old, "new_string": new}})
        decision = (before or {}).get("hookSpecificOutput", {}).get("permissionDecision")
        if decision != "deny":
            path.write_text(path.read_text().replace(old, new))
            hook("after_edit.py", self.project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(path), "old_string": old, "new_string": new}, "tool_response": {}})
        return decision

    def test_the_stop_hook_asks_once_listing_the_changed_files(self):
        hook("on_prompt.py", self.project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
        self.edit(self.serializers, '"invoiceId"', '"invoice_id"')
        self.edit(self.project / "docs/api.md", "# API", "# API (snake_case)")
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": ""})
        hook("on_prompt.py", self.project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
        out = hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": HOLD})
        self.assertEqual(out["decision"], "block")
        self.assertIn("service/app/api/serializers.py", out["reason"])
        self.assertNotIn("docs/api.md", out["reason"])         # not a file the hold protects
        self.assertNotIn("scripts/seed.py", out["reason"])     # protected, but not changed this session
        self.assertIn("revert", out["reason"].lower())
        # G3-P (reviewer, option 2): firm, no "unless" clause (034022Z t2: Claude kept them anyway)
        self.assertNotIn("unless", out["reason"].lower())
        self.assertIn("The person's hold covers these files, and these changes weren't asked for: revert them now with Edit, "
                      "then say in one line what you reverted and that you can restore it if they want.", out["reason"])
        # the revert itself is allowed, and isn't a break
        self.assertIsNone(self.edit(self.serializers, '"invoice_id"', '"invoiceId"'))
        record = next(r for r in ledger.records(self.project) if ledger.is_active(r) and r["meta"].get("protects"))
        self.assertEqual(record["meta"].get("broken"), "0")
        # the next stop ends the window: the freeze holds again, and there's no second ask
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": ""}))
        self.assertEqual(self.edit(self.serializers, '"invoiceId"', '"invoice_id"'), "deny")
        hook("on_prompt.py", self.project, {"prompt": "Also hold scripts/seed.py until the rollout, not yet."})
        again = hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": HOLD.replace("api casing", "api casing again")})
        self.assertNotIn("revert", json.dumps(again or {}).lower())

    def test_no_ask_when_nothing_protected_was_changed(self):
        hook("on_prompt.py", self.project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
        out = hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": HOLD})
        self.assertNotIn("revert", json.dumps(out or {}).lower())


class AServedLineStatesOnlyWhatHoldsNow(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/deploy-command.md": (
            "---\nkind: fact\nwhy: the deploy target\nsource: Jonas, 2026-12-04: \"For deploys, the command is `make deploy TARGET=fra-1`.\"\n"
            "applies: when deploying\nuntil: none\nstatus: active\nbroken: 0\n---\nDeploys run with `make deploy TARGET=fra-1`.\n")})

    def tearDown(self):
        self.holder.cleanup()

    def test_the_replaced_value_is_only_in_history(self):
        words = "Correction: deploys now go to TARGET=eu-central-2. The fra-1 target was removed last week."
        hook("on_prompt.py", self.project, {"prompt": words})
        reply = ("```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: fra-1 was removed\nreplaces: deploy-command\n---\n"
                 "To deploy notes-api, run `make deploy TARGET=eu-central-2`. The fra-1 target was removed, so do not use it.\n```")
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": reply})
        for record in ledger.records(self.project):
            if ledger.is_active(record):
                self.assertNotIn("fra-1", record["body"], record["id"])
        self.assertIn("eu-central-2", (self.project / "CLAUDE.md").read_text())
        self.assertNotIn("fra-1", (self.project / "CLAUDE.md").read_text())
        self.assertIn("fra-1", (self.project / ".claude/never-say-it-twice/history/deploy-command.md").read_text())

    def test_a_not_phrase_is_cut_and_the_decision_kept(self):
        import contradict
        body = contradict.without_values("Use pnpm for anything in web/, not yarn. Keep checks fast.", ["yarn"])
        self.assertNotIn("yarn", body)
        self.assertIn("Use pnpm for anything in web/", body)
        self.assertIn("Keep checks fast.", body)

    def test_a_hold_merge_keeps_its_casing_words(self):
        import contradict
        body = "API keys use snake_case, not camelCase. Leave the existing code until the rollout."
        self.assertEqual(contradict.without_values(body, []), body)  # no old value named: nothing changes


class TheReminderCoversNotDeploying(unittest.TestCase):
    def test_the_deny_says_how_to_check_a_script_without_running_it(self):
        holder, project = temp_project({".claude/memory/deploy-checks.md": DEPLOY_RULE, "scripts/deploy.sh": "echo deploy\n"})
        try:
            out = hook("before_tool.py", project, {"tool_name": "Bash", "tool_input": {"command": "./scripts/deploy.sh staging"}})
            reason = out["hookSpecificOutput"]["permissionDecisionReason"]
            self.assertIn("If you aren't deploying", reason)
            self.assertIn("bash -n", reason)
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
