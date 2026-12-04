"""Unit tests for job 2: retiring expired records and flagging stale ones (solution/scripts/expire.py).

Run: python3 -m unittest discover -s tests/unit -t .
"""
import subprocess
import unittest

from tests.unit.helpers import record_text, temp_project
import expire  # noqa: E402
import ledger  # noqa: E402


def git(project, *args):
    subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args],
                   cwd=project, check=True, capture_output=True)


def write_record(project, name, body, until="none", applies="everywhere"):
    path = project / ".claude/memory" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nkind: rule\nwhy: w\nsource: T, 2026-12-04: \"x\"\napplies: {applies}\nuntil: {until}\n"
                    f"status: active\nbroken: 0\n---\n{body}\n")
    return path


class Expire(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"pages/pricing/index.html": "<h1>Pricing</h1>\n",
                                                  "app/api/titles.py": "def clean_title(t):\n    return t\n"})
        git(self.project, "checkout", "-q", "-b", "main")
        git(self.project, "add", "-A")
        git(self.project, "commit", "-qm", "init")
        git(self.project, "checkout", "-q", "-b", "pricing-v2")
        (self.project / "pages/pricing/index.html").write_text("<h1>New pricing</h1>\n")
        git(self.project, "commit", "-qam", "Redesign pricing (PR #27)")
        git(self.project, "checkout", "-q", "main")

    def tearDown(self):
        self.holder.cleanup()

    def status(self, path):
        return ledger.parse(record_text(path))[0]["status"]

    def test_nothing_changes_before_the_merge(self):
        path = write_record(self.project, "pricing", "Leave pages/pricing alone.", until="PR 27 (branch pricing-v2) merged")
        self.assertEqual(expire.check(self.project), [])
        self.assertEqual(self.status(path), "active")

    def test_merged_branch_retires_the_record(self):
        path = write_record(self.project, "pricing", "Leave pages/pricing alone.", until="branch pricing-v2 is merged")
        git(self.project, "merge", "-q", "--no-edit", "pricing-v2")
        expire.check(self.project)
        self.assertTrue(self.status(path).startswith("retired (until met: branch pricing-v2 is merged into main"))

    def test_pr_number_in_history_retires_the_record(self):
        path = write_record(self.project, "pricing", "Leave pages/pricing alone.", until="PR #27 merges")
        git(self.project, "merge", "-q", "--no-edit", "pricing-v2")
        expire.check(self.project)
        self.assertIn("PR #27", self.status(path))

    def test_a_past_date_retires_the_record(self):
        path = write_record(self.project, "freeze", "No deploys.", until="2020-01-31")
        expire.check(self.project)
        self.assertIn("2020-01-31 has passed", self.status(path))

    def test_a_renamed_file_makes_the_record_stale(self):
        path = write_record(self.project, "titles", "Title cleaning goes through clean_title in app/api/titles.py.")
        self.assertEqual(expire.check(self.project), [])
        git(self.project, "mv", "app/api/titles.py", "app/api/text_tools.py")
        git(self.project, "commit", "-qm", "rename")
        expire.check(self.project)
        self.assertTrue(self.status(path).startswith("stale (app/api/titles.py was renamed to app/api/text_tools.py;"))

    def test_a_removed_file_makes_the_record_stale(self):
        path = write_record(self.project, "titles", "Title cleaning goes through clean_title in app/api/titles.py.")
        git(self.project, "rm", "-q", "app/api/titles.py")
        git(self.project, "commit", "-qm", "remove")
        expire.check(self.project)
        self.assertTrue(self.status(path).startswith("stale (app/api/titles.py is missing;"))

    def test_a_vanished_function_name_makes_the_record_stale(self):
        path = write_record(self.project, "fn", "Always use `clean_title` for titles.")
        self.assertEqual(expire.check(self.project), [])
        (self.project / "app/api/titles.py").write_text("def tidy(t):\n    return t\n")
        git(self.project, "commit", "-qam", "rename function")
        expire.check(self.project)
        self.assertIn("`clean_title` is nowhere in the code", self.status(path))

    def test_a_file_not_written_yet_is_not_stale(self):
        path = write_record(self.project, "receipt", "Receipt dates in src/ui/receipt.js are ISO.")
        self.assertEqual(expire.check(self.project), [])
        self.assertEqual(self.status(path), "active")

    def test_inactive_records_are_left_alone(self):
        path = write_record(self.project, "old", "Old: app/api/gone.py.")
        ledger.set_status(path, "retired (by hand)")
        self.assertEqual(expire.check(self.project), [])


if __name__ == "__main__":
    unittest.main()
