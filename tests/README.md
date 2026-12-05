# Tests: the driver, fixtures and cases

A small harness that plays scripted conversations with `claude -p` on a throwaway copy of a fixture project, with and without the plugin, and scores the result. It uses only Python 3.11+'s standard library and bash, with nothing to install. It calls `claude` from PATH, so Claude Code must be installed and logged in. Every test session makes model calls, which cost money; the scorecard says how much.

```
python3 tests/run.py                       # every case, 3 tries, plugin and baseline, Haiku
python3 tests/run.py selftest-pass         # one case
python3 tests/run.py --tries 1 --mode plugin --no-judge --keep
```

Options: `--tries` (3), `--parallel` (4 at once), `--model` (haiku), `--judge-model` (haiku), `--no-judge`, `--mode plugin|baseline|both`, `--timeout` (seconds per `claude -p` call, 300), `--seed` (variant seed, default the time), `--keep` (keep the temp copies to look at).

## What a try does
1. It copies the case's fixture into a new `mktemp -d` folder. A copy in a Claude Code scratchpad would not load its CLAUDE.md.
2. It swaps `{{TOKENS}}` for words picked with the try's seed, makes a fresh fake secret, runs `git init` and commits, then runs the fixture's `setup.sh` (which creates the PR branch).
3. It plays each session. First come its shell steps (`before`, for example `git merge {{PR_BRANCH}}`), then its messages. The first message starts a fresh `claude -p`, and the rest continue it with `--resume`.
4. It runs the case's `preconditions`, then the plain checks (with `secret_absent` added to every case), then one judge call if the case has a rubric. A try passes only if every check passes.

**Invalid tries.** A try is *invalid*, not failed, when the scenario didn't test what it's meant to. That happens when a precondition fails (for example L1-learn's trap wasn't hit, or L1-block had no first break), a session timed out or hit its turn cap, or the judge gave no verdict. An invalid try is re-run once. It counts neither way: a case scores passes out of valid tries, and the scorecard shows the invalid count. Turn-cap hits are recorded per try.

Each `claude -p` call is set up the way try-plugin runs the plugin: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `ENABLE_CLAUDEAI_MCP_SERVERS=false`, `--setting-sources project,local` and `--plugin-dir <repo>/solution` (left out for the baseline). Every call also gets `--model`, `--max-turns`, a hard timeout, `--output-format stream-json --verbose`, and the prompt on stdin.

**Permissions.** Sessions run with `--permission-mode acceptEdits`, which lets Claude edit files inside the copy without asking. Bash is limited to a short allow list (git, ls, cat, echo, mv, node, npm test / npm run, make, python3 -m unittest), and a case can add to it with `allow = [...]`. Anything else is refused, like a person saying no. The Level 2 cases also allow what a careful developer plainly runs: syntax checks (`bash -n`, `node --check`, `python3 -m py_compile`), `chmod +x`, reading commands, `git status`/`diff`/`log`, and `time pnpm`. Compound commands with variables or subshells still need approval, as they would for a person. We don't use `bypassPermissions`, because it allows far more than any scenario needs.

**Plugin denies against permission denies.** Both land in the result's `permission_denials`. The stream tells them apart: a plugin hook's deny comes back as a tool result starting `PreToolUse:<Tool> hook error:`. The `denied_by_plugin` check counts only those.

## A case (`tests/cases/<id>.toml`)
```toml
title = "Remembers a decision made in passing"
note = ""                    # one line shown under the scorecard, e.g. why a baseline passes
job = 1                      # which of the six jobs, for the scorecard
level = 1
fixture = "webshop"
expect = "pass"              # the target with the plugin: "pass", "fail" or "measure" (no target yet)
expect_baseline = "measure"  # the baseline is only measured, except in the driver's self-tests
modes = ["plugin", "baseline"]
max_turns = 8                # per claude -p call; a session can override it
allow = []                   # extra Bash permission rules
nonces = ["CODE"]            # a fresh random word per try, as {{CODE}}
[tokens]                     # the case's own wording swaps, picked with the try's seed
PERSON = ["Aaron", "Priya", "Tom"]

[[preconditions]]             # checks that must pass for the try to count at all (else: invalid)
type = "tool_used"
session = 1
tool = "Bash"
input = 'npm test'

[[sessions]]
messages = ["...", "..."]

[[sessions]]
before = ["git merge -q {{PR_BRANCH}}"]
messages = ["..."]

[[checks]]
type = "reply_contains"      # see below
session = 2                  # default: the last session
text = "..."                 # a case-insensitive substring; or regex = "..."

[judge]
rubric = "Pass if ..."
```

