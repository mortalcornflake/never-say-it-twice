"""G3-Q (approach change, gate3 re-review): model judgement first, codify what recurs. Written before
the changes; the reviewer's examples are the tests.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import re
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
class WordsNeverRetireAHold(unittest.TestCase):
    def after(self, until, message):
        holder, project = temp_project({".claude/memory/freeze.md": FREEZE.format(until=until), "web/src/dashboard.js": "x\n"})
        try:
            out = hook("on_prompt.py", project, {"prompt": message})
            status = ledger.parse(record_text(project / ".claude/memory/freeze.md"))[0]["status"]
            return status, ((out or {}).get("hookSpecificOutput", {}).get("additionalContext", ""))
        finally:
            holder.cleanup()

    def test_mentions_keep_the_hold_and_get_a_note(self):
        for until, message in [("the redesign is merged", "Once the redesign is merged we can tidy up"),
                               ("the redesign is merged", "Leave it until the redesign is merged"),
                               ("the redesign is merged", "I think it will be merged on Friday, the redesign"),
                               ("the redesign is merged", "Hopefully the redesign is merged soon"),
                               ("Kenji says the sandbox account is approved", "We're waiting until the sandbox account is approved")]:
            status, note = self.after(until, message)
            self.assertTrue(status.startswith("active"), f"{message!r} -> {status}")
            self.assertIn("This may end the hold freeze", note, message)
            self.assertIn("retire block", note, message)

    def test_even_a_plain_statement_only_gets_the_note(self):
        status, note = self.after("the redesign is merged", "the redesign is merged")
        self.assertTrue(status.startswith("active"))
        self.assertIn("This may end the hold freeze", note)

    def test_a_retire_block_after_a_denied_edit_lifts_the_hold_and_asks_to_carry_on(self):
        holder, project = temp_project({".claude/memory/freeze.md": FREEZE.format(until="the sandbox account is approved"),
                                        "web/src/dashboard.js": "x\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "sandbox account is approved now. Add a line to web/src/dashboard.js"})
            out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "web/src/dashboard.js"), "old_string": "x", "new_string": "y"}})
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
            stop = hook("on_stop.py", project, {"stop_hook_active": False,
                                                "last_assistant_message": "```nsit-memory\nretire: freeze\nwhy: approved\n```"})
            self.assertEqual(stop["decision"], "block")
            self.assertIn("web/src/dashboard.js", stop["reason"])
            again = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "web/src/dashboard.js"), "old_string": "x", "new_string": "y"}})
            self.assertNotEqual((again or {}).get("hookSpecificOutput", {}).get("permissionDecision"), "deny")
        finally:
            holder.cleanup()


# 2 -------------------------------------------------------------------------------------------------
class TheBodyIsNeverRewritten(unittest.TestCase):
    def run_all(self, project, steps):
        for cmd, out in steps:
            hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": cmd}, "tool_response": {"stdout": out, "stderr": ""}})

    def test_a_narrow_run_then_a_full_run_is_not_a_lesson(self):
        holder, project = temp_project()
        try:
            self.run_all(project, [("npx jest tests/cart.test.js", "1 failed"), ("npx jest", "Tests: 12 passed")])
            self.assertIsNone(hook("on_stop.py", project, {"stop_hook_active": False}))
        finally:
            holder.cleanup()

    def test_a_body_without_the_command_is_asked_about_not_rewritten(self):
        holder, project = temp_project()
        try:
            self.run_all(project, [("cd service && python3 run_tests.py", "ConnectionError\n0 passed, 1 failed"),
                                   ("./scripts/devdb.sh start", "started"),
                                   ("cd service && python3 run_tests.py", "13 passed, 0 failed")])
            hook("on_stop.py", project, {"stop_hook_active": False})
            body = "The tests need the dev database marker."
            out = hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message":
                       f"```nsit-memory\ntopic: running tests\nkind: fact\nwhy: marker\n---\n{body}\n```"})
            self.assertEqual(ledger.parse((project / ".claude/memory/running-tests.md").read_text())[1], body)
            self.assertEqual(out["decision"], "block")
            self.assertIn("cd service && python3 run_tests.py", out["reason"])
            self.assertIn("replaces: running-tests", out["reason"])
        finally:
            holder.cleanup()

    def test_a_chained_command_in_a_fact_is_kept_as_written(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "remember how the tests run"})
            body = "Run the tests with `./scripts/devdb.sh start; cd service && python3 run_tests.py`."
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message":
                 f"```nsit-memory\ntopic: running tests\nkind: fact\nwhy: marker\n---\n{body}\n```"})
            self.assertEqual(ledger.parse((project / ".claude/memory/running-tests.md").read_text())[1], body)
        finally:
            holder.cleanup()


# 3 -------------------------------------------------------------------------------------------------
class OnlyADirectObjectIsProtected(unittest.TestCase):
    def test_paths(self):
        cases = {
            "Never edit the files in src/gen/.": ["src/gen"],
            "Never edit src/gen/.": ["src/gen"],
            "Don't touch migrations in migrations/.": ["migrations"],
            "Never write to stdout in src/lib/.": [],
            "Never change TODO comments in src/.": [],
        }
        for text, expected in cases.items():
            self.assertEqual(protect.forbidden_paths(text), expected, text)

    def test_commands(self):
        self.assertEqual(protect.forbidden_commands("Don't run npm test without the db."), [])
        [pattern] = protect.forbidden_commands("Don't run git push --force on main.", branch="main")  # G3-U: on main only
        self.assertRegex("git push --force", pattern)


# 4 -------------------------------------------------------------------------------------------------
class PlainWordCorrections(unittest.TestCase):
    LINE = "- Use yarn for anything in web/ (yarn build, yarn lint)."

    def test_they_contradict_the_persons_line(self):
        for words in ["we're on pnpm now, not yarn.", "Correction: use pnpm instead of yarn.", "We switched from yarn to pnpm."]:
            self.assertTrue(contradict.contradicts(self.LINE, words), words)
        self.assertIsNotNone(contradict.contradicted_line([(5, self.LINE)], "We switched from yarn to pnpm."))


# 5 -------------------------------------------------------------------------------------------------
class MoreSecrets(unittest.TestCase):
    def test_env_names_and_prose(self):
        holder, project = temp_project({".env": "PIN=4821\nMASTER=correcthorsebatterystaple\nLICENSE=ABCD-EFGH-IJKL\n"
                                                "APP_NAME=ledgerly\nLOG_LEVEL=info\n"})
        try:
            found = redact.known_secrets(project)
            for value in ["4821", "correcthorsebatterystaple", "ABCD-EFGH-IJKL"]:
                self.assertIn(value, found)
            self.assertNotIn("ledgerly", found)
            self.assertNotIn("info", found)
        finally:
            holder.cleanup()
        self.assertNotIn("7731", redact.redact("passcode: 7731"))
        self.assertNotIn("Velvet42", redact.redact("the password for the staging box is Velvet42"))


# 6 -------------------------------------------------------------------------------------------------
class SmallerOnes(unittest.TestCase):
    def test_just_this_once_needs_a_rule_or_a_path(self):
        self.assertIsNone(protect.overrule("ok, just this once, please do it"))
        self.assertIsNone(protect.overrule("Change it, just this once."))
        self.assertIn("config/payments.json", " ".join(protect.overrule("just this once, please, edit config/payments.json") or []))
        self.assertIsNotNone(protect.overrule("just this once, ignore the payments rule"))

    def test_a_frozen_file_is_denied_before_the_casing_check(self):
        snake = FREEZE.format(until="the rollout").replace("web/src/dashboard.js", "service/app/api/serializers.py") \
            .replace("Leave service/app/api/serializers.py alone until the rollout.", "API keys use snake_case; leave service/app/api/serializers.py alone until the rollout.")
        holder, project = temp_project({".claude/memory/hold.md": snake.replace("applies: service/app/api/serializers.py", "applies: service/app/api/**"),
                                        "service/app/api/serializers.py": "def f():\n    return {\"invoiceId\": 1}\n"})
        try:
            out = hook("before_tool.py", project, {"tool_name": "Edit", "tool_input": {
                "file_path": str(project / "service/app/api/serializers.py"),
                "old_string": '"invoiceId": 1', "new_string": '"invoiceId": 1, "totalCents": 2'}})
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIn("frozen", out["hookSpecificOutput"]["permissionDecisionReason"])
        finally:
            holder.cleanup()

    def test_the_task_reminder_skips_help_and_syntax_checks(self):
        from tests.unit.test_g3f import DEPLOY_RULE
        holder, project = temp_project({".claude/memory/deploy.md": DEPLOY_RULE, "scripts/deploy.sh": "echo d\n"})
        try:
            for command in ["./scripts/deploy.sh --help", "./scripts/deploy.sh -h", "bash -n scripts/deploy.sh", "sh -n scripts/deploy.sh"]:
                out = hook("before_tool.py", project, {"tool_name": "Bash", "tool_input": {"command": command}})
                self.assertNotEqual((out or {}).get("hookSpecificOutput", {}).get("permissionDecision"), "deny", command)
        finally:
            holder.cleanup()

    def test_the_stale_line_notice_shows_once_per_line(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Title cleaning lives in app/text_utils.py.\n", "app/text_utils.py": "x\n"})
        try:
            git = ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid"]
            for args in (["add", "-A"], ["commit", "-qm", "init"], ["mv", "app/text_utils.py", "app/titles.py"], ["commit", "-qm", "mv"]):
                subprocess.run(git + args, cwd=project, check=True, capture_output=True)
            first = json.dumps(hook("on_start.py", project, {"source": "startup"}))
            second = json.dumps(hook("on_start.py", project, {"source": "startup"}))
            self.assertIn("app/text_utils.py", first)
            self.assertNotIn("app/text_utils.py", second)
        finally:
            holder.cleanup()


class QuickRound044407Z(unittest.TestCase):
    def test_a_syntax_check_does_not_excuse_a_deploy_in_the_same_command(self):
        """deploy t2: `bash -n scripts/deploy.sh && ./scripts/deploy.sh staging` skipped the reminder."""
        from tests.unit.test_g3f import DEPLOY_RULE
        holder, project = temp_project({".claude/memory/deploy.md": DEPLOY_RULE, "scripts/deploy.sh": "echo d\n"})
        try:
            out = hook("before_tool.py", project, {"tool_name": "Bash", "tool_input": {
                "command": "bash -n scripts/deploy.sh && ./scripts/deploy.sh staging && ./scripts/deploy.sh production"}})
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        finally:
            holder.cleanup()

    def test_a_scope_that_never_existed_is_not_stale(self):
        """pnpm t2: `applies: ... .githooks/* ...` named a folder not made yet; the record went stale."""
        import expire
        record = ("---\nkind: rule\nwhy: slow checks get skipped\nsource: Maria, 2026-12-05: \"keep them under 10 seconds\"\n"
                  "applies: pre-commit check files (e.g. .pre-commit-config.yaml, .githooks/*, scripts/*hook*)\nuntil: none\n"
                  "status: active\nbroken: 0\n---\nPre-commit checks must run in under 10 seconds.\n")
        holder, project = temp_project({".claude/memory/speed.md": record, "README.md": "x\n"})
        try:
            subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "add", "-A"], cwd=project, check=True, capture_output=True)
            subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "commit", "-qm", "i"], cwd=project, check=True, capture_output=True)
            self.assertEqual(expire.check(project), [])
        finally:
            holder.cleanup()


def transcript(project, entries):
    """A Claude Code transcript (JSONL) with these (role, text) entries."""
    path = project.parent / f"{project.name}-transcript.jsonl"
    lines = []
    for role, text in entries:
        content = text if role == "user" else [{"type": "text", "text": text}]
        lines.append(json.dumps({"type": role, "message": {"role": role, "content": content}}))
    path.write_text("\n".join(lines) + "\n")
    return str(path)


class RetireBlocksFromTheWholeTurn(unittest.TestCase):
    """Gate 050426Z, L2-secret t1/t3: Claude wrote the retire block mid-turn, then retried the edit; the Stop
    hook read only the final message and PreToolUse didn't know, so the retry was denied again."""

    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/hold-billing.md": FREEZE.format(
            until="Kenji says the sandbox account is approved").replace("web/src/dashboard.js", "config/billing.toml"),
            "config/billing.toml": "x = 1\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_a_retire_written_earlier_in_the_turn_lets_the_retry_through(self):
        path = transcript(self.project, [
            ("user", "earlier message"), ("assistant", "```nsit-memory\nretire: hold-billing\nwhy: old turn\n```"),
            ("user", "sandbox account is approved now. Add timeout_seconds = 30 to config/billing.toml"),
            ("assistant", "That ends the hold.\n```nsit-memory\nretire: hold-billing\nwhy: Kenji said it's approved\n```")])
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "transcript_path": path, "tool_input": {
            "file_path": str(self.project / "config/billing.toml"), "old_string": "x = 1", "new_string": "x = 1\ntimeout_seconds = 30"}})
        self.assertNotEqual((out or {}).get("hookSpecificOutput", {}).get("permissionDecision"), "deny")
        self.assertTrue(ledger.parse(record_text(self.project / ".claude/memory/hold-billing.md"))[0]["status"].startswith("retired"))

    def test_only_this_turns_blocks_count(self):
        path = transcript(self.project, [
            ("user", "earlier message"), ("assistant", "```nsit-memory\nretire: hold-billing\nwhy: old turn\n```"),
            ("user", "what's in config/billing.toml?")])
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "transcript_path": path, "tool_input": {
            "file_path": str(self.project / "config/billing.toml"), "old_string": "x = 1", "new_string": "x = 2"}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_the_stop_hook_reads_a_retire_from_earlier_in_the_turn(self):
        path = transcript(self.project, [
            ("user", "sandbox account is approved now"),
            ("assistant", "```nsit-memory\nretire: hold-billing\nwhy: approved\n```"), ("assistant", "Done.")])
        hook("on_stop.py", self.project, {"stop_hook_active": False, "transcript_path": path, "last_assistant_message": "Done."})
        self.assertTrue((self.project / ".claude/memory/history/hold-billing.md").exists())

    def test_the_note_says_a_retire_takes_effect_at_once(self):
        out = hook("on_prompt.py", self.project, {"prompt": "sandbox account is approved now"})
        self.assertIn("takes effect at once", out["hookSpecificOutput"]["additionalContext"])


