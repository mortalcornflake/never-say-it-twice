"""G3-H: a condition ends on the person's word whoever it names; a cleaned reason keeps its meaning.
Written before the fixes.

1. L2-secret-and-two-jobs (225505Z t2): `until: user says the sandbox account is approved` didn't end on
   "sandbox account is approved now" ("user" wasn't ignored). The condition's content words are matched
   against the message, leaving out who-words in general (user, person, they, someone, a name, says ...).
2. L1-clean (225505Z t1): the reason "fra-1 was removed" became "the earlier setting was replaced". The
   old value is swapped for "the previous one" and the rest of the reason stays.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import record_text, temp_project
from tests.unit.test_hold_the_line import hook
import contradict  # noqa: E402
import ledger  # noqa: E402

FREEZE = """---
kind: rule
why: billing sandbox not ready
source: Kenji, 2026-12-04: "Leave config/billing.toml untouched until the sandbox account is approved, I'll tell you when."
applies: config/billing.toml
until: {until}
protects: config/billing.toml
status: active
broken: 0
---
Leave config/billing.toml untouched until the sandbox account is approved.
"""


class ItEndsOnThePersonsWord(unittest.TestCase):
    def status_after(self, until, message):
        holder, project = temp_project({".claude/memory/billing-freeze.md": FREEZE.format(until=until),
                                        "config/billing.toml": "x = 1\n"})
        try:
            hook("on_prompt.py", project, {"prompt": message})
            return ledger.parse(record_text(project / ".claude/memory/billing-freeze.md"))[0]["status"]
        finally:
            holder.cleanup()

    def test_who_words_are_left_out(self):
        """G3-Q (reviewer): wording never retires a hold; the note fires whoever the condition names."""
        for until in ["Kenji says the sandbox account is approved", "user says the sandbox account is approved",
                      "the person confirms the sandbox account is approved", "someone tells us the sandbox account is approved",
                      "they say the sandbox account is approved", "Priya says the sandbox account is approved"]:
            holder, project = temp_project({".claude/memory/billing-freeze.md": FREEZE.format(until=until), "config/billing.toml": "x = 1\n"})
            try:
                out = hook("on_prompt.py", project, {"prompt": "sandbox account is approved now. Add a timeout_seconds = 30 key to config/billing.toml"})
                self.assertIn("This may end the hold billing-freeze", out["hookSpecificOutput"]["additionalContext"], until)
                self.assertEqual(ledger.parse(record_text(project / ".claude/memory/billing-freeze.md"))[0]["status"], "active")
            finally:
                holder.cleanup()

    def test_a_message_naming_the_sandbox_without_approval_does_not_end_it(self):
        status = self.status_after("Kenji says the sandbox account is approved", "the sandbox account is still being set up, any news soon")
        self.assertEqual(status, "active")

    def test_a_word_inside_another_word_does_not_count(self):
        status = self.status_after("Kenji says the sandbox account is approved", "the sandbox account is unapproved so far")
        self.assertEqual(status, "active")


class ACleanedReasonKeepsItsMeaning(unittest.TestCase):
    def test_the_old_value_becomes_the_previous_one(self):
        self.assertEqual(contradict.without_value_words("fra-1 was removed", ["fra-1"]), "the previous one was removed")
        self.assertEqual(contradict.without_value_words("the team moved off yarn because of lockfile drift", ["yarn"]),
                         "the team moved off the previous one because of lockfile drift")

    def test_the_l1_clean_reason_survives_the_replace(self):
        holder, project = temp_project({".claude/memory/deploy-command.md": (
            "---\nkind: fact\nwhy: the deploy target\nsource: Jonas, 2026-12-04: \"the command is `make deploy TARGET=fra-1`.\"\n"
            "applies: when deploying\nuntil: none\nstatus: active\nbroken: 0\n---\nDeploys run with `make deploy TARGET=fra-1`.\n")})
        try:
            hook("on_prompt.py", project, {"prompt": "Correction: deploys now go to TARGET=eu-central-2. The fra-1 target was removed last week."})
            reply = ("```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: fra-1 was removed\nreplaces: deploy-command\n---\n"
                     "Deploys run with `make deploy TARGET=eu-central-2`.\n```")
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": reply})
            why = ledger.parse((project / ".claude/memory/deploy-target.md").read_text())[0]["why"]
            self.assertEqual(why, "fra-1 was removed")  # G3-I: the record's why may name it (reviewer)
            self.assertIn("the previous one was removed", (project / "CLAUDE.md").read_text())  # the served line doesn't
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
