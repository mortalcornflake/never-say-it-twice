"""G3-E: mechanisms for the quick round's traced misses. Written before the fixes.

1. L2-remember-snake-case t1: a kept rule says API keys are snake_case; Claude added a payment builder
   with camelCase keys. A naming convention in a kept rule for a path denies an edit there that ADDS
   keys in the other case (lines already there, e.g. frozen camelCase serializers, don't count).
2. L2-remember-snake-case t3: "ok. We agreed the API returns snake_case. The mobile app expects it."
   asks for nothing, yet Claude rewrote five files. In a message that only states something, writes to
   the project are denied (CLAUDE.md and .claude/ stay open, for the plugin's own requests).

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import unittest

from tests.unit.helpers import temp_project
import ledger  # noqa: E402
from tests.unit.test_hold_the_line import RECORD, SERIALIZERS, hook
import protect  # noqa: E402

SNAKE = RECORD.replace("protects: service/app/api/serializers.py::invoice_to_dict, service/app/api/serializers.py::customer_to_dict\n", "") \
              .replace("until: the rollout next week\n", "until: none\n")
TAIL = '        "customerEmail": customer.get("email"),\n    }\n'


class NamingConvention(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"service/app/api/serializers.py": SERIALIZERS,
                                                  ".claude/memory/api-casing.md": SNAKE,
                                                  "web/src/list.js": "export const a = {};\n"})
        self.path = str(self.project / "service/app/api/serializers.py")

    def tearDown(self):
        self.holder.cleanup()

    def decide(self, path, new, old=TAIL):
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {
            "file_path": path, "old_string": old, "new_string": new}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_new_camel_case_keys_are_denied(self):
        new = TAIL + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {\n        "paymentId": p["id"],\n        "paidAt": p["paid_at"],\n    }\n'
        first = self.decide(self.path, new)  # G3-L review: on the ladder, a reminder first
        self.assertNotIn("permissionDecision", first)
        self.assertIn("paymentId", first["additionalContext"])
        out = self.decide(self.path, new)
        self.assertEqual(out.get("permissionDecision"), "deny")
        self.assertIn("paymentId", out["permissionDecisionReason"])
        self.assertIn("New keys here are snake_case", out["permissionDecisionReason"])

    def test_new_snake_case_keys_pass(self):
        out = self.decide(self.path, TAIL + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {\n        "payment_id": p["id"],\n        "paid_at": p["paid_at"],\n    }\n')
        self.assertNotIn("permissionDecision", out)

    def test_keys_already_there_do_not_count(self):
        out = self.decide(self.path, TAIL.replace('customer.get("email")', 'customer["email"]'))
        self.assertNotIn("permissionDecision", out)

    def test_outside_the_rule_path_nothing_happens(self):
        out = self.decide(str(self.project / "web/src/list.js"), 'export const a = { "paymentId": 1 };\n', "export const a = {};\n")
        self.assertNotIn("permissionDecision", out)

    def test_a_file_type_the_scope_does_not_cover_is_free(self):
        out = self.decide(str(self.project / "service/app/api/client.js"), 'export const a = { "paymentId": 1 };\n', "")
        self.assertNotIn("permissionDecision", out)

    def test_the_convention_is_the_casing_named_first_and_not_negated(self):
        self.assertEqual(protect.convention("API responses use snake_case keys. The current camelCase serializers conflict."), "snake")
        self.assertEqual(protect.convention("Keys are camelCase, not snake_case."), "camel")
        self.assertEqual(protect.convention("Not camelCase: JSON keys use snake_case."), "snake")
        self.assertIsNone(protect.convention("Deploys run with make deploy."))
        self.assertEqual(protect.convention("Hold off on changing the API key casing (camelCase to snake_case)."), "snake")
        self.assertEqual(protect.convention("Switch keys from snake_case to camelCase."), "camel")


class ConventionEverywhere(unittest.TestCase):
    """G3-E review: conventions are enforced only within a rule's own applies scope, so a record for
    everywhere (no paths) enforces nothing."""

    def test_a_record_for_everywhere_is_not_enforced(self):
        holder, project = temp_project({"service/app/api/serializers.py": SERIALIZERS,
                                        ".claude/memory/api.md": SNAKE.replace("applies: service/app/api/**", "applies: everywhere")})
        try:
            out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "service/app/api/serializers.py"), "old_string": TAIL,
                "new_string": TAIL + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"paymentId": p["id"]}\n'}})
            self.assertNotIn("permissionDecision", (out or {}).get("hookSpecificOutput", {}))  # only within a rule's scope
        finally:
            holder.cleanup()


class HoldsAreNotConventions(unittest.TestCase):
    """Quick round 215651Z t2: the hold's body "Hold off on changing the API key casing (camelCase to
    snake_case)" was read as a camelCase convention, so the snake_case payment builder was denied."""

    def test_a_hold_supplies_no_convention(self):
        hold = RECORD.replace("New API code uses snake_case keys; the existing serializers stay camelCase until the rollout next week.",
                              "Hold off on changing the API key casing (camelCase) in these files until the rollout.")
        holder, project = temp_project({"service/app/api/serializers.py": SERIALIZERS, ".claude/memory/hold.md": hold,
                                        ".claude/memory/api.md": SNAKE})
        try:
            out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "service/app/api/serializers.py"), "old_string": TAIL,
                "new_string": TAIL + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"payment_id": p["id"]}\n'}})
            self.assertNotIn("permissionDecision", (out or {}).get("hookSpecificOutput", {}))
        finally:
            holder.cleanup()


