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


if __name__ == "__main__":
    unittest.main()