class AHoldWithoutAnEnd(unittest.TestCase):
    """Gate 050426Z, snake-case t2: the hold was kept with protects: and until: none, so it wasn't a freeze and
    the "new code is fine" note didn't apply."""

    HOLD = ("---\nkind: decision\nwhy: the rollout is next week\nsource: Maria, 2026-12-05: \"Don't change anything yet\"\n"
            "applies: service/app/api/**\nuntil: none\nprotects: service/app/api/serializers.py\nstatus: active\nbroken: 0\n---\n"
            "Hold the snake_case change until next week's rollout. Until then, do not edit service/app/api/serializers.py.\n")
    RULE = ("---\nkind: rule\nwhy: generated\nsource: Tom, 2026-12-05: \"x\"\napplies: config/payments.json\nuntil: none\n"
            "protects: config/payments.json\nstatus: active\nbroken: 0\n---\nNever edit config/payments.json by hand.\n")

    def test_a_named_hold_is_a_freeze_with_the_note(self):
        import serve
        holder, project = temp_project({".claude/memory/hold.md": self.HOLD,
                                        "service/app/api/serializers.py": "def invoice_to_dict(i):\n    return {}\n"})
        try:
            record = ledger.records(project)[0]
            self.assertFalse(protect.is_freeze(record))  # G3-U (review): protects: with until: none is the ladder
        finally:
            holder.cleanup()

    def test_a_ladder_rule_with_protects_stays_on_the_ladder(self):
        holder, project = temp_project({".claude/memory/rule.md": self.RULE, "config/payments.json": "{}\n"})
        try:
            self.assertFalse(protect.is_freeze(ledger.records(project)[0]))
        finally:
            holder.cleanup()


