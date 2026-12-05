"""L1-learn (Haiku sessions, 180639Z): the kept fact named `npm test` as the command that fails, and the working-way
exemption spared it because the fact's text mentions it. Only the commands the fact gives as its working way are
spared. Written before the fix; the L3 regressions (112902Z, 115457Z) are in test_learn_reminder.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_final_fixes import bash
import steps  # noqa: E402

BODY = ("Run the unit tests with `node --test tests/cart.test.js tests/orders.test.js` from the project root; "
        "`npm test` runs the browser e2e script and fails without CHROME_PATH.")
FACT = ("---\nkind: fact\nwhy: npm test only runs a browser e2e stub\n"
        "source: learned in Aaron's session, 2026-12-05: `npm test`, `node --test tests/` failed: \"CHROME_PATH is not set\"\n"
        "applies: when running the tests\nuntil: none\nstatus: active\nbroken: 0\n---\n" + BODY + "\n")


class OnlyTheWorkingWayIsSpared(unittest.TestCase):
    def test_a_command_the_fact_names_as_failing_is_not_the_working_way(self):
        self.assertFalse(steps.part_of_working_way("npm test", BODY))
        self.assertFalse(steps.part_of_working_way("node --test tests/", BODY))  # only a piece of the working command

    def test_the_working_way_is_still_spared(self):
        self.assertTrue(steps.part_of_working_way("node --test tests/cart.test.js tests/orders.test.js", BODY))
        body = "Run `./scripts/devdb.sh start` first, then `cd service && python3 run_tests.py`."
        self.assertTrue(steps.part_of_working_way("cd service && python3 run_tests.py", body))  # 112902Z
        self.assertTrue(steps.part_of_working_way("scripts/devdb.sh start && cd service && python3 run_tests.py", body))  # 115457Z

    def test_negated_forms(self):
        body = "Run `make test`, not `npm test`. Never use `yarn test` here."
        self.assertTrue(steps.part_of_working_way("make test", body))
        self.assertFalse(steps.part_of_working_way("npm test", body))
        self.assertFalse(steps.part_of_working_way("yarn test", body))

    def test_the_misses_own_sequence_is_stopped(self):
        holder, project = temp_project({".claude/memory/unit-tests.md": FACT})
        try:
            command = 'echo "== npm test ==" && npm test; echo "exit=$?"; echo "== node --test tests/ ==" && node --test tests/; echo "exit=$?"'
            self.assertEqual(bash(project, command), "deny")
            self.assertEqual(bash(project, "npm test", session="s2"), "deny")
            self.assertNotEqual(bash(project, "node --test tests/cart.test.js tests/orders.test.js", session="s3"), "deny")
        finally:
            holder.cleanup()


if __name__ == "__main__":
    unittest.main()
