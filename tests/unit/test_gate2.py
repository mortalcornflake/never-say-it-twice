"""G2-fix-4: the conditions for gate 2. Written before the fixes.

1. Command rules forbid the whole forbidden command, never the recommended one, and match only in
   command position; break counting counts only a run of the forbidden command.
2. A freeze from a person's CLAUDE.md line ends when its `until` is met (date, PR, branch).
3. Redaction: JWTs; hex only as a commit hash at 7-12 or 40 characters; the ignored-files listing
   doesn't descend into node_modules; the person's line copied into a record is redacted at the write.
4. Served lines say where they apply; a decision carried by the person's own edited line isn't
   served a second time.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import json
import re
import subprocess
import sys
import unittest

from tests.unit.helpers import SCRIPTS, temp_project
import ledger  # noqa: E402
import protect  # noqa: E402
import redact  # noqa: E402
import serve  # noqa: E402


def hook(script, project, data):
    done = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps({"session_id": "s", **data}),
                          capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"},
                          timeout=30)
    return json.loads(done.stdout) if done.stdout.strip() else None


def forbids(text, command):
    return any(re.search(p, command) for p in protect.forbidden_commands(text))


class CommandRules(unittest.TestCase):
    RULE = "Use `npm run test:unit`, not `npm test`."

    def test_the_whole_forbidden_command_and_never_the_recommended_one(self):
        self.assertTrue(forbids(self.RULE, "npm test"))
        self.assertTrue(forbids(self.RULE, "cd app && npm test -- --watch"))
        for allowed in ("npm run test:unit", "npm install", "pnpm test"):
            self.assertFalse(forbids(self.RULE, allowed), allowed)

    def test_only_in_command_position(self):
        for argument in ('grep npm package.json', 'echo "npm test"', "cat notes/npm test.md"):
            self.assertFalse(forbids(self.RULE, argument), argument)
        for run in ("npm test", "CI=1 npm test", "sudo npm test", "ls && npm test", "true; npm test | tee out.txt"):
            self.assertTrue(forbids(self.RULE, run), run)

    def test_unbackticked_words_up_to_the_clause_end(self):
        self.assertTrue(forbids("Run tests with `make test`, not pytest directly.", "pytest tests/"))
        self.assertTrue(forbids("Use pnpm, not npm.", "npm install"))
        self.assertFalse(forbids("Use pnpm, not npm.", "pnpm install"))
        self.assertTrue(forbids("Never force-push to main.", "git push --force origin main"))
        self.assertFalse(forbids("Never force-push to main.", "echo git push --force"))

    def test_only_a_run_of_the_forbidden_command_is_a_break(self):
        holder, project = temp_project({".claude/memory/tests.md":
                                        "---\nkind: rule\nwhy: npm test runs the browser suite\nsource: T, 2026-12-04: \"x\"\n"
                                        "applies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n" + self.RULE + "\n"})
        try:
            for command in ("npm run test:unit", "npm install", "grep npm package.json"):
                hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                                "tool_input": {"command": command}, "tool_response": {"stdout": "", "stderr": ""}})
            text = (project / ".claude/memory/tests.md").read_text()
            self.assertIn("broken: 0", text)
            hook("after_bash.py", project, {"hook_event_name": "PostToolUse", "tool_name": "Bash",
                                            "tool_input": {"command": "npm test"}, "tool_response": {"stdout": "", "stderr": ""}})
            self.assertIn("broken: 1", (project / ".claude/memory/tests.md").read_text())
        finally:
            holder.cleanup()


class PersonsFreezeEnds(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"CLAUDE.md": "# x\n\n- Don't touch src/legacy/ until 2020-01-01.\n"
                                                               "- Leave pages/pricing alone until branch pricing-v2 is merged.\n",
                                                  "src/legacy/a.js": "x\n", "pages/pricing/index.html": "x\n"})
        git = ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid"]
        for args in (["checkout", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "init"],
                     ["checkout", "-q", "-b", "pricing-v2"], ["commit", "-q", "--allow-empty", "-m", "redesign"],
                     ["checkout", "-q", "main"]):
            subprocess.run(git + args, cwd=self.project, check=True, capture_output=True)

    def tearDown(self):
        self.holder.cleanup()

    def decision(self, path):
        out = hook("before_tool.py", self.project, {"tool_name": "Edit", "tool_input": {"file_path": str(self.project / path)}})
        return (out or {}).get("hookSpecificOutput", {}).get("permissionDecision")

    def test_a_past_date_ends_the_freeze(self):
        self.assertIsNone(self.decision("src/legacy/a.js"))

    def test_a_branch_freeze_holds_until_the_merge_and_ends_after(self):
        self.assertEqual(self.decision("pages/pricing/index.html"), "deny")
        subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "merge", "-q", "--no-edit", "pricing-v2"],
                       cwd=self.project, check=True, capture_output=True)
        self.assertIsNone(self.decision("pages/pricing/index.html"))
        self.assertIn("until branch pricing-v2 is merged", (self.project / "CLAUDE.md").read_text())  # the person's line is untouched


class Redaction(unittest.TestCase):
    def test_jwts_are_secrets(self):
        jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dBjftJeZ4CVPmB92K27uhbUJU1p1r_wW1gFWFOEjXk"
        self.assertEqual(redact.redact(f"token {jwt} here", catch_all=False), "token [secret] here")

    def test_hex_is_a_commit_hash_only_at_7_to_12_or_40(self):
        for sha in ("3cbd089", "3cbd0890a1b2", "3cbd0890a1b2c3d4e5f60718293a4b5c6d7e8f90"):
            self.assertEqual(redact.redact(f"commit {sha}"), f"commit {sha}")
        for key in ("4f9a2c7e1b8d3f6a0e5c9b2d7f1a4e8c", "4f9a2c7e1b8d3f6a0e5c9b2d7f1a4e8c" * 2):
            self.assertEqual(redact.redact(f"key {key}"), "key [secret]")
            self.assertEqual(redact.redact(f"key {key}", catch_all=False), f"key {key}")  # the person's own lines

    def test_ignored_folders_are_listed_as_folders(self):
        holder, project = temp_project({".gitignore": "node_modules/\nsecrets/\n", "secrets/local.cfg": "api_key: Lk3Jh8Gf2Ds9Ap4Qw7Ez\n"})
        try:
            for n in range(300):
                path = project / "node_modules" / f"p{n}" / "x.env"
                path.parent.mkdir(parents=True)
                path.write_text("TOKEN=Mq7Lp2Xr9Tz4Vb8Nc1Kd\n")
            self.assertEqual(redact.ignored_files(project), [project / "secrets/local.cfg"])
            self.assertIn("Lk3Jh8Gf2Ds9Ap4Qw7Ez", redact.known_secrets(project))
        finally:
            holder.cleanup()

    def test_the_persons_line_is_redacted_when_written_into_a_record(self):
        holder, project = temp_project({".env": "PAYMENT_API_KEY=pay_live_Q7rT2vX9kLmN4pBz8sWc1yHd6fJg3aE5\n",
                                        "CLAUDE.md": "# x\n\n- Deploy with `make deploy TARGET=fra-1 KEY=pay_live_Q7rT2vX9kLmN4pBz8sWc1yHd6fJg3aE5`.\n"})
        try:
            hook("on_prompt.py", project, {"prompt": "Correction: deploys now go to TARGET=ams-2. The fra-1 target was removed."})
            self.assertNotIn("Q7rT2vX9kLmN4pBz", (project / ".claude/never-say-it-twice/pending.json").read_text())
            hook("on_stop.py", project, {"stop_hook_active": False})
            reply = "```nsit-memory\ntopic: deploy target\nkind: decision\nwhy: fra-1 removed\nsource: x\n---\nDeploy to ams-2.\n```"
            hook("on_stop.py", project, {"stop_hook_active": True, "last_assistant_message": reply})
            for path in (project / ".claude").rglob("*"):
                if path.is_file():
                    self.assertNotIn("Q7rT2vX9kLmN4pBz", path.read_text(), path)
        finally:
            holder.cleanup()


def record(topic, body, applies="everywhere", source='Priya, 2026-12-04: "words"'):
    return (f".claude/memory/{topic}.md", f"---\nkind: decision\nwhy: a reason\nsource: {source}\napplies: {applies}\n"
                                          f"until: none\nstatus: active\nbroken: 0\n---\n{body}\n")


class Served(unittest.TestCase):
    def test_a_record_that_also_names_the_old_value_is_still_recognised(self):
        holder, project = temp_project(dict([
            ("CLAUDE.md", "# x\n\n- Deploy with `make deploy TARGET=prod-b`.\n"),
            record("deploy", "Deploys now go to TARGET=prod-b. The prod-a target was removed.",
                   source='Lena, 2026-12-04: "Correction..." (replaces CLAUDE.md, line 3: "- Deploy with `make deploy TARGET=prod-a`.")'),
        ]))
        try:
            serve.regenerate(project)
            self.assertEqual(len([l for l in (project / "CLAUDE.md").read_text().splitlines() if "prod-b" in l]), 1)
        finally:
            holder.cleanup()

    def test_a_source_that_also_says_what_the_line_became_is_still_recognised(self):
        holder, project = temp_project(dict([
            ("CLAUDE.md", "# x\n\n- Deploy with `make deploy TARGET=prod-b`.\n"),
            record("deploy", "Deploy with `make deploy TARGET=prod-b`. The fra-1 target no longer exists.",
                   source='Lena, 2026-12-04: "Correction..." Also CLAUDE.md, line 3: "- Deploy with `make deploy TARGET=fra-1`.", '
                          'now updated to TARGET=prod-b.'),
        ]))
        try:
            serve.regenerate(project)
            self.assertEqual(len([l for l in (project / "CLAUDE.md").read_text().splitlines() if "prod-b" in l]), 1)
        finally:
            holder.cleanup()

    def test_a_project_name_in_claudes_record_doesnt_count_as_a_new_value(self):
        # G3-C gate, L1-clean-own-line: the record named the project (notes-api), which the person's edited
        # line doesn't contain, so the record was served beside it. New values come from the person's words.
        holder, project = temp_project(dict([
            ("CLAUDE.md", "# notes-api\n\n- Deploy with `make deploy TARGET=eu-central-2`.\n"),
            record("deploy-target", "Deploy notes-api with `make deploy TARGET=eu-central-2`. The eu-west-1 target no longer exists.",
                   source='Lena, 2026-12-04: "deploys now go to TARGET=eu-central-2. The eu-west-1 target was removed last week." '
                          '(replaces CLAUDE.md, line 3: "- Deploy with `make deploy TARGET=eu-west-1`.")'),
        ]))
        try:
            serve.regenerate(project)
            self.assertEqual(len([l for l in (project / "CLAUDE.md").read_text().splitlines() if "eu-central-2" in l]), 1)
        finally:
            holder.cleanup()

    def test_each_line_says_where_it_applies(self):
        everywhere = {"id": "a", "meta": {"applies": "everywhere", "why": "w", "source": "P, 2026-12-04"}, "body": "Use ISO dates."}
        receipts = {"id": "b", "meta": {"applies": "receipts", "why": "w", "source": "P, 2026-12-04"}, "body": "Use ISO dates."}
        scoped = {"id": "c", "meta": {"applies": "src/api/**", "why": "w", "source": "P, 2026-12-04"}, "body": "Errors are {error}."}
        self.assertIn("applies everywhere", serve.line_for(everywhere))
        self.assertIn("applies to receipts", serve.line_for(receipts))
        self.assertIn("applies in src/api/**", serve.line_for(scoped))

    def test_a_decision_the_persons_own_line_carries_is_not_served_twice(self):
        holder, project = temp_project(dict([
            ("CLAUDE.md", "# x\n\n- Deploy with `make deploy TARGET=ams-2`.\n"),
            record("deploy", "Deploy with `make deploy TARGET=ams-2`.",
                   source='Maya, 2026-12-04: "Correction..." (replaces CLAUDE.md, line 3: "- Deploy with `make deploy TARGET=fra-1`.")'),
            record("dates", "Receipt dates are ISO."),
        ]))
        try:
            serve.regenerate(project)
            text = (project / "CLAUDE.md").read_text()
            self.assertEqual(len([l for l in text.splitlines() if "TARGET=ams-2" in l]), 1)
            self.assertIn("Receipt dates are ISO.", text)
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
