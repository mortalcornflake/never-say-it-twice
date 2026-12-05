"""Unit tests for generating what Claude reads from the ledger (solution/scripts/serve.py).

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
import ledger  # noqa: E402
import serve  # noqa: E402


def record(topic, body, applies="everywhere", status="active", why="a reason", source='Priya, 2026-12-04: "words"'):
    return (f".claude/memory/{topic}.md",
            f"---\nkind: decision\nwhy: {why}\nsource: {source}\napplies: {applies}\nuntil: none\n"
            f"status: {status}\nbroken: 0\n---\n{body}\n")


PERSON = "# Shop\n\nThe person's own line.\n- Another of theirs.\n"


class Section(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project(dict([
            ("CLAUDE.md", PERSON),
            record("receipt-dates", "Receipt dates are ISO 8601 (YYYY-MM-DD).", why="the import parses them"),
            record("old-thing", "An old decision.", status="retired (no longer needed)"),
            record("api-errors", "API errors are {error: {code, message}}.", applies="src/api/**"),
        ]))

    def tearDown(self):
        self.holder.cleanup()

    def regenerate(self):
        serve.regenerate(self.project)
        return (self.project / "CLAUDE.md").read_text()

    def test_active_everywhere_records_are_served_with_why_and_source(self):
        text = self.regenerate()
        self.assertIn("- Receipt dates are ISO 8601 (YYYY-MM-DD). (why: the import parses them; applies everywhere; Priya, 2026-12-04)", text)

    def test_the_persons_lines_are_kept_above_the_section(self):
        text = self.regenerate()
        self.assertTrue(text.startswith(PERSON.rstrip("\n")))
        self.assertIn(serve.START, text)

    def test_inactive_and_scoped_records_stay_out_of_claude_md(self):
        text = self.regenerate()
        self.assertNotIn("An old decision", text)
        self.assertNotIn("API errors", text)

    def test_scoped_record_becomes_a_rules_file_with_paths(self):
        self.regenerate()
        rule = (self.project / ".claude/rules/nsit-api-errors.md").read_text()
        self.assertTrue(rule.startswith('---\npaths:\n  - "src/api/**"\n---\n'))
        self.assertIn("API errors are", rule)

    def test_regenerating_twice_changes_nothing(self):
        first = self.regenerate()
        self.assertEqual(self.regenerate(), first)

    def test_a_retired_scoped_record_loses_its_rules_file(self):
        self.regenerate()
        path, text = record("api-errors", "API errors are {error: {code, message}}.", applies="src/api/**",
                            status="retired (the API was removed)")
        (self.project / path).write_text(text)
        self.regenerate()
        self.assertFalse((self.project / ".claude/rules/nsit-api-errors.md").exists())

    def test_the_section_goes_when_nothing_is_active(self):
        self.regenerate()
        for name in ("receipt-dates", "api-errors"):
            (self.project / f".claude/memory/{name}.md").unlink()
        self.assertEqual(self.regenerate(), PERSON)

    def test_secrets_in_records_are_redacted_before_serving(self):
        (self.project / ".env").write_text("PAYMENT_API_KEY=pay_live_ABCDEFGHIJKLMNOPQRSTUVWX\n")
        path, text = record("key", "The key pay_live_ABCDEFGHIJKLMNOPQRSTUVWX lives in .env as PAYMENT_API_KEY.")
        (self.project / path).write_text(text)
        served = self.regenerate()
        self.assertNotIn("ABCDEFGHIJKLMNOP", served)
        self.assertNotIn("ABCDEFGHIJKLMNOP", (self.project / path).read_text())
        self.assertIn("PAYMENT_API_KEY", served)

    def test_a_replaced_record_is_not_served_at_all(self):
        for path, text in (record("deploy", "Deploy with `make deploy TARGET=eu-west-1`.", status="replaced by deploy-2"),
                           record("deploy-2", "Deploys go to TARGET=ams-2.")):
            (self.project / path).write_text(text)
        text = self.regenerate()
        self.assertIn("- Deploys go to TARGET=ams-2.", text)
        self.assertNotIn("eu-west-1", text)  # served, the old value would read as current

    def test_a_long_record_keeps_who_and_when_and_cuts_at_a_word(self):
        path, text = record("long", "Receipt dates are always ISO 8601 (YYYY-MM-DD), never localized, " * 4,
                            why="the bookkeeping export parses them and an unambiguous format avoids errors " * 3)
        (self.project / path).write_text(text)
        line = next(l for l in self.regenerate().splitlines() if l.startswith("- Receipt dates are always"))
        self.assertTrue(line.endswith("; Priya, 2026-12-04)"), line)
        # G3-O (reviewer): the memory's first sentence is never cut; the reason gives way instead
        self.assertIn(("Receipt dates are always ISO 8601 (YYYY-MM-DD), never localized, " * 4).strip(), line)
        self.assertNotIn("why:", line)
        self.assertNotRegex(line, r"\w…\w")

    def test_section_has_a_size_budget(self):
        for n in range(serve.MAX_LINES + 5):
            path, text = record(f"r{n:02d}", f"Decision number {n}.")
            (self.project / path).write_text(text)
        section = self.regenerate().split(serve.START)[1]
        self.assertLessEqual(section.count("\n- "), serve.MAX_LINES)


class Scope(unittest.TestCase):
    def test_plain_words_apply_everywhere_and_paths_are_globs(self):
        meta = lambda a: {"meta": {"applies": a}}
        self.assertEqual(ledger.scope(meta("everywhere")), [])
        self.assertEqual(ledger.scope(meta("receipts")), [])
        self.assertEqual(ledger.scope(meta("src/api")), ["src/api/**"])
        self.assertEqual(ledger.scope(meta("src/api/**, `src/ui/cart.js`")), ["src/api/**", "src/ui/cart.js"])


class CompactDigest(unittest.TestCase):
    def test_capped_and_scoped_records_say_where(self):
        holder, project = temp_project(dict([record("a", "Use ISO dates."), record("b", "API shape.", applies="src/api/**")]))
        try:
            digest = serve.compact_digest(ledger.records(project))
            self.assertIn("Use ISO dates.", digest)
            self.assertIn("[applies to src/api/**]", digest)
            self.assertLessEqual(len(serve.compact_digest(ledger.records(project), cap=20)), 60)
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
