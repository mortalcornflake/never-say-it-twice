"""Unit tests for job 5's contradiction finding (solution/scripts/contradict.py) and the Stop hook's
use of it: the person's contradicted CLAUDE.md line is quoted to Claude, the record keeps it, and an
older record a correction contradicts is marked replaced.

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


class StopHook(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": PERSON_MD})

    def tearDown(self):
        self.holder.cleanup()

    def test_the_contradicted_line_is_quoted_with_its_number_and_kept_in_the_record(self):
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        reason = hook("on_stop.py", self.project, {"stop_hook_active": False})["reason"]
        self.assertIn("(line 7) still says the old thing:\n    - Deploy with `make deploy TARGET=fra-1`.", reason)
        reply = "Kept.\n```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 was removed\nsource: x\n---\nDeploy with `make deploy TARGET=ams-2`.\n```"
        hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": reply})
        source = ledger.parse((self.project / ".claude/memory/deploy-target.md").read_text())[0]["source"]
        self.assertIn('CLAUDE.md, line 7: "- Deploy with `make deploy TARGET=fra-1`."', source)
        # the hook never rewrites the person's line itself: Claude does that with Edit, visibly
        self.assertIn("TARGET=fra-1", (self.project / "CLAUDE.md").read_text().split("<!--")[0])

    def test_if_the_line_is_still_there_claude_is_asked_once_more_narrowly(self):
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        hook("on_stop.py", self.project, {"stop_hook_active": False})
        reply = "Kept.\n```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 was removed\n---\nDeploy with `make deploy TARGET=ams-2`.\n```"
        out = hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": reply})
        self.assertEqual(out["decision"], "block")
        self.assertIn("line 7 of CLAUDE.md, which the person wrote, still says the old thing:\n    - Deploy with `make deploy TARGET=fra-1`.",
                      out["reason"])
        self.assertIn("Use the Edit tool", out["reason"])
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": ""}))  # once only

    def test_no_second_request_once_the_line_is_edited(self):
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        hook("on_stop.py", self.project, {"stop_hook_active": False})
        (self.project / "CLAUDE.md").write_text(PERSON_MD.replace("TARGET=fra-1", "TARGET=ams-2"))  # Claude's Edit
        reply = "Kept.\n```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 was removed\n---\nDeploy to ams-2.\n```"
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": reply}))

    def test_a_line_claude_already_edited_is_still_named_in_the_record(self):
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        (self.project / "CLAUDE.md").write_text(PERSON_MD.replace("TARGET=fra-1", "TARGET=ams-2"))  # edited in the reply
        reason = hook("on_stop.py", self.project, {"stop_hook_active": False})["reason"]
        self.assertIn("line 7 said the old thing before this message", reason)
        reply = "Kept.\n```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 was removed\n---\nDeploy to ams-2.\n```"
        self.assertIsNone(hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": reply}))
        source = ledger.parse((self.project / ".claude/memory/deploy-target.md").read_text())[0]["source"]
        self.assertIn('CLAUDE.md, line 7: "- Deploy with `make deploy TARGET=fra-1`."', source)

    def test_an_older_record_the_correction_contradicts_is_marked_replaced(self):
        old = self.project / ".claude/memory/deploy-command.md"
        old.parent.mkdir(parents=True)
        old.write_text("---\nkind: fact\nwhy: w\nsource: s\napplies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
                       "For deploys, the command is `make deploy TARGET=fra-1`.\n")
        (self.project / "CLAUDE.md").write_text("# notes-api\n")
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        hook("on_stop.py", self.project, {"stop_hook_active": False})
        reply = "```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: fra-1 was removed\n---\nDeploys go to TARGET=ams-2.\n```"
        hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": reply})
        self.assertFalse(old.exists())  # moved to the ledger's history, served nowhere
        self.assertEqual(ledger.parse((old.parent / "history" / old.name).read_text())[0]["status"], "replaced by deploy-target")
        served = (self.project / "CLAUDE.md").read_text()
        self.assertIn("- Deploys go to TARGET=ams-2.", served)
        self.assertNotIn("TARGET=fra-1", served)  # the old value stays in the ledger only, linked

    def test_the_contradicted_record_is_quoted_in_the_request(self):
        old = self.project / ".claude/memory/deploy-command.md"
        old.parent.mkdir(parents=True)
        old.write_text("---\nkind: fact\nwhy: w\nsource: s\napplies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
                       "For deploys, the command is `make deploy TARGET=fra-1`.\n")
        hook("on_prompt.py", self.project, {"prompt": CORRECTION})
        reason = hook("on_stop.py", self.project, {"stop_hook_active": False})["reason"]
        self.assertIn("This kept record still says the old thing (deploy-command):\n    For deploys, the command is `make deploy TARGET=fra-1`.", reason)
        self.assertIn("replaces: deploy-command", reason)


class Replacement(unittest.TestCase):
    """The exact replacement line, so Claude can make the Edit without composing anything."""

    def test_a_key_value_is_replaced_in_place(self):
        self.assertEqual(contradict.replacement("- Deploy with `make deploy TARGET=fra-1`.", CORRECTION),
                         "- Deploy with `make deploy TARGET=ams-2`.")

    def test_a_bare_value_is_replaced(self):
        self.assertEqual(contradict.replacement("- Deploys go to prod-a.", "Correction: deploys now go to prod-b; prod-a was removed."),
                         "- Deploys go to prod-b.")

    def test_no_exact_replacement_when_it_is_unclear(self):
        self.assertIsNone(contradict.replacement("- Deploy with `make deploy TARGET=fra-1`.",
                                                 "Correction: we now use ams-2 and lon-3; fra-1 is gone."))


class FirmEdit(unittest.TestCase):
    """The blocking request quotes the exact old and new line; once per turn, and once per session."""

    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": PERSON_MD})

    def tearDown(self):
        self.holder.cleanup()

    def turn(self, prompt, edit=False):
        hook("on_prompt.py", self.project, {"prompt": prompt})
        first = hook("on_stop.py", self.project, {"stop_hook_active": False})
        if edit:
            (self.project / "CLAUDE.md").write_text(PERSON_MD.replace("TARGET=fra-1", "TARGET=ams-2"))
        reply = "Kept.\n```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 was removed\n---\nDeploy to ams-2.\n```"
        second = hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": reply})
        third = hook("on_stop.py", self.project, {"stop_hook_active": True, "last_assistant_message": ""}) if second else None
        return first, second, third

    def test_both_requests_quote_the_exact_old_and_new_line(self):
        first, second, third = self.turn(CORRECTION)
        for out in (first, second):
            self.assertIn("    - Deploy with `make deploy TARGET=fra-1`.", out["reason"])
            self.assertIn("with exactly:\n    - Deploy with `make deploy TARGET=ams-2`.", out["reason"])
        self.assertEqual(second["decision"], "block")
        self.assertIsNone(third)  # at most one such block per turn

    def test_no_block_once_the_line_was_edited_this_turn(self):
        _, second, _ = self.turn(CORRECTION, edit=True)
        self.assertIsNone(second)

    def test_at_most_once_per_session(self):
        self.turn(CORRECTION)
        (self.project / "CLAUDE.md").write_text(PERSON_MD)  # still not edited; a second correction comes later
        _, second, _ = self.turn("Correction: deploys now go to TARGET=ams-2, really. The fra-1 target was removed.")
        self.assertIsNone(second)


if __name__ == "__main__":
    unittest.main()
