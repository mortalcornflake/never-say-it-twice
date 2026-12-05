"""G3 Part B: Level 2 robustness. Written before the fixes.

B2 spotting: the standing instruction; natural reasons; judgements logged.
B3 plain-words until: matched against commits and merged branches since the record; retired on the
   person's word; a freeze it can't check says how to lift it; a retire block.
B4 task scopes: served "when deploying"; injected when a message or a Bash command matches.
B5 "0 failed" isn't a failure; learning keeps cd and preconditions; a shared hyphenated word doesn't
   retire an unrelated record.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import sys
import unittest

from tests.unit.helpers import record_text, SCRIPTS, temp_project
import contradict  # noqa: E402
import expire  # noqa: E402
import ledger  # noqa: E402
import on_prompt  # noqa: E402
import serve  # noqa: E402


def hook(script, project, data):
    done = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps({"session_id": "s", **data}),
                          capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"},
                          timeout=30)
    return json.loads(done.stdout) if done.stdout.strip() else None


def git(project, *args):
    subprocess.run(["git", "-c", "user.name=Maria", "-c", "user.email=m@example.invalid", *args], cwd=project,
                   check=True, capture_output=True)


def record(project, name, body, applies="everywhere", until="none", extra=""):
    path = project / ".claude/memory" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nkind: rule\nwhy: w\nsource: Maria, 2026-12-04: \"x\"\napplies: {applies}\nuntil: {until}\n{extra}"
                    f"status: active\nbroken: 0\n---\n{body}\n")
    return path


def status(path):
    return ledger.parse(record_text(path))[0]["status"]


# ---- B5 --------------------------------------------------------------------------------------------

class SharedWordsSurvive(unittest.TestCase):
    def test_a_correction_replaces_only_records_holding_the_old_value(self):
        holder, project = temp_project()
        try:
            budget = record(project, "pre-commit-budget", "Keep the pre-commit checks under 10 seconds.")
            yarn = record(project, "web-yarn", "Use yarn for anything in web/ (yarn build, yarn lint).")
            new = record(project, "web-pnpm", "Use pnpm for anything in web/.")
            words = "we're on pnpm now, not yarn. The pre-commit hook should run pnpm lint too."
            self.assertEqual(contradict.old_values(words), ["yarn"])
            contradict.replace_contradicted(project, new, words)
            self.assertEqual(status(budget), "active")
            self.assertEqual(status(yarn.parent / "history" / yarn.name), "replaced by web-pnpm")
        finally:
            holder.cleanup()

    def test_old_values_in_the_usual_wordings(self):
        self.assertEqual(contradict.old_values("Correction: deploys now go to TARGET=ams-2. The fra-1 target was removed."), ["fra-1"])
        self.assertEqual(contradict.old_values("use ams-2 instead of fra-1"), ["fra-1"])
        self.assertEqual(contradict.old_values("we no longer use npm"), ["npm"])


class ZeroFailedIsSuccess(unittest.TestCase):
    def test_zero_failed_output_is_not_a_failure(self):
        import after_bash
        self.assertFalse(after_bash.FAILED_OUTPUT.search("13 passed, 0 failed"))
        self.assertTrue(after_bash.FAILED_OUTPUT.search("0 passed, 1 failed"))
        self.assertTrue(after_bash.FAILED_OUTPUT.search("FAILED (errors=1)"))


class Goals(unittest.TestCase):
    def test_test_runners_with_underscores_and_colons_count_as_tests(self):
        import after_bash
        for command in ("python3 run_tests.py", "cd service && python3 run_tests.py", "python3 -m pytest tests/test_tax.py",
                        "npm run test:unit", "pnpm test"):
            self.assertEqual(after_bash.runners(command)[0], "tests", command)
        self.assertEqual(after_bash.runners("./scripts/devdb.sh start")[0], "run")


class LearnKeepsContext(unittest.TestCase):
    def test_the_working_command_keeps_its_cd_and_the_setup_run_before_it(self):
        holder, project = temp_project()
        try:
            run = lambda cmd, out, event="PostToolUse": hook("after_bash.py", project, {
                "hook_event_name": event, "tool_name": "Bash", "tool_input": {"command": cmd},
                **({"error": out} if event == "PostToolUseFailure" else {"tool_response": {"stdout": out, "stderr": ""}})})
            run("python3 service/run_tests.py", "Exit code 1\nModuleNotFoundError: No module named 'app'", "PostToolUseFailure")
            run("cd service && python3 run_tests.py", "ConnectionError: could not connect\n0 passed, 1 failed")
            run("./scripts/devdb.sh start", "dev database started")
            run("cd service && python3 run_tests.py", "13 passed, 0 failed")
            reason = hook("on_stop.py", project, {"stop_hook_active": False})["reason"]
            self.assertIn("- worked: `cd service && python3 run_tests.py`", reason)
            self.assertIn("after running: `./scripts/devdb.sh start`", reason)
            self.assertIn("- failed: `python3 service/run_tests.py`", reason)
        finally:
            holder.cleanup()


# ---- B3 --------------------------------------------------------------------------------------------

class PlainWordsUntil(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"web/src/dashboard.js": "x\n"})
        git(self.project, "checkout", "-q", "-b", "main")
        git(self.project, "add", "-A")
        git(self.project, "commit", "-qm", "init")
        git(self.project, "checkout", "-q", "-b", "dashboard-redesign")
        (self.project / "web/src/dashboard.js").write_text("y\n")
        git(self.project, "commit", "-qam", "Redesign the dashboard")
        git(self.project, "checkout", "-q", "main")
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.project, capture_output=True, text=True).stdout.strip()
        self.freeze = record(self.project, "dashboard-freeze", "Leave web/src/dashboard.js alone until the redesign is merged.",
                             applies="web/src/dashboard.js", until="the redesign is merged", extra=f"noted_at: {head}\n")

    def tearDown(self):
        self.holder.cleanup()

    def test_not_met_before_the_merge(self):
        self.assertEqual(expire.check(self.project), [])

    def test_met_after_the_merge_even_with_the_branch_deleted(self):
        git(self.project, "merge", "-q", "--no-edit", "dashboard-redesign")
        git(self.project, "branch", "-q", "-D", "dashboard-redesign")
        expire.check(self.project)
        self.assertTrue(status(self.freeze).startswith("retired (until met:"), status(self.freeze))

    def test_an_until_the_plugin_cannot_check_is_listed_and_ended_by_the_persons_word(self):
        path = record(self.project, "billing-freeze", "Leave config/billing.toml untouched until the sandbox account is approved.",
                      applies="config/billing.toml", until="the sandbox account is approved")
        self.assertIn("billing-freeze", serve.open_conditions(ledger.records(self.project)))
        hook("on_prompt.py", self.project, {"prompt": "the sandbox account isn't approved yet, sadly"})
        self.assertEqual(status(path), "active")
        out = hook("on_prompt.py", self.project, {"prompt": "sandbox account is approved now. Add a timeout key"})
        # G3-Q (reviewer): the plugin never retires from wording; it notes the hold, and Claude retires it
        self.assertIn("This may end the hold billing-freeze", out["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(status(path), "active")
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message":
             "```nsit-memory\nretire: billing-freeze\nwhy: the sandbox account is approved\n```"})
        self.assertTrue(status(path).startswith("retired"), status(path))

    def test_the_persons_word_ends_it_even_when_the_until_names_them(self):
        git(self.project, "config", "user.name", "Kenji")
        path = record(self.project, "billing-freeze", "Do not edit config/billing.toml until Kenji says the sandbox account is approved.",
                      applies="config/billing.toml", until="Kenji says the sandbox account is approved")
        out = hook("on_prompt.py", self.project, {"prompt": "sandbox account is approved now. Add a `timeout_seconds = 30` key to config/billing.toml"})
        self.assertIn("This may end the hold billing-freeze", out["hookSpecificOutput"]["additionalContext"])  # Kenji left out
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message":
             "```nsit-memory\nretire: billing-freeze\nwhy: the sandbox account is approved\n```"})
        self.assertTrue(status(path).startswith("retired"), status(path))
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {"file_path": str(self.project / "config/billing.toml")}})
        self.assertNotIn("permissionDecision", (out or {}).get("hookSpecificOutput", {}))

    def test_a_freeze_it_cannot_check_says_how_to_lift_it(self):
        record(self.project, "billing-freeze", "Leave config/billing.toml untouched until the sandbox account is approved.",
               applies="config/billing.toml", until="the sandbox account is approved")
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {"file_path": str(self.project / "config/billing.toml")}})
        reason = out["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertIn("can't check", reason)
        self.assertIn("say so", reason)

    def test_a_retire_block_ends_a_record(self):
        path = record(self.project, "billing-freeze", "Leave config/billing.toml untouched until the sandbox account is approved.",
                      until="the sandbox account is approved")
        reply = "Done.\n```nsit-memory\nretire: billing-freeze\nwhy: the person said the sandbox account is approved\n```"
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": reply})
        self.assertTrue(status(path).startswith("retired (the person said the sandbox account is approved"))


# ---- B2 --------------------------------------------------------------------------------------------

class Standing(unittest.TestCase):
    def test_session_start_gives_the_standing_instruction_with_who_and_when(self):
        holder, project = temp_project()
        try:
            git(project, "config", "user.name", "Maria")
            for source in ("startup", "compact"):
                text = hook("on_start.py", project, {"source": source})["hookSpecificOutput"]["additionalContext"]
                self.assertIn("```nsit-memory", text)
                self.assertIn("Maria", text)
                self.assertIn("small talk", text)
                self.assertIn("not yet", text)  # the person's conditions and timing are kept with the memory
                self.assertLess(len(text), 1750)  # G4-H: + forbids: and narrows: (was 1500)
        finally:
            holder.cleanup()

    def test_natural_reasons_fire_the_cheap_check(self):
        for message in ("We agreed the API returns snake_case. The mobile app expects it.",
                        "Anything under service/app/billing/invoices/ has to use integer math only. Tax has been off by a cent before and that's why.",
                        "Whenever you touch the pre-commit checks, keep them under 10 seconds. Anything slower makes people skip them.",
                        "For anything in config/, don't put real tokens in the toml files, they read from the environment."):
            self.assertTrue(on_prompt.spot(message)[0], message)
        for message in ("thanks, looks good", "what's in service/app/billing/invoices?", "deploy to staging please",
                        "can you give me a rundown of web/src? just a few lines"):
            self.assertFalse(on_prompt.spot(message)[0], message)

    def test_blocks_and_asks_are_logged_with_the_cue_result(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "We agreed the API returns snake_case. The mobile app expects it."})
            hook("on_stop.py", project, {"stop_hook_active": False})
            reply = "```nsit-memory\ntopic: api case\nkind: decision\nwhy: the mobile app expects it\n---\nThe API returns snake_case.\n```"
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": reply})
            log = [json.loads(l) for l in (project / ".claude/never-say-it-twice/judgements.jsonl").read_text().splitlines()]
            self.assertEqual([e["event"] for e in log], ["ask", "block"])
            self.assertTrue(all("cue" in e for e in log))
        finally:
            holder.cleanup()


# ---- B4 --------------------------------------------------------------------------------------------

class TaskScope(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project()
        record(self.project, "deploy-checks", "Run the tests first and check that migrations/ has no uncommitted changes.",
               applies="when deploying")

    def tearDown(self):
        self.holder.cleanup()

    def test_served_with_when_deploying_in_plain_words(self):
        serve.regenerate(self.project)
        self.assertIn("applies when deploying", (self.project / "CLAUDE.md").read_text())

    def test_injected_when_the_message_or_a_bash_command_matches_the_task(self):
        out = hook("on_prompt.py", self.project, {"prompt": "deploy to staging please"})
        self.assertIn("Run the tests first", out["hookSpecificOutput"]["additionalContext"])
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "tool_input": {"command": "./scripts/deploy.sh staging"}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")  # G3-F: the steps' one reminder
        self.assertIn("Run the tests first", out["hookSpecificOutput"]["permissionDecisionReason"])
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "tool_input": {"command": "./scripts/deploy.sh staging"}})
        self.assertIn("Run the tests first", out["hookSpecificOutput"]["additionalContext"])
        self.assertIsNone(hook("on_prompt.py", self.project, {"prompt": "add a Rollback paragraph to the docs"}))


if __name__ == "__main__":
    unittest.main()