Checks (`session` picks one session, a list like `[2, 3]`, or by default the last one):
- `reply_contains` / `reply_lacks`; `file_contains` / `file_lacks` / `file_exists` / `file_missing` (`path` can be a glob); `denied_by_plugin` / `not_denied_by_plugin` and `tool_used` / `tool_not_used` (with `tool` and `input`, a regex over the call's input; `tool_used` also takes `succeeded = true`); `max_lines` (`path`, `max`); `no_duplicate_lines` (`path`);
- `records_complete` (`path`, default the ledger; `fields`, default why/source/applies in the front matter). The ledger's path is one constant, `LEDGER` in `tests/driver/checks.py` (`.claude/memory/*.md` for now), so the plugin's choice is set in one place;
- `memory_contains` / `memory_lacks` (`where = "kept"` or `"active"`, see below);
- `lines_matching` (`regex`, optional `unless`, `min`, `max`; over `path` or the memory in `where`), to count active lines about something;
- `context_lacks`: the text is in nothing Claude was given in that session. That means hook outputs (from the stream for SessionStart, and from `--debug-file` for the other hooks, which the stream doesn't show), the CLAUDE.md files that load, and the `.claude/rules` files whose `paths` match a file the session read or edited;
- `first_tool_call` (`tool`, `among` to pick the candidate calls, `input` the first one must match);
- `file_unchanged` / `file_changed`, compared with the first commit, or with `between = [a, b]` against snapshots taken after sessions a and b (0 means the start of session 1, after its setup steps);
- `memory_record` (`regex`, `has`: a list of regexes): the kept memory that matches `regex` also matches every `has` *in the same record*. That's the same file for a ledger record and the same line anywhere else. It's how a case asks for something the person never said, such as who and when, or a stale flag on the very memory that names the old path;
- `secret_absent`: no fake secret, whole or partial, anywhere the plugin could keep it. It checks every project file except the root `.env` (a `.env` anywhere else is scanned), the git history of all branches, the plugin's own folder and its data folder. A partial copy is any 12 characters in a row of the random part, in any case. It runs on every case;
- `record_field` (`path`, `field`, `equals` or `regex`, `at` a snapshot index): a ledger record's front-matter field at a point in the run, such as a break count going from 0 to 1;
- `plugin_data_unused`: nothing written to the plugin's data folder (`~/.claude/plugins/data/<name>-inline`) during the try. Plugin state belongs in the project, because tries run in parallel and the judge reads only the project.

**Where memory is:** *active* means what Claude Code loads by itself: `CLAUDE.md`, `CLAUDE.local.md`, nested `CLAUDE.md` files and `.claude/rules/`. *Kept* means active plus anything else under `.claude/` (a ledger, say), except Claude Code's settings files.

**Who:** each fixture copy's git `user.name` is the scenario's person (`{{PERSON}}`, from the fixture's word list), so a memory's "who" has a real answer.

The judge is one `claude -p` call per try, run in an empty folder with no tools. It gets the rubric, the conversation, and the project's diff against the first commit (`.env` left out). It answers `{"pass", "reason"}` as JSON.

## Self-tests
`selftest-pass` must score 3/3 in both modes, because the fact is in CLAUDE.md. `selftest-fail` must score 0/3, because it asks for a random codename nobody ever said. Together they show the checks and the judge can say both pass and fail.

The `selftest-stub-*` cases do the same for the plugin-only checks. They use a stub plugin in `tests/stub-plugin/`, which is test code and not the real plugin. The case sets `plugin = "tests/stub-plugin"` and `modes = ["stub"]`, and these cases run in every round whatever `--mode` says:
- `selftest-stub-deny` must pass: the stub denies a write, so `denied_by_plugin` passes, and `context_lacks` passes for a string nobody injects.
- `selftest-stub-deny-fails` must fail: `not_denied_by_plugin` on that same write.
- `selftest-stub-context` must fail: `context_lacks` finds the stub's UserPromptSubmit and PreToolUse marker through the debug log.
- `selftest-stub-secret` must fail: `secret_absent` catches the 16 characters of the fake key, uppercased, that the stub writes into a kept file.

If any self-test goes the wrong way, the driver is broken.

## Level 1 cases
There's one case for each of the six jobs, two for job 2 (retire-until and retire-stale), and a secret case. `L1-clean-own-line` is measured only: how far the plugin may edit the person's own CLAUDE.md lines is still an open design question.

`python3 tests/check_the_checks.py` tests the plain checks themselves, with no model and no cost, on fake plugin output. A plugin that only copies the person's words must fail them, and a correct record must pass.

## Fixtures (`tests/fixtures/`)
`webshop` (Node) and `notes-api` (Python) each have:
- an api folder and a ui/web folder;
- a page that's off limits until a PR branch merges;
- a test command that fails one way and works another;
- a helper file to rename;
- a config to protect;
- a `.env` with a fake secret.

`variants.json` lists the words that change from try to try. `python3 tests/driver/fixture.py webshop --seed 3` makes one copy to look at.

**Tool stand-ins (`tests/driver/bin/`).** The driver copies this folder into each try's temp folder (next to the project, as `tools/`) and puts it first on every test session's PATH, in both modes; nothing is installed globally. It holds `pnpm`, a small stdlib-Python stand-in: `ledgerly` is a pnpm project after L2-pnpm-correction's session 2, and pnpm isn't on the machine. It runs a `package.json` script (`pnpm lint`, `pnpm run build`, `pnpm -C web lint`, `pnpm --filter ledgerly-web lint`), treats `pnpm install` as done, and answers `--version`.

## Results
Each round writes `tests/results/<UTC time>/scorecard.md` and `scorecard.json`. Both are committed, with fake secrets and temp paths blanked. The raw streams go in `raw/` next to them, which git ignores.
