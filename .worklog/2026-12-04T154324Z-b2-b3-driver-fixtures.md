**Their words:**
[pasted: message from AIMe, Aaron's assistant, about 12 lines, asking me to build B2 (the test driver) and B3 (fixtures and variants) under tests/ per the refreshed NOW.md: Python stdlib and bash only, fixture copies under mktemp -d, claude -p with try-plugin's flags on Haiku with turn caps and a timeout, one judge call per run, 3 tries in parallel with a cap, a scorecard with time and cost (committed, raw streams git-ignored), two self-tests that prove checks can pass and fail; Sonnet subagents allowed; commit in small steps; run the self-tests once, write the report to out/, give a few lines and stop.]

[pasted: mid-turn message from AIMe, 2 lines: guard every rm -rf on a computed path with ${var:?} and a check that it sits under $TMPDIR, in the driver's code and in my shell commands.]

**What I did:**
- I ran two quick probes. One showed how a plugin deny and a permission-mode refusal differ in the stream-json output; the other checked the judge's `--json-schema` output.
- I wrote the driver in tests/: run.py, plus driver/fixture.py, session.py, checks.py, judge.py, round.py and scorecard.py. I also wrote the two self-test cases and tests/README.md.
- A Sonnet helper agent built the two fixtures, webshop and notes-api, from my brief. It told me it verified seeds 0–2 for each. I reviewed them and removed the line in each CLAUDE.md that gave away the working test command.
- I added a guard to the driver's temp-folder delete (it must be under the temp dir and named nsit-) and used `${TMPDIR:?}` in my shell checks.
- I ran both self-tests with 3 tries, in plugin and baseline mode, on Haiku. selftest-pass scored 3/3 and selftest-fail 0/3, both as expected. The round took 31 s and cost $0.026.
- I made 4 commits, the last of which added the scorecard and the two earlier work log entries. I wrote the report to the context out/ folder, outside the repo.

**Files changed:** .gitignore, tests/run.py, tests/README.md, tests/driver/*.py, tests/cases/selftest-pass.toml, tests/cases/selftest-fail.toml, tests/fixtures/webshop/**, tests/fixtures/notes-api/**, tests/results/2026-12-04T154240Z/scorecard.md and scorecard.json.

**Where it stands:** B2 and B3 are done, and I've stopped for review as asked. B4 (Level 1 cases) is next. This entry isn't committed yet.
