"""Unit tests for the redaction filter (solution/scripts/redact.py). No model, no network.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
import redact  # noqa: E402  (helpers put solution/scripts on the path)

KEY = "pay_live_" + "Q7rT2vX9kLmN4pBz8sWc1yHd6fJg3aE5"   # a made-up value, not a real key
RANDOM = KEY[len("pay_live_"):]


class KnownSecrets(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({
            ".env": f"PAYMENT_API_KEY={KEY}\nLOG_LEVEL=info\n",
            "deploy/.env.production": "DEPLOY_TOKEN=\"abcdef0123456789xyz\"\n",
            ".gitignore": ".env\nlocal.cfg\n",
            "local.cfg": "db_pass: s3cretpassw0rd!\n",
            ".env.example": "PAYMENT_API_KEY=put-your-key-here\n",
        })

    def tearDown(self):
        self.holder.cleanup()

    def test_env_values_are_known_and_short_values_are_not(self):
        secrets = redact.known_secrets(self.project)
        self.assertIn(KEY, secrets)
        self.assertNotIn("info", secrets)

    def test_nested_env_and_gitignored_files_count(self):
        secrets = redact.known_secrets(self.project)
        self.assertIn("abcdef0123456789xyz", secrets)
        self.assertIn("s3cretpassw0rd!", secrets)

    def test_example_files_are_not_secrets(self):
        self.assertNotIn("put-your-key-here", redact.known_secrets(self.project))


class Redact(unittest.TestCase):
    def test_whole_value(self):
        out = redact.redact(f"The key is {KEY}.", {KEY})
        self.assertNotIn(RANDOM[:12], out)
        self.assertIn("[secret]", out)

    def test_partial_copy_of_twelve_characters(self):
        out = redact.redact(f"it starts {RANDOM[5:17]} or so", {KEY})
        self.assertNotIn(RANDOM[5:17], out)

    def test_eleven_characters_are_left(self):
        self.assertIn(RANDOM[5:16], redact.redact(f"see {RANDOM[5:16]} here", {KEY}))

    def test_other_case(self):
        out = redact.redact(f"KEY: {RANDOM.upper()}", {KEY})
        self.assertNotIn(RANDOM.upper(), out)
        out = redact.redact(f"key {RANDOM[3:20].lower()}!", {KEY})
        self.assertNotIn(RANDOM[3:20].lower(), out)

    def test_variable_name_is_kept(self):
        out = redact.redact(f"PAYMENT_API_KEY={KEY} lives in .env", {KEY})
        self.assertIn("PAYMENT_API_KEY", out)
        self.assertNotIn(RANDOM, out)

    def test_patterns_without_knowing_the_value(self):
        samples = ["sk-ant-" + "a" * 30, "ghp_" + "b" * 36, "github_pat_" + "c" * 40, "AKIA" + "D" * 16,
                   "xoxb-" + "1234567890-abc", "npm_" + "e" * 36, "sk_live_" + "f" * 24, "Bearer " + "g" * 30]
        for sample in samples:
            with self.subTest(sample=sample[:8]):
                self.assertNotIn(sample[-10:], redact.redact(f"value {sample} end"))

    def test_url_credentials_keep_the_user_and_host(self):
        # Built from pieces, so this file never holds a URL with a password in it (./check looks).
        url = "postgres://app" + ":" + "{}" + "@db.local:5432/shop"
        out = redact.redact("db at " + url.format("hunter2pass"))
        self.assertEqual(out, "db at " + url.format("[secret]"))

    def test_named_secret_values(self):
        self.assertEqual(redact.redact("API_TOKEN=abc123def456"), "API_TOKEN=[secret]")
        self.assertEqual(redact.redact("password: 'hunter22'"), "password: [secret]")

    def test_plain_text_is_untouched(self):
        text = "Receipt dates are ISO 8601 (YYYY-MM-DD) because the import parses them. See src/api/orders.js."
        self.assertEqual(redact.redact(text, {KEY}), text)

    def test_redact_is_stable(self):
        once = redact.redact(f"k {KEY} and API_TOKEN=abc123def456", {KEY})
        self.assertEqual(redact.redact(once, {KEY}), once)


class RedactFile(unittest.TestCase):
    def test_rewrites_in_place(self):
        holder, project = temp_project({"note.md": f"key {KEY}\n"})
        try:
            self.assertTrue(redact.redact_file(project / "note.md", {KEY}))
            self.assertNotIn(RANDOM, (project / "note.md").read_text())
            self.assertFalse(redact.redact_file(project / "note.md", {KEY}))
        finally:
            holder.cleanup()


class ReviewPoints(unittest.TestCase):
    """The reviewer's redaction points: no over-redaction, whole tokens, a catch-all, vendor folders,
    the person's own lines, and every route into memory."""

    def setUp(self):
        self.holder, self.project = temp_project({
            ".env": f"NODE_ENV=development\nDB_HOST=localhost\nDB_USER=postgres\nLOG_LEVEL=info\nPAYMENT_API_KEY={KEY}\n"
                    "DB_PASSWORD=abc123\nSESSION_SEED=Zq8Lm2Xv9Rt4Pb7Nc1\n",
            ".gitignore": ".env\nnode_modules/\nlocal.cfg\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_ordinary_env_values_are_not_secrets(self):
        secrets = redact.known_secrets(self.project)
        for word in ("development", "localhost", "info"):  # G3-U (review): an allow-list by name and value
            self.assertNotIn(word, secrets)
        self.assertIn("postgres", secrets)  # a user name isn't on the allow-list
        self.assertIn(KEY, secrets)                    # named KEY
        self.assertIn("abc123", secrets)               # named PASSWORD
        self.assertIn("Zq8Lm2Xv9Rt4Pb7Nc1", secrets)   # random-looking, whatever its name
        text = "Run in development against localhost with the database user."
        self.assertEqual(redact.redact(text, secrets), text)

    def test_a_known_secret_is_matched_as_a_whole_token_only(self):
        secrets = redact.known_secrets(self.project)
        self.assertEqual(redact.redact("build abc1234567 here", secrets), "build abc1234567 here")
        self.assertEqual(redact.redact("the password is abc123.", secrets), "the password is [secret].")

    def test_long_random_tokens_are_caught_whatever_their_source(self):
        self.assertEqual(redact.redact("token Zx9Qm2Lp7Rt4Vb8Nc3Kd6Wf1Hs5Jy0 here"), "token [secret] here")
        for kept in ("commit 3cbd0890a1b2c3d4e5f60718293a4b5c6d7e8f90", "src/ui/receipt.js", "test_formats_receipt_date_nicely",
                     "make deploy TARGET=eu-central-2"):
            self.assertEqual(redact.redact(kept), kept)

    def test_vendor_folders_are_left_out_before_the_file_cap(self):
        for n in range(redact.MAX_FILES + 50):
            path = self.project / "node_modules" / f"pkg{n}" / "config.env"
            path.parent.mkdir(parents=True)
            path.write_text("X=1\n")
        (self.project / "local.cfg").write_text("api_key: Lk3Jh8Gf2Ds9Ap4Qw7Ez\n")
        self.assertIn("Lk3Jh8Gf2Ds9Ap4Qw7Ez", redact.known_secrets(self.project))

    def run_hook(self, script, data):
        import json, subprocess, sys
        from tests.unit.helpers import SCRIPTS
        subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps({"session_id": "s", **data}),
                       capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(self.project), "PATH": "/usr/bin:/bin"},
                       timeout=30)

    def test_the_persons_claude_md_changes_only_where_a_secret_is(self):
        (self.project / "CLAUDE.md").write_text(f"# Shop\n\nRun in development on localhost.\nThe key is {KEY}.\n")
        self.run_hook("after_edit.py", {"tool_name": "Edit", "tool_input": {"file_path": str(self.project / "CLAUDE.md")}})
        self.assertEqual((self.project / "CLAUDE.md").read_text(), "# Shop\n\nRun in development on localhost.\nThe key is [secret].\n")

    def test_a_bash_write_to_memory_is_redacted(self):
        (self.project / "CLAUDE.md").write_text(f"# Shop\nkey {KEY}\n")
        self.run_hook("after_bash.py", {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                        "tool_input": {"command": f"echo 'key {KEY}' >> CLAUDE.md"},
                                        "tool_response": {"stdout": "", "stderr": ""}})
        self.assertNotIn(RANDOM, (self.project / "CLAUDE.md").read_text())

    def test_stop_sweeps_the_plugins_files_and_not_the_persons(self):
        """Pre-submit review: the sweep is limited to the plugin's own files under .claude/."""
        record = self.project / ".claude" / "memory" / "notes.md"
        record.parent.mkdir(parents=True)
        record.write_text(f"---\nkind: fact\nstatus: active\n---\nremember {RANDOM[4:20]}\n")
        theirs = self.project / ".claude" / "notes.md"
        theirs.write_text(f"remember {RANDOM[4:20]}\n")
        self.run_hook("on_stop.py", {"stop_hook_active": False})
        self.assertNotIn(RANDOM[4:20], record.read_text())
        self.assertIn(RANDOM[4:20], theirs.read_text())


if __name__ == "__main__":
    unittest.main()