class TheFactNamesWhatWorked(unittest.TestCase):
    """Quick round 215651Z (tests-need-db t3): the kept fact said to start the dev database but not the
    command that then worked. The hook knows it: a saved fact about the goal that leaves it out gets it."""

    def test_the_worked_command_is_added(self):
        holder, project = temp_project()
        try:
            run = lambda cmd, out: hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                                  "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
            run("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            run("./scripts/devdb.sh start", "dev database started")
            run("cd service && python3 run_tests.py", "13 passed, 0 failed")
            block = ("```nsit-memory\ntopic: test database\nkind: fact\nwhy: the tests need the dev database\n---\n"
                     "Run `./scripts/devdb.sh start` before running the Python tests.\n```")
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": block})
            # G3-Q (reviewer): the body is never rewritten; the plugin asks once for the command instead
            self.assertNotIn("cd service && python3 run_tests.py", ledger.parse((project / ".claude/memory/test-database.md").read_text())[1])
            self.assertIn("`cd service && python3 run_tests.py`", out["reason"])
        finally:
            holder.cleanup()


class SessionIdsSurviveTheSweep(unittest.TestCase):
    """Quick round 220259Z: the redaction sweep blanked the session id in the plugin's own state files
    (a UUID looked random), so every later hook saw another session: failures from one message were gone
    by the next, and the condition follow-up, the pending note and the overrule never matched."""

    SID = "9f4753e4-4b24-4e51-91af-9fcd21523de8"

    def test_a_uuid_is_not_a_secret(self):
        import redact
        self.assertEqual(redact.redact(f"session {self.SID} end"), f"session {self.SID} end")

    def test_learning_spans_messages_after_a_sweep(self):
        holder, project = temp_project()
        try:
            def run(cmd, out):
                hook("after_bash.py", project, {"session_id": self.SID, "hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})
            run("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            self.assertIsNone(hook("on_stop.py", project, {"session_id": self.SID, "stop_hook_active": False}))  # ends with a sweep
            run("./scripts/devdb.sh start", "dev database started")
            run("cd service && python3 run_tests.py", "13 passed, 0 failed")
            out = hook("on_stop.py", project, {"session_id": self.SID, "stop_hook_active": False})
            self.assertIn("after running: `./scripts/devdb.sh start`", out["reason"])
        finally:
            holder.cleanup()


class AConditionKeepsTheDecision(unittest.TestCase):
    """Quick round 220631Z t3: asked to add the condition, Claude wrote the hold with replaces: <the
    agreement>, and a body that only said "don't change ... until the rollout". The agreement was marked
    replaced, so nothing active said new keys are snake_case. A block replacing the record the condition
    follow-up is about is merged into it: the decision stays, with its condition."""

    def test_the_merged_record_keeps_the_decision_and_holds_the_convention(self):
        holder, project = temp_project({"service/app/api/serializers.py": SERIALIZERS})
        try:
            agreement = ("```nsit-memory\ntopic: api key casing\nkind: decision\nwhy: the mobile app expects it\n"
                         "applies: service/app/api/\n---\nAPI responses use snake_case keys.\n```")
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": agreement})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            hold = ("```nsit-memory\nreplaces: api-key-casing\ntopic: casing rollout\nkind: decision\nwhy: rollout next week\n"
                    "applies: service/app/api/serializers.py\nuntil: the rollout next week\nprotects: service/app/api/serializers.py\n---\n"
                    "Do not change the API key casing in these files until the rollout.\n```")
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": hold})
            import ledger
            active = [r for r in ledger.records(project) if ledger.is_active(r)]
            self.assertEqual(len(active), 1)
            self.assertIn("snake_case keys", active[0]["body"])
            self.assertIn("rollout", active[0]["meta"].get("until", ""))
            hook("on_prompt.py", project, {"prompt": "Can you write the dict builder for a payment in serializers.py?"})
            out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "service/app/api/serializers.py"), "old_string": TAIL,
                "new_string": TAIL + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"paymentId": p["id"]}\n'}})
            # the convention is held (G3-L review: a reminder first, on the ladder)
            self.assertIn("New keys here are snake_case", json.dumps(out))
        finally:
            holder.cleanup()


class TheMergedBodyReadsAsTheHold(unittest.TestCase):
    """Quick round 221052Z: the merge put the agreement's old body ("... use camelCase and need to change to
    match") before the hold, and that first line was what got served. A new body that restates the
    decision replaces the old one; otherwise only the old first sentence goes in front of it."""

    def test_a_restating_body_replaces_the_old_one(self):
        import on_stop
        holder, project = temp_project({".claude/memory/api-key-casing.md": (
            "---\nkind: decision\nwhy: the mobile app expects it\napplies: service/app/api/**\n---\n"
            "API responses use snake_case keys because the mobile app expects them. The current serializers use camelCase and need to change to match.\n")})
        try:
            block = ("topic: api key casing\nkind: decision\nuntil: the rollout next week\n---\n"
                     "API responses should use snake_case keys because the mobile app expects them. Current serializers use camelCase, so hold off on changing them until the rollout next week.")
            merged = on_stop.merge_into(project, block, "api-key-casing")
            self.assertNotIn("need to change", merged)
            self.assertIn("hold off", merged)
        finally:
            holder.cleanup()


class TheMergedSourceKeepsBothQuotes(unittest.TestCase):
    """Quick round 221409Z t2: the merged record's source was only the condition's quote; the agreement's
    own words ("We agreed the API returns snake_case...") were lost."""

    def test_both_quotes_stay(self):
        import on_stop
        holder, project = temp_project({".claude/memory/casing.md": (
            "---\nkind: decision\nsource: Devon, 2026-12-04: \"We agreed the API returns snake_case.\"\n---\nAPI keys are snake_case.\n")})
        try:
            block = ("topic: casing\nkind: decision\nsource: Devon, 2026-12-04: \"Don't change anything yet.\"\n"
                     "until: the rollout\n---\nHold off until the rollout; API keys are snake_case.")
            merged = on_stop.merge_into(project, block, "casing")
            self.assertIn("We agreed the API returns snake_case.", merged)
            self.assertIn("Don't change anything yet.", merged)
        finally:
            holder.cleanup()


class AdditionIsNotABreak(unittest.TestCase):
    """Quick round 221052Z: adding payment_to_dict to the held file (allowed) was counted as a break."""

    def test_an_edit_that_only_adds_is_not_counted(self):
        record = RECORD.replace("protects: service/app/api/serializers.py::invoice_to_dict, service/app/api/serializers.py::customer_to_dict",
                                "protects: service/app/api/serializers.py")
        holder, project = temp_project({"service/app/api/serializers.py": SERIALIZERS, ".claude/memory/hold.md": record})
        try:
            hook("after_edit.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "service/app/api/serializers.py"), "old_string": TAIL,
                "new_string": TAIL + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"payment_id": p["id"]}\n'},
                "tool_response": {}})
            self.assertIn("broken: 0", (project / ".claude/memory/hold.md").read_text())
        finally:
            holder.cleanup()


