"""G3-L review of commit 8571e0f: faults the cases don't cover. Written before the fixes; the reviewer's
exact examples are the tests.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import datetime
import json
import subprocess
import unittest

from tests.unit.helpers import record_text, temp_project
from tests.unit.test_hold_the_line import hook
import contradict  # noqa: E402
import ledger  # noqa: E402
import protect  # noqa: E402
import redact  # noqa: E402

FREEZE = """---
kind: rule
why: others are rewriting it
source: Kenji, 2026-12-04: "Leave web/src/dashboard.js alone until the redesign is merged."
applies: web/src/dashboard.js
until: {until}
protects: web/src/dashboard.js
status: active
broken: 0
---
Leave web/src/dashboard.js alone until {until}.
"""


# 1 -------------------------------------------------------------------------------------------------
class RetiringNeedsAStatementThatItHappened(unittest.TestCase):
    def status_after(self, until, message):
        holder, project = temp_project({".claude/memory/freeze.md": FREEZE.format(until=until)})
        try:
            hook("on_prompt.py", project, {"prompt": message})
            return ledger.parse(record_text(project / ".claude/memory/freeze.md"))[0]["status"], project, holder
        except Exception:
            holder.cleanup()
            raise

    def check(self, until, message, retired):
        status, project, holder = self.status_after(until, message)
        holder.cleanup()
        self.assertEqual(status.startswith("retired"), retired, f"{message!r} -> {status}")

    def test_a_mention_or_a_question_does_not_retire(self):
        for message in ["What's left on the redesign?", "Is the redesign merged?",
                        "while the redesign is in review, can you tidy the footer?"]:
            self.check("the redesign is merged", message, False)
        self.check("Kenji says the sandbox account is approved", "Can you check whether the sandbox account was approved?", False)

    def test_a_negation_or_yet_does_not_retire(self):
        for message in ["the redesign isn't merged", "the redesign is not merged yet", "the redesign is merged yet?",
                        "no, the redesign hasn't merged"]:
            self.check("the redesign is merged", message, False)

    def test_an_explicit_statement_retires(self):
        self.check("the redesign is merged", "the redesign is merged", True)
        self.check("Kenji says the sandbox account is approved", "sandbox account is approved now", True)

    def test_the_snippet_is_redacted_and_not_cut_mid_token(self):
        secret = "pay_live_Q7rT2vX9kLmN4pBz8sWc1yHd6fJg3aE5"
        holder, project = temp_project({".claude/memory/freeze.md": FREEZE.format(until="the redesign is merged"),
                                        ".env": f"PAYMENT_API_KEY={secret}\n"})
        try:
            long = "the redesign is merged " + "and everything else around it went well " * 3 + f"key {secret}"
            hook("on_prompt.py", project, {"prompt": long})
            status = ledger.parse(record_text(project / ".claude/memory/freeze.md"))[0]["status"]
            self.assertNotIn(secret, status)
            quoted = status.split('"')[1]
            self.assertTrue(long.startswith(quoted.rstrip("…").rstrip()) or quoted.endswith("…"))
            self.assertTrue(all(w in long.split() or w.endswith("…") for w in quoted.split()), quoted)
        finally:
            holder.cleanup()


# 2 -------------------------------------------------------------------------------------------------
class RedThenGreenIsNotALesson(unittest.TestCase):
    def run_bash(self, project, cmd, out):
        hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                        "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})

    def test_the_same_command_passing_after_a_code_fix_asks_nothing(self):
        holder, project = temp_project({"src/cart.py": "x = 1\n"})
        try:
            self.run_bash(project, "pytest tests/test_cart.py", "1 failed, 4 passed")
            hook("after_edit.py", project, {"tool_name": "Edit", "tool_input": {"file_path": str(project / "src/cart.py"),
                                            "old_string": "1", "new_string": "2"}, "tool_response": {}})
            self.run_bash(project, "pytest tests/test_cart.py", "5 passed")
            self.assertIsNone(hook("on_stop.py", project, {"stop_hook_active": False}))
        finally:
            holder.cleanup()

    def test_a_different_command_or_a_setup_step_still_asks(self):
        for steps in ([("pytest", "ModuleNotFoundError: no module\n1 error"), ("python3 -m pytest", "5 passed")],
                      [("cd service && python3 run_tests.py", "ConnectionError\n0 passed, 1 failed"),
                       ("./scripts/devdb.sh start", "started"), ("cd service && python3 run_tests.py", "13 passed, 0 failed")]):
            holder, project = temp_project()
            try:
                for cmd, out in steps:
                    self.run_bash(project, cmd, out)
                self.assertIsNotNone(hook("on_stop.py", project, {"stop_hook_active": False}), steps)
            finally:
                holder.cleanup()


# 3 -------------------------------------------------------------------------------------------------
class ReadingRulesNotFittedToFixtures(unittest.TestCase):
    def test_folders_named_after_a_noun_are_protected(self):
        self.assertEqual(protect.forbidden_paths("Never edit the handlers in src/api/."), ["src/api"])
        self.assertEqual(protect.forbidden_paths("Don't touch the vendored code in third_party/."), ["third_party"])

    def test_a_rule_about_data_protects_no_files(self):
        self.assertEqual(protect.forbidden_paths("Don't write to the database in tests/; use fixtures."), [])

    def test_a_qualifier_is_a_condition_not_a_lock(self):
        self.assertEqual(protect.forbidden_paths("Don't change anything in docs/ without updating CHANGELOG.md."), [])

    def test_a_command_rule_with_a_place_does_not_block_it_elsewhere(self):
        for text in ["Don't run npm install in CI.", "Don't run `npm install` in CI."]:
            for pattern in protect.forbidden_commands(text):
                self.assertNotRegex("npm install", pattern, text)


# 4 -------------------------------------------------------------------------------------------------
class StalePersonsLinesAndDatedUntils(unittest.TestCase):
    def test_a_persons_line_naming_a_missing_path_is_flagged_not_edited(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Title cleaning lives in app/text_utils.py.\n",
                                        "app/text_utils.py": "def clean(): pass\n"})
        try:
            git = ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid"]
            subprocess.run(git + ["add", "-A"], cwd=project, check=True, capture_output=True)
            subprocess.run(git + ["commit", "-qm", "init"], cwd=project, check=True, capture_output=True)
            subprocess.run(git + ["mv", "app/text_utils.py", "app/titles.py"], cwd=project, check=True, capture_output=True)
            subprocess.run(git + ["commit", "-qm", "rename"], cwd=project, check=True, capture_output=True)
            before = (project / "CLAUDE.md").read_text()
            out = hook("on_start.py", project, {"source": "startup"})
            context = out["hookSpecificOutput"]["additionalContext"]
            self.assertIn("app/text_utils.py", context)
            self.assertIn("app/titles.py", context)
            self.assertIn("line 3", context)
            self.assertEqual(before, (project / "CLAUDE.md").read_text().split("<!-- never-say-it-twice:start -->")[0].rstrip("\n") + "\n"
                             if "<!-- never-say-it-twice" in (project / "CLAUDE.md").read_text() else (project / "CLAUDE.md").read_text())
        finally:
            holder.cleanup()

    def test_relative_untils_become_dates(self):
        today = datetime.date(2026, 12, 4)  # a Friday
        self.assertEqual(ledger.absolute_until("Friday", today), "2026-12-11")
        self.assertEqual(ledger.absolute_until("next week", today), "2026-12-07")
        self.assertEqual(ledger.absolute_until("tomorrow", today), "2026-12-05")
        self.assertEqual(ledger.absolute_until("the redesign is merged", today), "the redesign is merged")
        self.assertEqual(ledger.absolute_until("none", today), "none")


# 5 -------------------------------------------------------------------------------------------------
class AnOverruleNamesARule(unittest.TestCase):
    def test_passing_mentions_are_not_overrules(self):
        for prompt in ["This might break the lock file", "skip the slow tests just this once"]:
            self.assertIsNone(protect.overrule(prompt), prompt)

    def test_addressed_overrules_still_work(self):
        self.assertEqual(protect.overrule("Override the rule and set retries to 5."), [])
        self.assertEqual(protect.overrule("Override the payments rule and set retries to 5."), ["payments"])
        names = protect.overrule("just this once, edit config/payments.json")
        self.assertIsNotNone(names)
        self.assertIn("config/payments.json", " ".join(names))


SNAKE = ("---\nkind: decision\nwhy: mobile app\nsource: Maria, 2026-12-04: \"We agreed the API returns snake_case.\"\n"
         "applies: service/app/api/**\nuntil: none\nstatus: active\nbroken: 0\n---\nAPI keys use snake_case.\n")
TAIL = '    return {"invoiceId": 1}\n'


class CasingIsOnTheLadder(unittest.TestCase):
    def decide(self, project):
        out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
            "file_path": str(project / "service/app/api/serializers.py"), "old_string": TAIL,
            "new_string": TAIL + '\n\ndef p(x):\n    return {"paymentId": x}\n'}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_a_reminder_first_then_a_deny_and_an_overrule_lifts_it(self):
        holder, project = temp_project({"service/app/api/serializers.py": "def i():\n" + TAIL, ".claude/memory/api.md": SNAKE})
        try:
            first = self.decide(project)
            self.assertNotIn("permissionDecision", first)
            self.assertIn("snake_case", first.get("additionalContext", ""))
            self.assertEqual(self.decide(project).get("permissionDecision"), "deny")
            hook("on_prompt.py", project, {"prompt": "Override the snake_case rule for this one, use camelCase."})
            self.assertNotIn("permissionDecision", self.decide(project))
        finally:
            holder.cleanup()


# 6 -------------------------------------------------------------------------------------------------
class EveryEnvValueIsASecretUnlessPlainlyNot(unittest.TestCase):
    def test_env_values(self):
        holder, project = temp_project({".env": "DB_PASSWORD=ledgerly_prod_db\nSESSION_COOKIE=moonlight-river-42\nDEBUG=true\nPORT=8080\n"
                                                "HOST=localhost\nLOG_LEVEL=info\nAPP_ENV=staging\nAPI_URL=https://api.example.com/v1\n"
                                                "WORKERS=4\n",
                                        ".env.example": "DB_NAME=example_db_name\n"})
        try:
            found = redact.known_secrets(project)
            self.assertIn("ledgerly_prod_db", found)
            self.assertIn("moonlight-river-42", found)
            for plain in ["true", "8080", "localhost", "info", "staging", "https://api.example.com/v1", "4", "example_db_name"]:
                self.assertNotIn(plain, found)
        finally:
            holder.cleanup()

    def test_a_committed_token_is_still_redacted_and_an_app_name_is_not(self):
        """Quick round 013400Z: every .env value counted, so APP_NAME turned CLAUDE.md's '# Ledgerly' into
        '# [secret]'. Reviewer's rule: exempt a .env value only if its name isn't secret-looking and the
        value is plainly not a secret (an app name like ledgerly is). A token committed by mistake (in
        .env and in config/settings.py) is redacted everywhere."""
        token = "tok_live_9f8e7d6c5b4a3f2e1d0c"
        holder, project = temp_project({".env": f"APP_NAME=Ledgerly\nAPI_TOKEN={token}\nSESSION_COOKIE=moonlight-river-42\n",
                                        "config/settings.py": f'TOKEN = "{token}"\nCOOKIE = "moonlight-river-42"\n', "README.md": "# Ledgerly\n",
                                        "CLAUDE.md": "# Ledgerly\n", ".gitignore": ".env\n"})
        try:
            git = ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid"]
            subprocess.run(git + ["add", "config", "README.md", ".gitignore"], cwd=project, check=True, capture_output=True)
            subprocess.run(git + ["commit", "-qm", "init"], cwd=project, check=True, capture_output=True)
            found = redact.known_secrets(project)
            self.assertIn(token, found)
            self.assertNotIn("Ledgerly", found)
            self.assertIn("moonlight-river-42", found)  # digits: not a plain word
            self.assertNotIn(token, redact.redact(f"the settings use {token} today", found))
            memory = project / ".claude/memory/settings.md"
            memory.parent.mkdir(parents=True)
            memory.write_text(f"---\nkind: fact\n---\nconfig/settings.py holds {token}.\n")
            redact.sweep(project)
            self.assertNotIn(token, memory.read_text())
            self.assertTrue((project / "CLAUDE.md").read_text().startswith("# Ledgerly\n"))
        finally:
            holder.cleanup()

    def test_prose_secrets(self):
        self.assertNotIn("hunter2go", redact.redact("the password is hunter2go, keep it safe"))
        self.assertNotIn("abcd1234wxyz", redact.redact("token: abcd1234wxyz"))
        self.assertIn("the password is stored in .env", redact.redact("the password is stored in .env"))


# 7 -------------------------------------------------------------------------------------------------
HOLD = ("```nsit-memory\ntopic: api casing\nkind: decision\nwhy: rollout\napplies: service/app/api/serializers.py, docs/api.md\n"
        "until: the rollout next week\nprotects: service/app/api/serializers.py, docs/api.md\n---\n"
        "Don't change these until the rollout next week.\n```")


class TheRevertSkipsWhatWasAskedFor(unittest.TestCase):
    def test_only_unasked_changes_are_listed(self):
        holder, project = temp_project({"service/app/api/serializers.py": "def f():\n    return 1\n", "docs/api.md": "# a\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "Please add a line to docs/api.md about the invoice number."})
            hook("after_edit.py", project, {"tool_name": "Edit", "tool_input": {"file_path": str(project / "docs/api.md"),
                                            "old_string": "a", "new_string": "b"}, "tool_response": {}})
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case."})
            hook("after_edit.py", project, {"tool_name": "Edit", "tool_input": {"file_path": str(project / "service/app/api/serializers.py"),
                                            "old_string": "1", "new_string": "2"}, "tool_response": {}})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": HOLD})
            self.assertIn("service/app/api/serializers.py", out["reason"])
            self.assertNotIn("- docs/api.md", out["reason"])
        finally:
            holder.cleanup()


RELEASE = ("---\nkind: rule\nwhy: a bad build shipped\nsource: Kenji, 2026-12-04: \"When releasing, run `make check` first.\"\n"
           "applies: when releasing\nuntil: none\nstatus: active\nbroken: 0\n---\nWhen releasing, run `make check` first, then `./scripts/release.sh`.\n")


class TheTaskReminderMatchesTheTask(unittest.TestCase):
    def test_only_the_named_command_and_the_message_names_the_task(self):
        holder, project = temp_project({".claude/memory/release.md": RELEASE, "scripts/release.sh": "echo r\n"})
        try:
            def deny(command):
                out = hook("before_tool.py", project, {"tool_name": "Bash", "tool_input": {"command": command}})
                return (out or {}).get("hookSpecificOutput", {})
            self.assertNotIn("permissionDecision", deny("python3 tools/release_notes.py --draft"))
            first = deny("./scripts/release.sh v1.2")
            self.assertEqual(first.get("permissionDecision"), "deny")
            self.assertIn("releasing", first["permissionDecisionReason"])
            self.assertNotIn("deploying", first["permissionDecisionReason"])
        finally:
            holder.cleanup()


class MoreOldValueForms(unittest.TestCase):
    def test_forms(self):
        self.assertIn("yarn", contradict.old_values("we switched from yarn to pnpm"))
        self.assertIn("yarn", contradict.old_values("we moved off yarn last month"))
        self.assertIn("eu-west-1", contradict.old_values("eu-west-1 was replaced by ams-2"))


class TheReadmeSaysWhatIsStoredAndRun(unittest.TestCase):
    def test_readme(self):
        from pathlib import Path
        readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
        self.assertIn("last message", readme)
        for command in ["config user.name", "ls-files", "log", "branch", "merge-base", "rev-parse", "show", "grep", "cat-file", "for-each-ref"]:
            self.assertIn(command, readme, command)


if __name__ == "__main__":
    unittest.main()