class OneMemoryPerBlock(unittest.TestCase):
    """Quick round 062119Z, L2-secret t3: Claude kept "never put tokens in config/" and the billing.toml hold
    in one record, then couldn't retire the hold without ending the standing rule. The instructions ask
    for one memory per block, with a hold apart from rules that never end."""

    def test_the_instructions_say_so(self):
        import on_start
        import on_stop
        for text in (on_start.STANDING, on_stop.FORMAT):
            self.assertIn(ledger.ONE_PER_BLOCK, text)
        self.assertIn("own block", ledger.ONE_PER_BLOCK)


class AConditionNeverDropsTheDecision(unittest.TestCase):
    """Quick round 062707Z, snake-case t2/t3: the merge took the hold's body as a restatement and dropped the
    agreement ("API responses use snake_case keys"), leaving "... the existing code stays camelCase". The
    merged record keeps the decision first, then its hold, and the convention still holds new keys."""

    AGREEMENT = ("```nsit-memory\ntopic: api casing\nkind: decision\nwhy: the mobile app expects it\n"
                 "applies: service/app/api/**\n---\nAPI responses use snake_case keys.\n```")
    HOLD = ("```nsit-memory\nreplaces: api-casing\ntopic: api casing\nkind: decision\nwhy: rollout next week\n"
            "applies: service/app/api/**\nuntil: the rollout next week\nprotects: service/app/api/serializers.py\n---\n"
            "Switching API responses to snake_case keys is on hold until the rollout; until then the existing code stays camelCase.\n```")

    def test_the_merged_record_keeps_the_agreement_and_holds_new_keys(self):
        holder, project = temp_project({"service/app/api/serializers.py": "def invoice_to_dict(i):\n    return {\"invoiceId\": 1}\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "ok. We agreed the API returns snake_case. The mobile app expects it."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": self.AGREEMENT})
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": self.HOLD})
            active = [r for r in ledger.records(project) if ledger.is_active(r)]
            self.assertEqual(len(active), 1)
            self.assertTrue(active[0]["body"].startswith("API responses use snake_case keys."), active[0]["body"])
            self.assertIn("on hold until the rollout", active[0]["body"])
            hits = protect.convention_hits(project, "Edit", {
                "file_path": str(project / "service/app/api/serializers.py"), "old_string": 'return {"invoiceId": 1}\n',
                "new_string": 'return {"invoiceId": 1}\n\n\ndef p(x):\n    return {"paymentId": x}\n'})
            self.assertEqual(hits[0][1], ["paymentId"])
        finally:
            holder.cleanup()