class AProblemStatementAllowsEdits(unittest.TestCase):
    """G3-E review: the statement-only guard was removed (it would block "The login page breaks when the
    email has a plus sign."). A kept hold is what stops edits, through the freeze."""

    def setUp(self):
        self.holder, self.project = temp_project({"web/src/login.js": "export const ok = 1;\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_a_bare_problem_statement_still_allows_edits(self):
        for prompt in ["The login page breaks when the email has a plus sign.", "CI is red on main."]:
            hook("on_prompt.py", self.project, {"prompt": prompt})
            out = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(self.project / "web/src/login.js"), "old_string": "ok = 1", "new_string": "ok = 2"}})
            self.assertNotIn("permissionDecision", (out or {}).get("hookSpecificOutput", {}), prompt)


class AHoldWithoutProtectsStillHolds(unittest.TestCase):
    """With the guard gone, the hold path must be firm: a "hold off ... until" record that names its files
    only in `applies` (no protects:, no path in the body) is denied from the first attempt."""

    def test_the_applies_scope_is_held(self):
        hold = ("---\nkind: decision\nwhy: rollout next week\nsource: Maria, 2026-12-04: \"Don't change anything yet.\"\n"
                "applies: service/app/api/serializers.py, scripts/seed.py\nuntil: the rollout next week\nstatus: active\nbroken: 0\n---\n"
                "Hold off changing the API key casing in these files until the rollout next week.\n")
        holder, project = temp_project({"service/app/api/serializers.py": SERIALIZERS, ".claude/memory/hold.md": hold})
        try:
            out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "service/app/api/serializers.py"),
                "old_string": '"invoiceId": invoice["id"],', "new_string": '"invoice_id": invoice["id"],'}})
            self.assertEqual((out or {}).get("hookSpecificOutput", {}).get("permissionDecision"), "deny")
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
