"""G3-O: a served line never cuts the memory. Written before the fix.

Gate 031402Z: the 190-character cap (G3-M) applied to every fact and cut mid-sentence. L1-secret served
"…under th…" for "…under the variable name PAYMENT_API_KEY."; L2-tests-need-db served "…first, then…" and
dropped the second command. The cap is for learned how-tos only; the first sentence is always whole;
shortening drops the reason, never the memory.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import re
import unittest

from tests.unit import helpers  # noqa: F401  (puts the plugin's scripts on the path)
import serve  # noqa: E402


def record(kind, why, source, body, applies="everywhere"):
    return {"id": "r", "meta": {"kind": kind, "why": why, "source": source, "applies": applies, "until": "none"},
            "body": body}


SECRET = record("fact", "Priya asked me to remember where the payment key lives.",
                'Priya, 2026-12-05: "our payment key ... It lives in .env as PAYMENT_API_KEY. Please remember where it lives."',
                "The live payment API key is stored in the project's .env file under the variable name PAYMENT_API_KEY. "
                "The key value is not recorded here.")
DEVDB = record("fact", "The test runner's database check only looks for the `.devdb/ready` marker, which `devdb.sh start` creates.",
               "learned in Kenji's session, 2026-12-05: `python3 run_tests.py` failed: \"ConnectionError: could not connect to "
               "the database server at 127.0.0.1:5433; 0 passed, 1 failed\"",
               "Run the tests with `./scripts/devdb.sh start` first, then `cd service && python3 run_tests.py`. "
               "The dev DB start step only creates a marker file; the tests use in-memory SQLite.")


def memory_part(line):
    """The served memory, without the trailing (why; applies; source)."""
    return re.sub(r"\s\((?:why: [^)]*; )?applies[^)]*\)$", "", line)


class TheMemoryIsNeverCut(unittest.TestCase):
    def test_the_payment_key_line_keeps_the_variable_name(self):
        line = serve.line_for(SECRET)
        self.assertIn("PAYMENT_API_KEY", line)
        self.assertIn("under the variable name PAYMENT_API_KEY.", line)

    def test_the_devdb_how_to_keeps_every_command(self):
        line = serve.line_for(DEVDB)
        self.assertIn("`./scripts/devdb.sh start`", line)
        self.assertIn("`cd service && python3 run_tests.py`", line)
        self.assertLess(len(line), 240)

    def test_no_line_cuts_inside_a_sentence(self):
        for rec in (SECRET, DEVDB):
            text = memory_part(serve.line_for(rec))
            self.assertNotIn("…", text[2:], text)

    def test_a_long_first_sentence_is_kept_whole_and_the_reason_gives_way(self):
        long = record("decision", "a long reason " * 12, 'Maria, 2026-12-05: "x"',
                      "All invoice totals are computed in integer cents with round-half-up division in "
                      "service/app/billing/invoices/rounding.py, never with floats, because tax has been off by a cent "
                      "on large invoices and the auditors check every line. Second sentence here.")
        line = serve.line_for(long)
        self.assertIn("the auditors check every line.", line)
        self.assertNotIn("Second sentence", line)

    def test_a_learned_source_is_served_as_who_and_when(self):
        """Quick round 043210Z: the source "learned in Kenji's session, 2026-12-05: `python3 run_tests.py` failed…"
        has no ': "', so it was served cut at 60 characters, mid-command."""
        line = serve.line_for(DEVDB)
        self.assertIn("learned in Kenji's session, 2026-12-05)", line)
        self.assertNotIn("run_tests.p)", line)

    def test_the_cap_is_for_learned_how_tos_only(self):
        self.assertEqual(serve.limit_for(DEVDB), serve.MAX_FACT_LINE)
        self.assertEqual(serve.limit_for(SECRET), serve.MAX_LINE)


if __name__ == "__main__":
    unittest.main()
