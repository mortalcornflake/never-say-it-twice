"""L1-clean (Haiku sessions, 171926Z): the new target was kept with `replaces: CLAUDE.md line 15`. Line 15 was
inside the plugin's own section (its header; the fra-1 record was on line 16), so the old record stayed active
and both targets were served. Tests written before the fix.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
import ledger  # noqa: E402
import serve  # noqa: E402

PERSON = ("# notes-api\n\nA small notes service.\n\n## Commands\n\n- Docs live in `docs/`.\n\n"
          "The on-call channel is #ops.\n")  # 9 lines, as in the fixture
FRA = ("---\nkind: rule\nwhy: not stated by the person\nsource: Jonas, 2026-12-05: \"the command is `make deploy TARGET=fra-1`\"\n"
       "applies: when deploying\nuntil: none\nstatus: active\nbroken: 0\n---\nFor deploys of this project, run `make deploy TARGET=fra-1`.\n")
DOCS = ("---\nkind: fact\nwhy: w\nsource: Jonas, 2026-12-05: \"docs are built with mkdocs\"\napplies: when changing docs\n"
        "until: none\nstatus: active\nbroken: 0\n---\nBuild the docs with `mkdocs build --strict`.\n")
KNOWN = {"who": "Jonas", "when": "2026-12-05", "words": "deploys now go to TARGET=ams-2"}


def new_target(replaces):
    return ("topic: deploy target\nkind: fact\nwhy: the fra-1 target was removed last week\n"
            "source: Jonas, 2026-12-05: \"deploys now go to TARGET=ams-2. The fra-1 target was removed last week.\"\n"
            f"applies: when deploying\nuntil: none\nreplaces: {replaces}\n---\n"
            "For deploys of this project, run `make deploy TARGET=ams-2`. The fra-1 target was removed, so do not use it.\n")


def served_lines(project):
    return {n: l for n, l in enumerate((project / "CLAUDE.md").read_text().splitlines(), 1)}


class AServedLineIsTheRecordShownThere(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": PERSON, ".claude/memory/deploy-command.md": FRA})
        serve.regenerate(self.project)

    def tearDown(self):
        self.holder.cleanup()

    def active(self):
        return sorted(r["id"] for r in ledger.records(self.project) if ledger.is_active(r))

    def test_the_misses_own_sequence(self):
        lines = served_lines(self.project)
        self.assertIn("START", "START" if ledger.START in lines.values() else "")
        self.assertNotIn("fra-1", lines[15])  # the header line, one off from the record's line
        path = ledger.save_record(self.project, new_target("CLAUDE.md line 15"), KNOWN)
        serve.regenerate(self.project)
        self.assertEqual(self.active(), ["deploy-target"])
        replaces = ledger.parse(path.read_text())[0].get("replaces", "")
        self.assertNotIn("CLAUDE.md", replaces)  # not left for the own-line path
        self.assertIn("deploy-command", replaces)  # a normal correction: the old record, in history
        self.assertNotIn("fra-1`", (self.project / "CLAUDE.md").read_text())

    def test_the_exact_served_line(self):
        number = next(n for n, l in served_lines(self.project).items() if "fra-1" in l)
        ledger.save_record(self.project, new_target(f"CLAUDE.md line {number}"), KNOWN)
        self.assertEqual(self.active(), ["deploy-target"])

    def test_a_line_outside_the_section_stays_on_the_own_line_path(self):
        path = ledger.save_record(self.project, new_target("CLAUDE.md line 7"), KNOWN)
        self.assertEqual(ledger.parse(path.read_text())[0].get("replaces"), "CLAUDE.md line 7")
        self.assertIn("deploy-command", self.active())  # not retired by the hook: the person's line goes through Edit


class ADriftedOrMissingLineNeverRetiresTheWrongRecord(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": PERSON, ".claude/memory/deploy-command.md": FRA,
                                                  ".claude/memory/docs-build.md": DOCS})
        serve.regenerate(self.project)

    def tearDown(self):
        self.holder.cleanup()

    def active(self):
        return sorted(r["id"] for r in ledger.records(self.project) if ledger.is_active(r))

    def test_a_line_that_does_not_exist(self):
        path = ledger.save_record(self.project, new_target("CLAUDE.md line 400"), KNOWN)
        self.assertIn("docs-build", self.active())
        self.assertIsNotNone(path)

    def test_a_drifted_line_on_an_unrelated_record(self):
        number = next(n for n, l in served_lines(self.project).items() if "mkdocs" in l)
        ledger.save_record(self.project, new_target(f"CLAUDE.md line {number}"), KNOWN)
        self.assertIn("docs-build", self.active())  # the docs record is not the deploy target

    def test_a_section_line_with_no_record_and_nothing_related(self):
        unrelated = new_target("CLAUDE.md line 14").replace("deploy target", "log level").replace(
            "applies: when deploying", "applies: everywhere").replace("`make deploy TARGET=ams-2`", "LOG_LEVEL=info")
        ledger.save_record(self.project, unrelated, KNOWN)
        self.assertEqual(self.active(), ["deploy-command", "docs-build", "log-level"])


if __name__ == "__main__":
    unittest.main()
