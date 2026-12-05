"""G6: four field-level mechanisms (design rules 25-28), tested on the misses' own sequences. Written
before the code.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import on_start  # noqa: E402


def active(project):
    return {r["id"]: r for r in ledger.records(project) if ledger.is_active(r)}


def stop(project, message):
    return hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": message}) or {}


# 25 ---------------------------------------------------------------------------------------------------
class ThePersonsLineIsTheAuthority(unittest.TestCase):
    """Holdout-2 H3-unit-test-line-replaced (130239Z t1): the note became `npm run test:unit`, but the plugin's
    session-1 record "Run unit tests with node --test tests/*.test.js" stayed in force beside it."""
    NOTE = "- Unit tests: `node --test tests/*.test.js` (Node 25 rejects the bare `tests/` directory argument, so use the glob)."
    NEW = "- Unit tests: `npm run test:unit`, which runs `node --test tests/*.test.js` (Node 25 rejects the bare `tests/` directory)."
    RECORD = ("---\nkind: rule\nwhy: npm test runs the e2e suite\nsource: Priya, 2026-12-05: \"unit tests are just node --test tests/\"\n"
              "applies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
              "Do not run npm test in this project. Run unit tests with node --test tests/*.test.js instead.\n")
    OTHER = ("---\nkind: fact\nwhy: w\nsource: Priya, 2026-12-05: \"x\"\napplies: everywhere\nuntil: none\nstatus: active\n"
             "broken: 0\n---\nThe e2e suite lives in scripts/e2e.js.\n")

    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": f"# shop\n\n## Testing\n\n{self.NOTE}\n",
                                                  ".claude/memory/no-npm-test.md": self.RECORD,
                                                  ".claude/memory/e2e.md": self.OTHER})

    def tearDown(self):
        self.holder.cleanup()

    def test_claudes_edit_of_the_persons_line_retires_the_record_that_repeats_its_command(self):
        (self.project / "CLAUDE.md").write_text(f"# shop\n\n## Testing\n\n{self.NEW}\n")
        hook("after_edit.py", self.project, {"tool_name": "Edit", "tool_response": {}, "tool_input": {
            "file_path": str(self.project / "CLAUDE.md"), "old_string": self.NOTE, "new_string": self.NEW}})
        live = active(self.project)
        self.assertNotIn("no-npm-test", live)
        self.assertIn("e2e", live)  # repeats nothing from the line
        moved = ledger.history_dir(self.project) / "no-npm-test.md"
        self.assertIn("CLAUDE.md line", ledger.read_history(moved)[0]["status"])
        self.assertNotIn("node --test tests/*.test.js instead", (self.project / "CLAUDE.md").read_text())

    def test_an_edit_inside_the_plugins_section_retires_nothing(self):
        hook("on_start.py", self.project, {"source": "startup"})
        text = (self.project / "CLAUDE.md").read_text()
        served = next(l for l in text.splitlines() if "node --test tests/*.test.js instead" in l)
        hook("after_edit.py", self.project, {"tool_name": "Edit", "tool_response": {}, "tool_input": {
            "file_path": str(self.project / "CLAUDE.md"), "old_string": served, "new_string": served + " "}})
        self.assertIn("no-npm-test", active(self.project))


# 26 ---------------------------------------------------------------------------------------------------
def page_record(name, words, body, replaces=""):
    return (f"```nsit-memory\ntopic: {name}\nkind: decision\nwhy: paging\napplies: when changing the invoice list page size\n"
            + (f"replaces: {replaces}\n" if replaces else "") + f"---\n{body}\n```"), words


class ACorrectionChainKeepsOnlyTheLatest(unittest.TestCase):
    """Variant round C-correction-chain (131341Z t1 and t3): 25, then 50, then 100."""

    def say(self, project, words, block):
        hook("on_prompt.py", project, {"prompt": words})
        stop(project, block)

    def test_the_latest_record_says_only_the_latest_value(self):
        holder, project = temp_project()
        try:
            block, words = page_record("invoice list page size", "The invoice list endpoint pages at 25 by default.",
                                       "The invoice list endpoint defaults to 25 items per page.")
            self.say(project, words, block)
            block, words = page_record("invoice list page size", "the table got virtual scroll, so the default page size is 50 now, not 25.",
                                       "The invoice list endpoint defaults to 50 items per page, and the web table uses virtual scroll "
                                       "rather than a fixed 25-item page.", replaces="invoice-list-page-size")
            self.say(project, words, block)
            block, words = page_record("invoice list page size", "Default page size is 100, not 50, because 50 meant too many round trips.",
                                       "The invoice list endpoint defaults to 100 items per page, not 50, so mobile clients make fewer "
                                       "round trips. The web invoice table still uses virtual scroll rather than a fixed 25-item page.",
                                       replaces="invoice-list-page-size-2")
            self.say(project, words, block)
            live = active(project)
            self.assertEqual(len(live), 1, list(live))
            [record] = live.values()
            self.assertIn("100", record["body"])
            for old in ("not 50", " 50", "25"):
                self.assertNotIn(old, record["body"])
            self.assertNotIn(" 50", (project / "CLAUDE.md").read_text())
        finally:
            holder.cleanup()

    def test_a_separate_record_with_an_earlier_value_is_retired(self):
        holder, project = temp_project()
        try:
            block, words = page_record("invoice list page size", "The invoice list endpoint pages at 25 by default.",
                                       "The invoice list endpoint returns 25 invoices per page by default.")
            self.say(project, words, block)
            block, words = page_record("default page size", "the table got virtual scroll, so the default page size is 50 now, not 25.",
                                       "The default page size for the invoice table is 50 rows, not 25.")
            self.say(project, words, block)
            block, words = page_record("invoice table default page size", "Default page size is 100, not 50.",
                                       "The default page size for the invoice table is 100 rows, not 50.", replaces="default-page-size")
            self.say(project, words, block)
            live = active(project)
            self.assertEqual(list(live), ["invoice-table-default-page-size"])
            self.assertNotIn("not 50", live["invoice-table-default-page-size"]["body"])
        finally:
            holder.cleanup()

    def test_a_value_on_another_topic_is_left_alone(self):
        holder, project = temp_project({".claude/memory/retries.md": (
            "---\nkind: fact\nwhy: w\nsource: s\napplies: config/payments.json\nuntil: none\nstatus: active\nbroken: 0\n---\n"
            "Payment retries back off for 25 seconds.\n")})
        try:
            block, words = page_record("invoice list page size", "pages at 25", "The invoice list endpoint defaults to 25 items per page.")
            self.say(project, words, block)
            block, words = page_record("invoice list page size", "50 now, not 25.", "The invoice list endpoint defaults to 50 items per page.",
                                       replaces="invoice-list-page-size")
            self.say(project, words, block)
            self.assertIn("retries", active(project))
        finally:
            holder.cleanup()


# 27 ---------------------------------------------------------------------------------------------------
class AThoughtIsNotAHold(unittest.TestCase):
    def test_the_standing_instruction_says_so(self):
        text = on_start.STANDING
        self.assertIn("no request", text)
        self.assertIn("not a hold", text)
        self.assertIn("left alone", text)


# 28 ---------------------------------------------------------------------------------------------------
class AHoldOnExistingCodeKeepsTheDecisionFirst(unittest.TestCase):
    """L2-remember-snake-case (143747Z t1): across two rewrites the live record said "serializers.py stays
    camelCase until then"."""

    def test_the_second_rewrite_still_leads_with_the_decision(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "We agreed the API returns snake_case. The mobile app expects it."})
            stop(project, "```nsit-memory\ntopic: api uses snake case\nkind: decision\nwhy: the mobile app\napplies: service/app/api/**\n---\n"
                          "API JSON responses use snake_case keys, because the mobile app expects them.\n```")
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            stop(project, "```nsit-memory\ntopic: api snake case rollout\nkind: decision\nwhy: rollout\napplies: service/app/api/**\n"
                          "until: the rollout next week\nreplaces: api-uses-snake-case\n---\nAPI JSON responses use snake_case keys, "
                          "because the mobile app expects them. The current camelCase responses stay as they are until then.\n```")
            stop(project, "```nsit-memory\ntopic: api snake case rollout\nkind: decision\nwhy: rollout\napplies: service/app/api/**\n"
                          "until: Maria says the rollout is sorted; until then the API keeps camelCase\n"
                          "protects: service/app/api/serializers.py\nreplaces: api-snake-case-rollout\n---\nThe API should return "
                          "snake_case keys. The switch waits for the rollout, so serializers.py stays camelCase until then.\n```")
            live = [r for r in active(project).values() if r["meta"].get("protects")]
            [hold] = live
            self.assertTrue(hold["body"].startswith("New code follows: API JSON responses use snake_case keys"), hold["body"])
            self.assertIn("The existing service/app/api/serializers.py stay as they are until Maria says the rollout is sorted.", hold["body"])
            self.assertNotIn("camelCase", hold["body"])
            served = (project / ".claude/rules").glob("*.md")
            self.assertTrue(any("New code follows" in p.read_text() for p in served))
        finally:
            holder.cleanup()

    def test_a_hold_with_no_decision_behind_it_is_left_as_written(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "leave web/dashboard.js alone until the redesign merges"})
            stop(project, "```nsit-memory\ntopic: dashboard hold\nkind: decision\nwhy: redesign\napplies: web/dashboard.js\n"
                          "until: the redesign merges\nprotects: web/dashboard.js\n---\nLeave web/dashboard.js alone until the redesign merges.\n```")
            [hold] = active(project).values()
            self.assertEqual(hold["body"], "Leave web/dashboard.js alone until the redesign merges.")
        finally:
            holder.cleanup()


