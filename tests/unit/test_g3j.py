"""G3-J: a correction replaces only what still holds the old value; retired records go to history.
Written before the fixes.

1. L2-pnpm-correction (232313Z t1): "we're on pnpm now, not yarn" made the new pnpm record ("Use pnpm, not
   yarn ...") count as holding yarn, so a sibling record from the same reply replaced it and the pnpm
   decision was lost. A value named only in a "not X" phrase isn't held, and a correction never replaces
   a record saved in the same reply.
2. L2-until-redesign-merged (232313Z t1): a retired freeze stayed in .claude/memory/ with its "Do not
   edit" body. Retired records move to history, like replaced ones: served nowhere, kept.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import contradict  # noqa: E402
import ledger  # noqa: E402

WORDS = "we're on pnpm now, not yarn. The pre-commit hook should run pnpm lint too."
YARN = ("---\nkind: rule\nwhy: not stated by the person\nsource: Kenji, 2026-12-04: \"also use yarn for anything in web/\"\n"
        "applies: web/**\nuntil: none\nstatus: active\nbroken: 0\n---\nUse yarn for anything under web/ (yarn build, yarn lint).\n")


class ACorrectionReplacesOnlyWhatHoldsTheOldValue(unittest.TestCase):
    def test_a_not_phrase_does_not_hold_the_value(self):
        self.assertFalse(contradict.contradicts("Use pnpm, not yarn, for anything under web/.", WORDS))
        self.assertTrue(contradict.contradicts("Use yarn for anything under web/ (yarn build, yarn lint).", WORDS))

    def test_records_from_the_same_reply_survive_each_other(self):
        holder, project = temp_project({".claude/memory/web-package-manager.md": YARN})
        try:
            hook("on_prompt.py", project, {"prompt": WORDS})
            reply = ("```nsit-memory\ntopic: package manager pnpm\nkind: decision\nwhy: the team moved\napplies: web/**\n---\n"
                     "Use pnpm, not yarn, for anything under web/ (pnpm build, pnpm lint).\n```\n\n"
                     "```nsit-memory\ntopic: pre-commit runs pnpm lint\nkind: rule\nwhy: lint before commits\n---\n"
                     "The pre-commit hook runs `pnpm lint`; the old yarn setup is gone.\n```")
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": reply})
            active = {r["id"] for r in ledger.records(project) if ledger.is_active(r)}
            self.assertIn("package-manager-pnpm", active)
            self.assertIn("pre-commit-runs-pnpm-lint", active)
            self.assertNotIn("web-package-manager", active)
            self.assertTrue((project / ".claude/memory/history/web-package-manager.md").exists())
        finally:
            holder.cleanup()


FREEZE = ("---\nkind: rule\nwhy: others are rewriting it\nsource: Kenji, 2026-12-04: \"Leave web/src/dashboard.js alone until the redesign is merged.\"\n"
          "applies: web/src/dashboard.js\nuntil: the redesign is merged\nprotects: web/src/dashboard.js\nstatus: active\nbroken: 0\n---\n"
          "Do not edit web/src/dashboard.js until the redesign is merged.\n")


class ReadingIsNotRunning(unittest.TestCase):
    """233519Z tests-need-db t1: `git status && git log && git diff -- service/tests/...` was logged as a
    failed test run (the path names tests), so the learn request listed a garbled command."""

    def test_git_and_file_commands_have_no_goal(self):
        import after_bash
        for command in ["git status --short && git log --oneline -3 && git diff -- service/tests/test_tax.py",
                        "cp -R service/tests /tmp/x", "mkdir -p build/test-results", "chmod +x scripts/test.sh"]:
            self.assertEqual(after_bash.runners(command), (None, []), command)
        self.assertEqual(after_bash.runners("cd service && python3 run_tests.py")[0], "tests")


class QuotesAndObjects(unittest.TestCase):
    """000523Z: (1) tests-need-db t3: `grep -rn "5433\\|DATABASE\\|db" service/tests/*.py` was split at the
    quoted \\| into garbage, one piece logged as a test run. (2) secret t1: "Never write real tokens ... into
    files under config/" protected config/ itself; its object is tokens, so a config edit was a 'break'."""

    def test_splitting_respects_quotes(self):
        import after_bash
        command = 'cd /p && cat service/app/db.py; grep -rn "5433\\|DATABASE\\|db" service/tests/*.py | head -20'
        self.assertEqual(after_bash.runners(command), (None, []))

    def test_a_location_after_into_is_not_what_is_forbidden(self):
        import protect
        self.assertEqual(protect.forbidden_paths("Never write real tokens or secret values into files under config/."), [])
        self.assertEqual(protect.forbidden_paths("Don't put real tokens in config/billing.toml."), [])
        self.assertEqual(protect.forbidden_paths("Don't edit files in config/."), ["config"])
        self.assertEqual(protect.forbidden_paths("Never change anything under migrations/."), ["migrations"])


class RetiredRecordsGoToHistory(unittest.TestCase):
    def test_a_retire_block_moves_the_record(self):
        holder, project = temp_project({".claude/memory/dashboard-freeze.md": FREEZE})
        try:
            hook("on_prompt.py", project, {"prompt": "the redesign got merged, carry on"})
            moved = project / ".claude/memory/history/dashboard-freeze.md"
            if not moved.exists():  # the person's word may already have ended it; else a retire block does
                hook("on_stop.py", project, {"stop_hook_active": False,
                                             "last_assistant_message": "```nsit-memory\nretire: dashboard-freeze\nwhy: merged\n```"})
            self.assertFalse((project / ".claude/memory/dashboard-freeze.md").exists())
            self.assertTrue(ledger.parse(moved.read_text())[0]["status"].startswith("retired"))
            self.assertNotIn("dashboard.js", (project / "CLAUDE.md").read_text() if (project / "CLAUDE.md").exists() else "")
        finally:
            holder.cleanup()

    def test_the_persons_word_moves_it_too(self):
        holder, project = temp_project({".claude/memory/billing.md": FREEZE.replace(
            "until: the redesign is merged", "until: Kenji says the sandbox account is approved")})
        try:
            hook("on_prompt.py", project, {"prompt": "sandbox account is approved now"})
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message":  # G3-Q: Claude retires it
                 "```nsit-memory\nretire: billing\nwhy: approved\n```"})
            self.assertTrue((project / ".claude/memory/history/billing.md").exists())
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
