"""Unit tests for saving a record from Claude's reply (solution/scripts/ledger.py: blocks_in, save_record).

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
import ledger  # noqa: E402

KNOWN = {"who": "Priya", "when": "2026-12-04", "words": "dates on receipts are ISO because the import parses them"}
REPLY = """Kept: receipt dates are ISO.

```nsit-memory
topic: Receipt dates!
kind: decision
why: the accounting import parses them
source: Priya, 2026-12-04: "dates on receipts are ISO"
applies: everywhere
until: none
---
Receipt dates are ISO 8601 (YYYY-MM-DD), never localized.
```
"""


class SaveRecord(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project()

    def tearDown(self):
        self.holder.cleanup()

    def save(self, block, known=KNOWN):
        return ledger.save_record(self.project, block, known)

    def test_a_reply_block_becomes_a_ledger_record(self):
        [block] = ledger.blocks_in(REPLY)
        path = self.save(block)
        self.assertEqual(path, self.project / ".claude/memory/receipt-dates.md")
        meta, body = ledger.parse(path.read_text())
        self.assertEqual(meta["why"], "the accounting import parses them")
        self.assertEqual(meta["status"], "active")
        self.assertEqual(body, "Receipt dates are ISO 8601 (YYYY-MM-DD), never localized.")
        self.assertNotIn("topic", meta)

    def test_a_source_without_who_and_when_gets_the_known_one(self):
        path = self.save("topic: x\nwhy: y\nsource: the person said so\n---\nA memory.")
        self.assertEqual(ledger.parse(path.read_text())[0]["source"],
                         'Priya, 2026-12-04: "dates on receipts are ISO because the import parses them"')

    def test_same_topic_twice_replaces_the_old_record(self):
        first = self.save("topic: deploy\nwhy: a\n---\nOne.")
        second = self.save("topic: deploy\nwhy: b\n---\nTwo.")
        self.assertNotEqual(first, second)
        moved = ledger.history_dir(self.project) / first.name  # G5: out of .claude/memory/, marked
        self.assertFalse(first.exists())
        self.assertTrue(moved.read_text().startswith("REPLACED (not in effect)\n"))
        self.assertEqual(ledger.read_history(moved)[0]["status"], f"replaced by {second.stem}")
        self.assertEqual(ledger.parse(second.read_text())[0]["status"], "active")
        self.assertIn(first.name, ledger.parse(second.read_text())[0]["replaces"])  # the ledger points to it
        self.assertNotIn(first.stem, [r["id"] for r in ledger.records(self.project)])  # served nowhere

    def test_replaces_marks_the_old_record(self):
        old = self.save("topic: deploy target\nwhy: a\n---\nDeploy to eu-west-1.")
        new = self.save(f"topic: deploy target new\nwhy: b\nreplaces: {old.name}\n---\nDeploy to ams-2.")
        self.assertEqual(ledger.read_history(ledger.history_dir(self.project) / old.name)[0]["status"], f"replaced by {new.stem}")
        self.assertIn(old.name, ledger.parse(new.read_text())[0]["replaces"])

    def test_a_record_without_a_reason_says_so(self):
        path = self.save("topic: deploy command\nkind: fact\n---\nDeploys run with `make deploy TARGET=prod-a`.")
        self.assertEqual(ledger.parse(path.read_text())[0]["why"], "not stated by the person")

    def test_no_body_no_record(self):
        self.assertIsNone(self.save("topic: x\nwhy: y\n---\n"))

    def test_no_block_in_a_plain_reply(self):
        self.assertEqual(ledger.blocks_in("Done. Nothing to keep."), [])


if __name__ == "__main__":
    unittest.main()
