"""G3-U (second gate3 re-review). Written before the fixes; the reviewer's examples are the tests.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import unittest

from tests.unit.helpers import record_text, temp_project
from tests.unit.test_hold_the_line import hook
from tests.unit.test_review2 import transcript
import contradict  # noqa: E402
import ledger  # noqa: E402
import protect  # noqa: E402
import redact  # noqa: E402
import serve  # noqa: E402


# 1 -------------------------------------------------------------------------------------------------
class EnvIsAnAllowList(unittest.TestCase):
    ENV = ("DB_PW=swordfish\nWIFI=letmein\nUNLOCK=opensesame\nADMIN_PHRASE=bluemonkey\nOTP=123456\n"
           "DB_HOST=db.internal\nAPI_PORT=8080\nSTATUS_URL=https://status.example.com/health\nLOG_LEVEL=info\n"
           "NODE_ENV=production\nAPP_ENV=staging\nAPP_NAME=ledgerly\nREGION=eu-west-1\nTZ=Europe/Berlin\n"
           "HTTP_TIMEOUT=30\nCACHE_ENABLED=true\nDB_URL=" + "postgres://admin" + ":" + "hunter22" + "@db.internal/app\n")

    def test_only_harmless_names_with_fitting_values_stay_plain(self):
        holder, project = temp_project({".env": self.ENV})
        try:
            found = redact.known_secrets(project)
            for value in ["swordfish", "letmein", "opensesame", "bluemonkey", "123456"]:
                self.assertIn(value, found)
            for value in ["db.internal", "8080", "https://status.example.com/health", "info", "production", "staging",
                          "ledgerly", "eu-west-1", "Europe/Berlin", "30", "true"]:
                self.assertNotIn(value, found)
            self.assertIn("postgres://admin" + ":" + "hunter22" + "@db.internal/app", found)  # a URL with credentials isn't harmless
        finally:
            holder.cleanup()

    def test_secret_names(self):
        for name in ["DB_PW", "ADMIN_PHRASE", "RESET_CODE", "OTP"]:
            self.assertTrue(redact.SECRET_NAME.search(name), name)

    def test_prose(self):
        for text, secret in [("the password to the db is Gr8tPass", "Gr8tPass"), ("use Tr0ub4dor as the password", "Tr0ub4dor"),
                             ("my pass is s3cr3tz", "s3cr3tz"), ("pw is hunter2x", "hunter2x"),
                             ("credentials are admin:Zebra77", "Zebra77")]:
            self.assertNotIn(secret, redact.redact(text), text)

    def test_message_json_keeps_only_redacted_words(self):
        holder, project = temp_project({".env": "DB_PW=swordfish\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "the db password is swordfish and my pass is s3cr3tz, remember the db is postgres"})
            stored = json.loads((project / ".claude/never-say-it-twice/message.json").read_text())
            text = json.dumps(stored)
            self.assertNotIn("swordfish", text)
            self.assertNotIn("s3cr3tz", text)
            self.assertLessEqual(set(stored), {"session", "since", "who", "when", "words", "own_line", "own_hash", "own_new"})
        finally:
            holder.cleanup()


# 2 -------------------------------------------------------------------------------------------------
class NoStopwordIsAnOldValue(unittest.TestCase):
    def test_prepositions_and_short_words_are_never_old_values(self):
        self.assertNotIn("in", contradict.old_values("From now on, put new helpers in lib/, not in utils/, because utils is legacy."))
        self.assertNotIn("before", contradict.old_values("hold the deploy for now, not before Friday"))
        for value in contradict.old_values("not to, not at, not on, not ok"):
            self.assertGreaterEqual(len(value), 3, value)

    def test_the_persons_line_and_records_are_left_alone(self):
        words = "From now on, put new helpers in lib/, not in utils/, because utils is legacy."
        lines = [(1, "# notes"), (3, "- Tests live in tests/ and run in CI.")]
        self.assertIsNone(contradict.contradicted_line(lines, words))
        self.assertFalse(contradict.contradicts("Keep fixtures in tests/fixtures/.", words))

    def test_a_hold_does_not_retire_the_deploy_rule(self):
        self.assertFalse(contradict.contradicts("Run the tests and check migrations before deploying.",
                                                "hold the deploy for now, not before Friday"))


# 3 -------------------------------------------------------------------------------------------------
FREEZE = ("---\nkind: decision\nwhy: sandbox\nsource: Maria, 2026-12-05: \"leave it\"\napplies: config/billing.toml\n"
          "until: Maria says the sandbox account is approved\nprotects: config/billing.toml\nstatus: active\nbroken: 0\n---\n"
          "Leave config/billing.toml alone until the sandbox account is approved.\n")


class ARetireIsABlockOrALineOfItsOwn(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/billing-hold.md": FREEZE, "config/billing.toml": "x = 1\n"})

    def tearDown(self):
        self.holder.cleanup()

    def edit(self, assistant):
        path = transcript(self.project, [("user", "is the sandbox approved?"), ("assistant", assistant)])
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "transcript_path": path, "tool_input": {
            "file_path": str(self.project / "config/billing.toml"), "old_string": "x = 1", "new_string": "x = 2"}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_a_line_of_its_own_counts(self):
        self.assertNotEqual(self.edit("That ends it.\nretire: billing-hold\nwhy: approved").get("permissionDecision"), "deny")

    def test_inside_a_sentence_or_conditional_it_does_not(self):
        for text in ["I'll write retire: billing-hold once you confirm.", "retire: billing-hold if they confirm it",
                     "When it's approved I can retire: billing-hold.", "I won't retire: billing-hold yet",
                     "retire: billing-hold when the account could be approved"]:
            self.assertEqual(self.edit(text).get("permissionDecision"), "deny", text)

    def test_the_deny_explains_in_words(self):
        reason = self.edit("nothing yet")["permissionDecisionReason"]
        self.assertNotIn("```nsit-memory", reason)
        self.assertIn("retire block", reason)


# 4 -------------------------------------------------------------------------------------------------
class BranchPlacesAreConditions(unittest.TestCase):
    def test_rebase_on_shared_branches_is_not_banned_everywhere(self):
        self.assertEqual(protect.forbidden_commands("Don't run git rebase on shared branches."), [])

    def test_push_force_on_main_applies_on_main_only(self):
        self.assertEqual(protect.forbidden_commands("Don't run git push --force on main.", branch="feature-x"), [])
        [pattern] = protect.forbidden_commands("Don't run git push --force on main.", branch="main")
        self.assertRegex("git push --force", pattern)


# 5 -------------------------------------------------------------------------------------------------
class ProtectsWithoutAnEndIsTheLadder(unittest.TestCase):
    def test_not_a_freeze(self):
        holder, project = temp_project({".claude/memory/r.md": FREEZE.replace("until: Maria says the sandbox account is approved", "until: none")})
        try:
            self.assertFalse(protect.is_freeze(ledger.records(project)[0]))
        finally:
            holder.cleanup()

    def test_the_new_code_note_only_for_holds_on_specific_existing_code(self):
        holder, project = temp_project({"src/gen/api.py": "def a():\n    pass\n", "service/serializers.py": "def f():\n    pass\n"})
        try:
            def line(text):
                path = project / ".claude/memory/x.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                return serve.line_for(ledger.records(project)[0])
            NOTE = "(adding new code beside the existing code is fine)"
            hold = ("---\nkind: decision\nwhy: rollout\nsource: M, 2026-12-05: \"x\"\napplies: service/serializers.py\n"
                    "until: the rollout\nprotects: service/serializers.py\nstatus: active\nbroken: 0\n---\nLeave service/serializers.py as it is until the rollout.\n")
            self.assertIn(NOTE, line(hold))
            generated = hold.replace("service/serializers.py", "src/gen/").replace("Leave src/gen/ as it is until the rollout.",
                                                                               "Never edit src/gen/ by hand: it's generated.")
            self.assertNotIn(NOTE, line(generated))
            self.assertNotIn(NOTE, line(hold.replace("until: the rollout", "until: none")))  # the ladder, not a hold
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
