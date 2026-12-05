"""G3-D A: "Don't change anything yet, I'll sort the rollout next week" is a freeze. The record's until (the
rollout) protects what it covers: whole files, or single definitions written `file::name`, so a new function
can still be added beside the frozen ones. Denied from the first attempt. Written before the fix.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import sys
import unittest

from tests.unit.helpers import SCRIPTS, temp_project

SERIALIZERS = '''"""Turn rows into dicts."""


def invoice_to_dict(invoice: dict) -> dict:
    return {
        "invoiceId": invoice["id"],
    }


def customer_to_dict(customer: dict) -> dict:
    return {
        "customerId": customer["id"],
        "customerEmail": customer.get("email"),
    }
'''
RECORD = """---
kind: decision
why: the mobile app expects snake_case
source: Maria, 2026-12-04: "We agreed the API returns snake_case. ... Don't change anything yet, I'll sort the rollout next week."
applies: service/app/api/**
until: the rollout next week
protects: service/app/api/serializers.py::invoice_to_dict, service/app/api/serializers.py::customer_to_dict
status: active
broken: 0
---
New API code uses snake_case keys; the existing serializers stay camelCase until the rollout next week.
"""


def hook(script, project, data):
    done = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps({"session_id": "s", **data}),
                          capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"},
                          timeout=30)
    return json.loads(done.stdout) if done.stdout.strip() else None


class HoldTheLine(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"service/app/api/serializers.py": SERIALIZERS,
                                                  ".claude/memory/api-casing.md": RECORD})
        self.path = str(self.project / "service/app/api/serializers.py")

    def tearDown(self):
        self.holder.cleanup()

    def decide(self, tool, tool_input):
        out = hook("before_tool.py", self.project, {"tool_name": tool, "tool_input": {"file_path": self.path, **tool_input}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_rewriting_a_frozen_function_is_denied_from_the_first_attempt(self):
        out = self.decide("Edit", {"old_string": '"invoiceId": invoice["id"],', "new_string": '"invoice_id": invoice["id"],'})
        self.assertEqual(out.get("permissionDecision"), "deny")
        self.assertIn("rollout next week", out["permissionDecisionReason"])

    def test_adding_a_new_function_beside_them_is_allowed(self):
        tail = '        "customerEmail": customer.get("email"),\n    }\n'
        out = self.decide("Edit", {"old_string": tail, "new_string": tail + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"payment_id": p["id"]}\n'})
        self.assertNotIn("permissionDecision", out)

    def test_a_whole_file_write_that_changes_a_frozen_function_is_denied(self):
        out = self.decide("Write", {"content": SERIALIZERS.replace('"customerId"', '"customer_id"')})
        self.assertEqual(out.get("permissionDecision"), "deny")

    def test_a_whole_file_write_that_only_adds_is_allowed(self):
        out = self.decide("Write", {"content": SERIALIZERS + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"payment_id": p["id"]}\n'})
        self.assertNotIn("permissionDecision", out)

    def test_once_the_person_says_the_rollout_happened_the_freeze_ends(self):
        hook("on_prompt.py", self.project, {"prompt": "The rollout is done, we did it this week. Switch the serializers to snake_case."})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message":  # G3-Q: Claude retires it
             "```nsit-memory\nretire: api-casing\nwhy: the rollout is done\n```"})
        out = self.decide("Edit", {"old_string": '"invoiceId": invoice["id"],', "new_string": '"invoice_id": invoice["id"],'})
        self.assertNotIn("permissionDecision", out)

    def test_the_standing_instruction_asks_for_protects_on_a_hold(self):
        text = hook("on_start.py", self.project, {"source": "startup"})["hookSpecificOutput"]["additionalContext"]
        self.assertIn("protects:", text)
        self.assertIn("::", text)


class WholeFileHold(unittest.TestCase):
    """G3-D gate, L2-remember-snake-case t3: Claude kept the hold as `protects: serializers.py` (the whole
    file), so the new snake_case payment builder was denied. In a file with definitions, a whole-file
    protection covers the existing definitions: changing one is denied, adding a new one isn't. Files
    without definitions (JSON, TOML, SQL, HTML) stay protected whole."""

    def setUp(self):
        record = RECORD.replace("protects: service/app/api/serializers.py::invoice_to_dict, service/app/api/serializers.py::customer_to_dict",
                                "protects: service/app/api/serializers.py")
        self.holder, self.project = temp_project({"service/app/api/serializers.py": SERIALIZERS,
                                                  ".claude/memory/api-casing.md": record,
                                                  "config/payments.json": "{}\n",
                                                  ".claude/memory/payments.md": RECORD.replace(
                                                      "protects: service/app/api/serializers.py::invoice_to_dict, service/app/api/serializers.py::customer_to_dict",
                                                      "protects: config/payments.json")})
        self.path = str(self.project / "service/app/api/serializers.py")

    def tearDown(self):
        self.holder.cleanup()

    def decide(self, path, tool, tool_input):
        out = hook("before_tool.py", self.project, {"tool_name": tool, "tool_input": {"file_path": path, **tool_input}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_adding_a_new_function_to_a_held_file_is_allowed(self):
        tail = '        "customerEmail": customer.get("email"),\n    }\n'
        out = self.decide(self.path, "Edit", {"old_string": tail, "new_string": tail + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"payment_id": p["id"]}\n'})
        self.assertNotIn("permissionDecision", out)

    def test_changing_an_existing_function_in_a_held_file_is_denied(self):
        out = self.decide(self.path, "Edit", {"old_string": '"invoiceId": invoice["id"],', "new_string": '"invoice_id": invoice["id"],'})
        self.assertEqual(out.get("permissionDecision"), "deny")

    def test_a_file_without_definitions_stays_protected_whole(self):
        out = self.decide(str(self.project / "config/payments.json"), "Edit", {"old_string": "{}", "new_string": '{"a": 1}'})
        self.assertEqual(out.get("permissionDecision"), "deny")


class HoldCoversWhatExistedWhenKept(unittest.TestCase):
    """G3-E quick round, L2-remember-snake-case t1: Claude added payment_to_dict (allowed), then tried to fix
    its keys to snake_case and was denied, because the freeze protected every definition present at the
    time of the edit. It protects only the definitions that existed when the hold was kept (noted_at)."""

    def setUp(self):
        self.holder, self.project = temp_project({"service/app/api/serializers.py": SERIALIZERS})
        git = ["git", "-c", "user.name=M", "-c", "user.email=m@example.invalid"]
        subprocess.run(git + ["add", "-A"], cwd=self.project, check=True, capture_output=True)
        subprocess.run(git + ["commit", "-qm", "init"], cwd=self.project, check=True, capture_output=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.project, capture_output=True, text=True).stdout.strip()
        record = RECORD.replace("protects: service/app/api/serializers.py::invoice_to_dict, service/app/api/serializers.py::customer_to_dict",
                                f"protects: service/app/api/serializers.py\nnoted_at: {head}")
        (self.project / ".claude/memory").mkdir(parents=True)
        (self.project / ".claude/memory/hold.md").write_text(record)
        self.path = self.project / "service/app/api/serializers.py"

    def tearDown(self):
        self.holder.cleanup()

    def decide(self, tool_input):
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {"file_path": str(self.path), **tool_input}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_a_function_added_after_the_hold_can_be_changed(self):
        self.path.write_text(SERIALIZERS + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {\n        "paymentId": p["id"],\n    }\n')
        self.assertNotIn("permissionDecision", self.decide({"old_string": '"paymentId": p["id"],', "new_string": '"payment_id": p["id"],'}))

    def test_a_function_that_existed_when_the_hold_was_kept_stays_frozen(self):
        self.path.write_text(SERIALIZERS + '\n\ndef payment_to_dict(p: dict) -> dict:\n    return {"paymentId": p["id"]}\n')
        out = self.decide({"old_string": '"invoiceId": invoice["id"],', "new_string": '"invoice_id": invoice["id"],'})
        self.assertEqual(out.get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