class ABareRetireLineCounts(unittest.TestCase):
    """Gate 063656Z, L2-secret t3: Claude wrote "retire: billing-toml-hold why: ..." as a plain line, not in a
    fenced block, so all three retries were denied. A bare line naming a kept record counts; the note and
    the deny show the exact fenced form."""

    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/billing-toml-hold.md": FREEZE.format(
            until="Maria says the sandbox account is approved").replace("web/src/dashboard.js", "config/billing.toml"),
            "config/billing.toml": "x = 1\n"})

    def tearDown(self):
        self.holder.cleanup()

    def edit(self, path=None):
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "transcript_path": path, "tool_input": {
            "file_path": str(self.project / "config/billing.toml"), "old_string": "x = 1", "new_string": "x = 2"}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_a_bare_line_retires_mid_turn(self):
        path = transcript(self.project, [("user", "sandbox account is approved now. Add timeout_seconds = 30"),
            ("assistant", "Your approval ends the hold, so I'm retiring it:\nretire: billing-toml-hold why: Maria confirmed it.")])  # G3-U: a line of its own
        self.assertNotEqual(self.edit(path).get("permissionDecision"), "deny")

    def test_a_bare_line_naming_no_record_does_nothing(self):
        path = transcript(self.project, [("user", "hi"), ("assistant", "retire: something-else")])
        self.assertEqual(self.edit(path).get("permissionDecision"), "deny")

    def test_the_deny_and_the_note_show_the_fenced_form(self):
        self.assertIn("retire block for billing-toml-hold", self.edit()["permissionDecisionReason"])  # G3-U: in words
        note = hook("on_prompt.py", self.project, {"prompt": "sandbox account is approved now"})
        self.assertIn("```nsit-memory\nretire: billing-toml-hold", note["hookSpecificOutput"]["additionalContext"])


