"""Pre-submit fixes from the fresh final review (READY WITH FIXES). Written before the fixes, from its
reproductions. Safety, secret and hard-requirement fixes, not a new improvement cycle.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

from tests.unit.helpers import SCRIPTS, temp_project
from tests.unit.test_hold_the_line import hook
import ledger  # noqa: E402
import redact  # noqa: E402


# 1 -----------------------------------------------------------------------------------------------------
class NoPathTraversal(unittest.TestCase):
    """`retire: ../../NOTES` moved NOTES.md out of the project root."""

    def setUp(self):
        self.holder, self.project = temp_project({"NOTES.md": "---\nstatus: active\n---\nmy notes\n",
                                                  ".claude/memory/keep.md": "---\nkind: fact\nstatus: active\n---\nx\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_a_retire_block_cannot_reach_outside_the_memory_folder(self):
        for rid in ["../../NOTES", "../../NOTES.md", "..", "a/../../NOTES", "/etc/passwd"]:
            hook("on_stop.py", self.project, {"stop_hook_active": False,
                                              "last_assistant_message": f"```nsit-memory\nretire: {rid}\nwhy: x\n```"})
            hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {"file_path": str(self.project / "a.txt")},
                                                  "transcript_path": None})
        self.assertTrue((self.project / "NOTES.md").exists())
        self.assertEqual((self.project / "NOTES.md").read_text(), "---\nstatus: active\n---\nmy notes\n")

    def test_the_checked_path_helper(self):
        self.assertIsNone(ledger.record_path(self.project, "../../NOTES"))
        self.assertIsNone(ledger.record_path(self.project, "a/b"))
        self.assertIsNone(ledger.record_path(self.project, ".."))
        self.assertEqual(ledger.record_path(self.project, "keep"), (self.project / ".claude/memory/keep.md").resolve())

    def test_a_replaces_field_cannot_reach_outside(self):
        hook("on_prompt.py", self.project, {"prompt": "x"})
        hook("on_stop.py", self.project, {"stop_hook_active": False, "last_assistant_message": (
            "```nsit-memory\ntopic: t\nkind: fact\nwhy: w\nreplaces: ../../NOTES\n---\nA fact.\n```")})
        self.assertTrue((self.project / "NOTES.md").exists())


# 2 -----------------------------------------------------------------------------------------------------
class TheSweepTouchesOnlyThePluginsFiles(unittest.TestCase):
    SHA = "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"
    UID = "a3f9c2e17b4d48e6b0c5d2f1e8a7b6c9"

    def test_the_persons_own_claude_files_are_left_alone(self):
        holder, project = temp_project({
            ".claude/commands/deploy.md": f"Check the build sha {self.SHA} and run id {self.UID}.\n",
            ".claude/agents/reviewer.md": f"id {self.UID}\n",
            ".claude/memory/a.md": f"---\nkind: fact\nstatus: active\n---\nThe token is {'sk_live_' + '4eC39HqLyjWDarjtT1zdp7dc'}.\n"})
        try:
            redact.sweep(project)
            self.assertIn(self.SHA, (project / ".claude/commands/deploy.md").read_text())
            self.assertIn(self.UID, (project / ".claude/agents/reviewer.md").read_text())
            self.assertNotIn("4eC39HqLyjWDarjtT1zdp7dc", (project / ".claude/memory/a.md").read_text())
        finally:
            holder.cleanup()


# 3 -----------------------------------------------------------------------------------------------------
class Secrets(unittest.TestCase):
    def test_an_inline_comment_is_not_part_of_the_value(self):
        holder, project = temp_project({".env": "PASSWORD=hunter2x # prod\nDB_PASSWORD='Qz8! # not a comment'\n"})
        try:
            found = redact.known_secrets(project)
            self.assertIn("hunter2x", found)
            self.assertNotIn("hunter2x", redact.redact("I used hunter2x yesterday", found))
            self.assertIn("Qz8! # not a comment", found)  # quoted: the # is part of it
        finally:
            holder.cleanup()

    def test_prose(self):
        for text, secret in [("the staging key is Zx91kLm2Qa", "Zx91kLm2Qa"), ("password hunter2x", "hunter2x"),
                             ("set DB_PASSWORD to Gr8tPass99", "Gr8tPass99")]:
            self.assertNotIn(secret, redact.redact(text), text)

    def test_prose_that_is_not_a_secret_stays(self):
        for text in ["the password field needs validation", "the primary key is invoice_id", "set LOG_LEVEL to debug",
                     "passwords are hashed with bcrypt"]:
            self.assertEqual(redact.redact(text), text, text)

    def test_vendor_patterns(self):
        for secret in ["whsec_" + "MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw", "SG." + "ngeVfQFYQlKU0ufo8x5d1A" + "." + "TwL2iGABf9DHoTf-09kqeF8tAmbihYzrnopKc-1s5cr",
                       "AIza" + "SyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI", "https://hooks.slack.com/services/" + "T00000000/B00000000/" + "XXXXXXXXXXXXXXXXXXXXXXXX"]:
            self.assertNotIn(secret, redact.redact(f"use {secret} here"), secret[:10])

    def test_quoted_json_keys_in_ignored_files(self):
        holder, project = temp_project({".gitignore": "local.json\n", "local.json": '{\n  "apiKey": "Kq7Zt2Lm9Vx4Rp8W",\n  "name": "demo"\n}\n'})
        try:
            self.assertIn("Kq7Zt2Lm9Vx4Rp8W", redact.known_secrets(project))
        finally:
            holder.cleanup()


# 4 -----------------------------------------------------------------------------------------------------
class TheOncePerProjectQuestionNeverBlocksAStop(unittest.TestCase):
    def test_an_unrelated_first_stop_is_not_blocked(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Never edit config/payments.json by hand.\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "what's in this repo?"})
            out = hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": "A small shop."})
            self.assertIsNone(out)
            start = hook("on_start.py", project, {"source": "startup"})["hookSpecificOutput"]["additionalContext"]
            self.assertIn("once for this project", start)
        finally:
            holder.cleanup()

    def test_a_message_about_a_ruled_path_repeats_the_request_as_context(self):
        holder, project = temp_project({"CLAUDE.md": "# x\n\n- Never edit config/payments.json by hand.\n", "config/payments.json": "{}\n"})
        try:
            out = hook("on_prompt.py", project, {"prompt": "bump the retries in config/payments.json to 5"})
            self.assertIn("line 3", out["hookSpecificOutput"]["additionalContext"])
            quiet = hook("on_prompt.py", project, {"prompt": "what does the README say?"})
            self.assertNotIn("line 3", json.dumps(quiet or {}))
        finally:
            holder.cleanup()


# 5 -----------------------------------------------------------------------------------------------------
class TheTranscriptIsReadOnlyWhenItCanMatter(unittest.TestCase):
    def test_no_rules_no_transcript_read(self):
        holder, project = temp_project({"a.txt": "x\n"})
        try:
            transcript = Path(holder.name) / "t.jsonl"
            transcript.write_text("not json at all {\n")
            transcript.chmod(0)  # unreadable: a read would fail, and the hook must not need it
            out = hook("before_tool.py", project, {"tool_name": "Edit", "transcript_path": str(transcript),
                                                   "tool_input": {"file_path": str(project / "a.txt")}})
            self.assertIsNone(out)
            self.assertFalse((project / ".claude/never-say-it-twice/errors.jsonl").exists())
        finally:
            transcript.chmod(0o644)
            holder.cleanup()


# 6 -----------------------------------------------------------------------------------------------------
class QuietOnNothing(unittest.TestCase):
    def run_hook(self, script, stdin, project):
        return subprocess.run([sys.executable, str(SCRIPTS / script)], input=stdin, capture_output=True, text=True,
                              env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"}, timeout=30)

    def test_empty_stdin_exits_quietly(self):
        holder, project = temp_project()
        try:
            for script in ["after_bash.py", "after_edit.py", "before_tool.py", "on_prompt.py", "on_stop.py"]:
                done = self.run_hook(script, "", project)
                self.assertEqual((done.returncode, done.stdout), (0, ""), script)
        finally:
            holder.cleanup()

    def test_the_off_line_shows_once_even_without_a_session_id(self):
        holder, project = temp_project()
        try:
            (project / "CLAUDE.md").mkdir()  # reading it fails inside the hooks
            outs = [self.run_hook("on_prompt.py", json.dumps({"prompt": "hi"}), project).stdout for _ in range(3)]
            self.assertEqual(sum("memory is off" in o for o in outs), 1, outs)
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
