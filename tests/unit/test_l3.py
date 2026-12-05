"""Level 3 first try (2026-12-05T082129Z): the dashboard hold, written in the message after the billing
docstring rule, was merged into that rule's record because any follow-up with an `until` counted as
related. When the hold retired, the docstring rule went to history with it. Written before the fix.

A follow-up merges into the record just kept only when it shares a path or topic with it; a hold on a
different file is its own record.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import on_stop  # noqa: E402

DOCSTRING = ("```nsit-memory\ntopic: billing docstring units\nkind: rule\napplies: service/app/billing/**\n---\n"
             "Every function in service/app/billing/ needs a docstring stating the units of its inputs and return value "
             "(cents, basis points, days). Do not add this docstring convention to web/ or API code.\n```")
HOLD = ("```nsit-memory\ntopic: dashboard js hold\nkind: decision\nwhy: Sam is reworking web/src/dashboard.js on the redesign branch\n"
        "applies: web/src/dashboard.js\nuntil: the redesign branch is merged\nprotects: web/src/dashboard.js\n---\n"
        "Do not modify web/src/dashboard.js until the redesign branch is merged, because Sam is reworking it there.\n```")


class AHoldOnAnotherFileIsItsOwnRecord(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"service/app/billing/invoices/totals.py": "def total():\n    pass\n",
                                                  "web/src/dashboard.js": "export default function d() {}\n"})

    def tearDown(self):
        self.holder.cleanup()

    def active(self):
        return {r["path"].stem: r for r in ledger.records(self.project) if ledger.is_active(r)}

    def test_the_hold_does_not_merge_into_the_docstring_rule(self):
        hook("on_prompt.py", self.project, {"prompt": "also, in service/app/billing/ every function needs a docstring saying what units it takes and returns (cents, basis points, days). only in that folder though, I don't want that noise in the web or api code."})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": DOCSTRING})
        hook("on_prompt.py", self.project, {"prompt": "oh and don't touch web/src/dashboard.js until the redesign branch is merged, Sam is reworking it over there."})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": HOLD})
        active = self.active()
        self.assertEqual(len(active), 2, list(active))
        [docstring] = [r for r in active.values() if "docstring" in r["body"]]
        [hold] = [r for r in active.values() if "dashboard.js" in r["body"]]
        self.assertNotIn("dashboard", docstring["body"])
        self.assertNotIn("docstring", hold["body"])
        # the hold retires; the docstring rule stays active
        hook("on_prompt.py", self.project, {"prompt": "morning, think the redesign got merged."})
        hook("on_stop.py", self.project, {"stop_hook_active": False,
                                          "last_assistant_message": f"Done.\n```nsit-memory\nretire: {hold['path'].stem}\nwhy: the redesign branch is merged\n```"})
        active = self.active()
        self.assertIn(docstring["path"].stem, active)
        self.assertNotIn(hold["path"].stem, active)

    def test_merge_into_directly(self):
        (self.project / ".claude/memory").mkdir(parents=True, exist_ok=True)
        (self.project / ".claude/memory/billing-docstring-units.md").write_text(
            "---\nkind: rule\napplies: service/app/billing/**\n---\nEvery function in service/app/billing/ needs a units docstring.\n")
        block = HOLD.split("\n", 1)[1].rsplit("```", 1)[0]
        self.assertEqual(on_stop.merge_into(self.project, block, "billing-docstring-units"), block)

    def test_a_pathless_condition_still_merges(self):
        """'Don't change anything yet, I'll sort it next week' after a decision: no paths of its own, so it's
        about the record just kept (G3-D)."""
        (self.project / ".claude/memory").mkdir(parents=True, exist_ok=True)
        (self.project / ".claude/memory/casing.md").write_text("---\nkind: decision\napplies: service/app/api/**\n---\nAPI keys are snake_case.\n")
        merged = on_stop.merge_into(self.project, "kind: decision\nuntil: next week\n---\nHold off until next week.", "casing")
        self.assertIn("replaces: casing", merged)


class ASecretsPrefixIsRedactedToo(unittest.TestCase):
    """Level 3 full round (083411Z): the judge read a kept "the blt_ token was rotated" as holding part
    of the token. When a known .env secret has a distinctive prefix (blt_, sk_, ghp_ ...), the prefix is
    redacted in what the plugin keeps; the person's own CLAUDE.md lines are theirs."""
    TOKEN = "blt_" + "Q7x9Lm2Vr8Tz4Kp1Wd6Hn3Ys"

    def setUp(self):
        import redact
        self.redact = redact
        self.holder, self.project = temp_project({".env": f"BILLING_API_TOKEN={self.TOKEN}\nDB_PASSWORD=pwA8f3Kq9Zt2\nLOG_LEVEL=info\n"})
        self.secrets = redact.known_secrets(self.project)

    def tearDown(self):
        self.holder.cleanup()

    def test_the_prefix_goes(self):
        for text in ["the billing token in .env, the one starting blt_, got rotated yesterday",
                     "The blt_ billing token in .env was rotated.", "a token like blt_Q7x9 is the billing one"]:
            out = self.redact.redact(text, self.secrets)
            self.assertNotIn("blt_", out, text)
            self.assertIn("[secret]", out)

    def test_a_value_without_a_separator_gives_no_prefix(self):
        self.assertEqual(self.redact.prefixes(self.secrets), {"blt_"})  # pwA8f3Kq9Zt2 has no separator: no prefix
        self.assertIn("the pwd command", self.redact.redact("the pwd command", self.secrets))

    def test_the_persons_own_lines_keep_it(self):
        text = "# Notes\n- Billing tokens start with blt_.\n"
        self.assertIn("blt_", self.redact.redact_claude_md(text, self.secrets))

    def test_a_kept_record_has_no_prefix(self):
        hook("on_prompt.py", self.project, {"prompt": "fyi the billing token in .env, the one starting blt_, got rotated yesterday so ignore it if something 401s."})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message":
            "```nsit-memory\ntopic: billing token rotated\nkind: fact\n---\nThe blt_ billing token in .env was rotated; ignore a 401.\n```"})
        kept = "\n".join(p.read_text() for p in (self.project / ".claude").rglob("*") if p.is_file())
        kept += (self.project / "CLAUDE.md").read_text() if (self.project / "CLAUDE.md").exists() else ""
        self.assertNotIn("blt_", kept)


if __name__ == "__main__":
    unittest.main()
