"""Unit tests for job 5 (solution/scripts/contradict.py, on_prompt.py, on_stop.py). G5-1 (design rules
19-20): the contradiction finding is a nudge only. Claude decides, with `replaces:` (a record id or
`CLAUDE.md line N`); then the person's line is quoted to Claude for a visible Edit and the record keeps it,
and a named older record is marked replaced. Nothing is replaced from wording alone.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import sys
import unittest

from tests.unit.helpers import SCRIPTS, temp_project
import contradict  # noqa: E402
import ledger  # noqa: E402

CORRECTION = "Correction: deploys now go to TARGET=ams-2. The fra-1 target was removed last week."
PERSON_MD = "# notes-api\n\nThe on-call channel is #ops-pager.\n\n## Deploy\n\n- Deploy with `make deploy TARGET=fra-1`.\n"


def hook(script, project, data):
    done = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps({"session_id": "s", **data}),
                          capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"},
                          timeout=30)
    return json.loads(done.stdout) if done.stdout.strip() else None


class Values(unittest.TestCase):
    def test_values_in_a_correction(self):
        self.assertEqual(contradict.values(CORRECTION), ["TARGET=ams-2", "fra-1"])
        self.assertIn("prod-a", contradict.values("Correction: now prod-b, prod-a was removed."))

    def test_only_corrections_count(self):
        lines = [(7, "- Deploy with `make deploy TARGET=fra-1`.")]
        self.assertIsNone(contradict.contradicted_line(lines, "Deploy to TARGET=ams-2 and fra-1 please."))
        self.assertEqual(contradict.contradicted_line(lines, CORRECTION), (7, "- Deploy with `make deploy TARGET=fra-1`."))

    def test_a_line_that_already_says_the_new_thing_is_fine(self):
        lines = [(7, "- Deploy with `make deploy TARGET=ams-2` (fra-1 was removed).")]
        self.assertIsNone(contradict.contradicted_line(lines, CORRECTION))


BLOCK = ("Kept.\n```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 was removed\n{extra}---\n"
         "Deploy with `make deploy TARGET=ams-2`.\n```")


class StopHook(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": PERSON_MD})

    def tearDown(self):
        self.holder.cleanup()

    def source(self):
        return ledger.parse((self.project / ".claude/memory/deploy-target.md").read_text())[0]["source"]

    def test_the_check_only_nudges(self):
        out = hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        note = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("may correct line 7", note)
        self.assertIn("replaces: CLAUDE.md line 7", note)

    def test_the_line_claude_names_is_quoted_for_a_visible_edit_and_kept_in_the_record(self):
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        out = hook("on_stop.py", self.project, {"stop_hook_active": False,
                                                "last_assistant_message": BLOCK.format(extra="replaces: CLAUDE.md line 7\n")})
        self.assertEqual(out["decision"], "block")
        self.assertIn("(line 7):\n    - Deploy with `make deploy TARGET=fra-1`.", out["reason"])
        self.assertIn("Use the Edit tool", out["reason"])
        self.assertIn('CLAUDE.md, line 7: "- Deploy with `make deploy TARGET=fra-1`."', self.source())
        # the hook never rewrites the person's line itself: Claude does that with Edit, visibly
        self.assertIn("TARGET=fra-1", (self.project / "CLAUDE.md").read_text().split("<!--")[0])
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": ""}))  # once

    def test_without_replaces_claude_is_nudged_once_and_nothing_is_replaced(self):
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        out = hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": BLOCK.format(extra="")})
        self.assertIn("may correct", out["reason"])  # a nudge (design rule 20): Claude decides
        self.assertIn("line 7", out["reason"])
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": "No, it doesn't."}))
        self.assertIn("TARGET=fra-1", (self.project / "CLAUDE.md").read_text())

    def test_a_line_claude_already_edited_is_still_named_in_the_record(self):
        subprocess.run(["git", "add", "-A"], cwd=self.project, check=True)
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"], cwd=self.project, check=True)
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        (self.project / "CLAUDE.md").write_text(PERSON_MD.replace("TARGET=fra-1", "TARGET=ams-2"))  # edited in the reply
        out = hook("on_stop.py", self.project, {"stop_hook_active": False,
                                                "last_assistant_message": BLOCK.format(extra="replaces: CLAUDE.md line 7\n")})
        self.assertIsNone(out)
        self.assertIn('CLAUDE.md, line 7: "- Deploy with `make deploy TARGET=fra-1`."', self.source())

    def test_an_older_record_is_replaced_only_when_claude_names_it(self):
        old = self.project / ".claude/memory/deploy-command.md"
        old.parent.mkdir(parents=True)
        old.write_text("---\nkind: fact\nwhy: w\nsource: s\napplies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
                       "For deploys, the command is `make deploy TARGET=fra-1`.\n")
        (self.project / "CLAUDE.md").write_text("# notes-api\n")
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        reason = hook("on_stop.py", self.project, {"stop_hook_active": False})["reason"]
        self.assertIn("This kept record may still say the old thing (deploy-command)", reason)  # a nudge
        hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": BLOCK.format(extra="")})
        self.assertTrue(old.exists())  # not named: left as it is
        hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message":
                                          BLOCK.format(extra="replaces: deploy-command\n").replace("deploy target", "deploy target two")})
        self.assertFalse(old.exists())  # moved to the ledger's history, served nowhere
        self.assertTrue((self.project / ".claude/never-say-it-twice/history" / old.name).exists())


if __name__ == "__main__":
    unittest.main()