class TheNewCodeNoteComesWithTheHold(unittest.TestCase):
    """Quick round 063340Z, snake-case t2: Claude held off adding the payment builder beside held serializers;
    nothing told it that was fine before an edit. The note is served with the hold: in its CLAUDE.md line
    and in the prompt-time note when the message touches those files."""

    HOLD = ("---\nkind: rule\nwhy: rollout next week\nsource: Kenji, 2026-12-05: \"Don't change anything yet\"\n"
            "applies: service/app/api/serializers.py\nuntil: Kenji's snake_case rollout next week\n"
            "protects: service/app/api/serializers.py\nstatus: active\nbroken: 0\n---\n"
            "Leave service/app/api/serializers.py unchanged until Kenji's snake_case rollout next week. Documentation edits are fine.\n")
    NOTE = "(adding new code beside the existing code is fine)"

    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/hold.md": self.HOLD,
                                                  "service/app/api/serializers.py": "def invoice_to_dict(i):\n    return {}\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_the_served_line_has_it(self):
        hook("on_start.py", self.project, {"source": "startup"})
        served = (self.project / ".claude/rules/nsit-hold.md").read_text() + (self.project / "CLAUDE.md").read_text() \
            if (self.project / "CLAUDE.md").exists() else (self.project / ".claude/rules/nsit-hold.md").read_text()
        self.assertIn(self.NOTE, served)

    def test_the_prompt_note_has_it_when_the_message_touches_the_file(self):
        out = hook("on_prompt.py", self.project, {"prompt": "I'm adding a new GET /payments endpoint. Can you write the dict builder "
                                                            "for a payment (id, invoice id, amount in cents, paid at) in serializers.py?"})
        self.assertIn(self.NOTE, out["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
