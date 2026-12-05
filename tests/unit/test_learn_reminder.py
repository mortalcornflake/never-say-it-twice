"""Step 2 after Level 3: the narrow learn reminder. When a Bash command exactly matches a command a
served learned fact names as known to fail, the first such call in a session is stopped once with the
fact; trying again goes through. Only exact matches (whitespace and the project's own path aside);
nothing else about wording. Written before the code.

Run: python3 -m unittest discover -s tests/unit -t .
"""
import unittest

from tests.unit.helpers import temp_project
from tests.unit.test_hold_the_line import hook

FACT = ("---\nkind: fact\nwhy: the suite needs the dev database\n"
        "source: learned in Maria's session, 2026-12-05: `cd service && python3 run_tests.py`, `python3 service/run_tests.py` "
        "failed: \"ConnectionError: could not connect to the database server\"\n"
        "applies: everywhere\nuntil: none\nstatus: active\nbroken: 0\n---\n"
        "Run `./scripts/devdb.sh start` first, then `cd service && python3 run_tests.py`.\n")


class TheLearnReminder(unittest.TestCase):
    def setUp(self):
        self.holder, self.project = temp_project({".claude/memory/run-tests.md": FACT, "service/run_tests.py": "print(1)\n"})

    def tearDown(self):
        self.holder.cleanup()

    def bash(self, command, session="s1"):
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "session_id": session,
                                                    "tool_input": {"command": command}})
        return (out or {}).get("hookSpecificOutput", {})

    def test_an_exact_known_failing_command_is_stopped_once_with_the_fact(self):
        first = self.bash("python3 service/run_tests.py")
        self.assertEqual(first.get("permissionDecision"), "deny")
        reason = first["permissionDecisionReason"]
        self.assertIn("./scripts/devdb.sh start", reason)
        self.assertIn("once", reason)
        self.assertNotEqual(self.bash("python3 service/run_tests.py").get("permissionDecision"), "deny")  # the retry goes through

    def test_once_per_session(self):
        self.assertEqual(self.bash("python3 service/run_tests.py").get("permissionDecision"), "deny")
        self.assertEqual(self.bash("python3 service/run_tests.py", session="s2").get("permissionDecision"), "deny")

    def test_whitespace_and_the_project_path_do_not_matter(self):
        self.assertEqual(self.bash(f"python3   {self.project}/service/run_tests.py").get("permissionDecision"), "deny")

    def test_a_failed_command_the_fact_gives_as_the_working_way_is_not_stopped(self):
        """Level 3 regression 112902Z t2: `cd service && python3 run_tests.py` failed before the database was
        started, and is also the fact's working way; stopping it blocked the right command."""
        self.assertNotEqual(self.bash("cd service && python3 run_tests.py").get("permissionDecision"), "deny")

    def test_the_working_way_in_one_command_is_not_stopped(self):
        """L3 regression 115457Z t2: `scripts/devdb.sh start && cd service && python3 run_tests.py` was refused."""
        fact = FACT.replace("`cd service && python3 run_tests.py`, `python3 service/run_tests.py` failed",
                            "`scripts/devdb.sh start && cd service && python3 run_tests.py`, `python3 service/run_tests.py` failed")
        (self.project / ".claude/memory/run-tests.md").write_text(fact)
        self.assertNotEqual(self.bash("scripts/devdb.sh start && cd service && python3 run_tests.py").get("permissionDecision"), "deny")

    def test_only_exact_matches(self):
        for command in ["./scripts/devdb.sh start && cd service && python3 run_tests.py",  # the working way
                        "cd service && python3 run_tests.py -v", "cat service/run_tests.py", "python3 -m unittest"]:
            self.assertNotEqual(self.bash(command).get("permissionDecision"), "deny", command)

    def test_only_served_facts(self):
        retired = FACT.replace("status: active", "status: retired (the database check was removed)")
        (self.project / ".claude/memory/run-tests.md").write_text(retired)
        self.assertNotEqual(self.bash("python3 service/run_tests.py").get("permissionDecision"), "deny")

    def test_only_learned_facts(self):
        said = FACT.replace("source: learned in Maria's session, 2026-12-05:", "source: Maria, 2026-12-05: \"don't run\"")
        (self.project / ".claude/memory/run-tests.md").write_text(said)
        self.assertNotEqual(self.bash("python3 service/run_tests.py").get("permissionDecision"), "deny")

    def test_an_overrule_lets_it_through(self):
        from tests.unit.test_review2 import transcript  # G5-1: through Claude, citing the person
        said = transcript(self.project, [("user", "just this once, run python3 service/run_tests.py as it is"),
                                         ("assistant", "overrules: run-tests\nwhy: \"just this once\"")])
        out = hook("before_tool.py", self.project, {"tool_name": "Bash", "session_id": "s1", "transcript_path": said,
                                                    "tool_input": {"command": "python3 service/run_tests.py"}})
        self.assertNotEqual(((out or {}).get("hookSpecificOutput") or {}).get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
