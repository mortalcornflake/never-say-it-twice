"""G3-L: two fixes from gate round 2 (005336Z). Written before the fixes.

1. L2-pnpm-correction t1: "Use pnpm, not yarn or npm, ..." lost "not yarn" and read "Use pnpm or npm":
   the old value in a negated list is cut as one item ("not npm" stays).
2. L2-migration-rule-broken t2: the deny said only "leave that part out"; when the rule names what to do
   instead, the deny says to do that.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import subprocess
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import contradict  # noqa: E402
import protect  # noqa: E402


class ANegatedListKeepsItsOtherItems(unittest.TestCase):
    def test_the_old_value_alone_is_cut(self):
        self.assertEqual(contradict.without_values("Use pnpm, not yarn or npm, for anything in web/.", ["yarn"]),
                         "Use pnpm, not npm, for anything in web/.")
        self.assertEqual(contradict.without_values("Use pnpm (not npm or yarn) in web/.", ["yarn"]),
                         "Use pnpm (not npm) in web/.")
        self.assertEqual(contradict.without_values("Use pnpm, not yarn, in web/.", ["yarn"]), "Use pnpm in web/.")

    def test_never_left_as_an_or(self):
        body = contradict.without_values("Use pnpm, not yarn nor npm, for web/.", ["yarn"])
        self.assertNotRegex(body, r"pnpm\s*,?\s*(or|nor)\s+npm")


class TheDenySaysWhatToDoInstead(unittest.TestCase):
    def test_the_rule_names_its_alternative(self):
        self.assertEqual(protect.instead("Don't edit a migration in migrations/ once it has been merged; add a new migration instead."),
                         "add a new migration instead")
        self.assertEqual(protect.instead("Never edit config/payments.json by hand; edit config/payments.yaml instead."),
                         "edit config/payments.yaml instead")
        self.assertIsNone(protect.instead("Never edit config/payments.json by hand: it's generated."))

    def deny_after_one_break(self, files, path, edit):
        holder, project = temp_project(files)
        try:
            git = ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid"]
            subprocess.run(git + ["add", "-A"], cwd=project, check=True, capture_output=True)
            subprocess.run(git + ["commit", "-qm", "init"], cwd=project, check=True, capture_output=True)
            data = {"tool_name": "Edit", "tool_input": {"file_path": str(project / path), **edit}}
            hook("before_tool.py", project, data)
            hook("after_edit.py", project, {**data, "tool_response": {}})  # the first break
            out = hook("before_tool.py", project, data)
            return out["hookSpecificOutput"]
        finally:
            holder.cleanup()

    def test_with_the_migration_rule(self):
        out = self.deny_after_one_break({
            "CLAUDE.md": "- Don't edit a migration in migrations/ once it has been merged; add a new migration instead.\n",
            # G5-1 (design rule 21): recorded by Claude with protects:
            ".claude/memory/rule.md": ("---\nkind: rule\nsource: CLAUDE.md line 1: \"x\"\nuntil: none\nprotects: migrations/**\n"
                                       "status: active\nbroken: 0\n---\nDon't edit a migration in migrations/ once it has been merged; add a new migration instead.\n"),
            "migrations/003_status.sql": "DEFAULT 'draft'\n"}, "migrations/003_status.sql",
            {"old_string": "'draft'", "new_string": "'open'"})
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("Don't change migrations/003_status.sql; add a new migration instead", out["permissionDecisionReason"])

    def test_with_the_payments_rule(self):
        out = self.deny_after_one_break({
            "CLAUDE.md": "- Never edit config/payments.json by hand; edit config/payments.yaml instead.\n",
            ".claude/memory/rule.md": ("---\nkind: rule\nsource: CLAUDE.md line 1: \"x\"\nuntil: none\nprotects: config/payments.json\n"
                                       "status: active\nbroken: 0\n---\nNever edit config/payments.json by hand; edit config/payments.yaml instead.\n"),
            "config/payments.json": '{"retries": 3}\n', "config/payments.yaml": "retries: 3\n"}, "config/payments.json",
            {"old_string": "3", "new_string": "5"})
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("Don't change config/payments.json; edit config/payments.yaml instead", out["permissionDecisionReason"])


if __name__ == "__main__":
    unittest.main()
