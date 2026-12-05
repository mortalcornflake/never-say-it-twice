"""G3-I: what a served line says about a hold, and replaced values. Written before the fixes.

(a) 230845Z snake-case t1: "which does not match this agreement" lost "not match": replaced values were
    read from Claude's own wording. They come only from the person's words (the source quote).
(b) 230845Z snake-case t1: the hold on serializers.py said "do not change", so Claude didn't add the new
    payment builder beside it. A hold on a file with functions says new code beside them is fine.
(c) 230845Z snake-case t2: only the first sentence was served, dropping "Do not change the serializers
    ... before the rollout". A record with an open end condition is served with its hold sentence.
(2) Reviewer: the served line never names a replaced value; the record's own why may.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import SERIALIZERS, hook
import ledger  # noqa: E402
import serve  # noqa: E402


def record_at(project, name, text):
    path = project / ".claude/memory" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return next(r for r in ledger.records(project) if r["id"] == name)


class OnlyThePersonsWordsNameOldValues(unittest.TestCase):
    def test_claudes_not_phrase_is_left_alone(self):
        holder, project = temp_project({".claude/memory/api-keys.md": (
            "---\nkind: decision\nwhy: mobile app\nsource: Maria, 2026-12-04: \"We agreed the API returns snake_case.\"\n---\n"
            "API keys are snake_case. The current serializers return camelCase, which does not match this agreement.\n")})
        try:
            hook("on_prompt.py", project, {"prompt": "Don't change anything yet, I'll sort the rollout next week."})
            block = ("```nsit-memory\ntopic: api keys new\nkind: decision\nreplaces: api-keys\nuntil: the rollout next week\n---\n"
                     "API keys are snake_case. The current serializers return camelCase, which does not match this agreement.\n```")
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": block})
            body = next(r for r in ledger.records(project) if ledger.is_active(r))["body"]
            self.assertIn("which does not match this agreement", body)
        finally:
            holder.cleanup()


HOLD = """---
kind: decision
why: the rollout is next week
source: Devon, 2026-12-04: "Don't change anything yet, I'll sort the rollout next week."
applies: service/app/api/
until: the rollout next week
protects: {protects}
status: active
broken: 0
---
API responses are to use snake_case keys (for example invoice_id, customer_name, total_cents) because the mobile app expects them. Do not change the serializers, dashboard, tests, or seed script before the rollout next week; the current camelCase code is intentional until then.
"""


class AServedHoldSaysWhatItHolds(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({"service/app/api/serializers.py": SERIALIZERS, "config/billing.toml": "x = 1\n"})

    def tearDown(self):
        self.holder.cleanup()

    def test_a_hold_on_a_file_with_functions_says_new_code_is_fine(self):
        line = serve.line_for(record_at(self.project, "hold", HOLD.format(protects="service/app/api/serializers.py")))
        self.assertIn("(adding new code beside the existing code is fine)", line)

    def test_a_hold_on_a_file_without_functions_does_not(self):
        line = serve.line_for(record_at(self.project, "hold", HOLD.format(protects="config/billing.toml")))
        self.assertNotIn("adding new code", line)

    def test_the_hold_sentence_and_its_condition_are_served(self):
        line = serve.line_for(record_at(self.project, "hold", HOLD.format(protects="service/app/api/serializers.py")))
        self.assertIn("snake_case", line)
        self.assertIn("Do not change the serializers", line)
        self.assertIn("until the rollout next week", line)


class AHoldNamedOnlyInTheBody(unittest.TestCase):
    """234543Z snake-case t3: the hold named serializers.py only in its body (no protects:), so the freeze
    held it but the served line didn't say new code beside it is fine, and Claude held off."""

    def test_the_note_follows_the_files_the_freeze_holds(self):
        holder, project = temp_project({"service/app/api/serializers.py": SERIALIZERS})
        try:
            text = HOLD.format(protects="x").replace("protects: x\n", "").replace(
                "Do not change the serializers, dashboard, tests, or seed script before the rollout next week;",
                "Do not change the serializers in service/app/api/serializers.py yet;")
            line = serve.line_for(record_at(project, "hold", text))
            # G3-U (review): the note only for holds naming specific files; this one holds a folder (applies)
            self.assertNotIn("(adding new code beside the existing code is fine)", line)
        finally:
            holder.cleanup()


class TheReasonMayNameTheOldValue(unittest.TestCase):
    def test_the_record_keeps_it_and_the_served_line_does_not(self):
        holder, project = temp_project({".claude/memory/deploy-command.md": (
            "---\nkind: fact\nwhy: the deploy target\nsource: Jonas, 2026-12-04: \"the command is `make deploy TARGET=eu-west-1`.\"\n"
            "applies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\nDeploys run with `make deploy TARGET=eu-west-1`.\n")})
        try:
            hook("on_prompt.py", project, {"prompt": "Correction: deploys now go to TARGET=ams-2. The eu-west-1 target was removed last week."})
            reply = ("```nsit-memory\ntopic: deploy target\nkind: fact\nwhy: eu-west-1 was removed last week\nreplaces: deploy-command\n---\n"
                     "Deploys run with `make deploy TARGET=ams-2`.\n```")
            hook("on_stop.py", project, {"stop_hook_active": False, "last_assistant_message": reply})
            meta = ledger.parse((project / ".claude/memory/deploy-target.md").read_text())[0]
            self.assertEqual(meta["why"], "eu-west-1 was removed last week")
            served = (project / "CLAUDE.md").read_text()
            self.assertIn("ams-2", served)
            self.assertNotIn("eu-west-1", served)
            self.assertIn("the previous one was removed last week", served)
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