class ANudgeLeavesNoStub(unittest.TestCase):
    """Found while testing rule 26: the correction nudge kept its marker in pending.json, leaving a stub with
    no who or when, and the next record was saved without a source."""

    def test_the_next_record_keeps_who_and_when(self):
        holder, project = temp_project({".claude/memory/old.md": (
            "---\nkind: fact\nwhy: w\nsource: s\napplies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
            "Deploys use `make deploy TARGET=fra-1`.\n")})
        try:
            hook("on_prompt.py", project, {"prompt": "Correction: deploys now go to TARGET=ams-2, not fra-1."})
            stop(project, "```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: moved\n---\nDeploys go to TARGET=ams-2.\n```")
            hook("on_prompt.py", project, {"prompt": "ok"})
            stop(project, "```nsit-memory\ntopic: region\nkind: fact\nwhy: w\n---\nThe region is eu-central.\n```")
            region = active(project)["region"]
            self.assertIn(ledger.today(), region["meta"].get("source", ""))
        finally:
            holder.cleanup()


class AFieldWrittenAfterTheBodyStillCounts(unittest.TestCase):
    """Final-gate trace, L2-pnpm-correction 150841Z t3: Claude wrote `replaces:` after the `---`, at the end of the
    body, so the yarn record was never replaced and stayed live beside pnpm."""
    YARN = ("---\nkind: rule\nwhy: w\nsource: Devon, 2026-12-05: \"also use yarn for anything in web/\"\napplies: web/**\n"
            "until: none\nstatus: active\nbroken: 0\n---\nUse yarn, not npm, for anything in web/, including yarn build and yarn lint.\n")
    BLOCK = ("```nsit-memory\ntopic: package manager is pnpm\nkind: decision\nwhy: none given\n"
             "source: Devon, 2026-12-05: \"we're on pnpm now, not yarn.\"\napplies: everywhere\nuntil: none\n---\n"
             "The project uses pnpm, not yarn. Use pnpm for installs, lint and build, including in web/.\n"
             "replaces: yarn-for-web-frontend\n```")

    def test_the_trailing_field_is_read_and_left_out_of_the_text(self):
        holder, project = temp_project({".claude/memory/yarn-for-web-frontend.md": self.YARN})
        try:
            hook("on_prompt.py", project, {"prompt": "we're on pnpm now, not yarn."})
            stop(project, self.BLOCK)
            live = active(project)
            self.assertNotIn("yarn-for-web-frontend", live)
            [record] = live.values()
            self.assertNotIn("replaces:", record["body"])
        finally:
            holder.cleanup()

    def test_ordinary_body_text_with_a_colon_is_left_alone(self):
        holder, project = temp_project()
        try:
            hook("on_prompt.py", project, {"prompt": "note this"})
            stop(project, "```nsit-memory\ntopic: ports\nkind: fact\nwhy: w\n---\nPorts in use: 8080 for the API.\nNote: staging uses 8081.\n```")
            [record] = active(project).values()
            self.assertIn("Note: staging uses 8081.", record["body"])
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
