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
4. It runs the plain checks, then one judge call if the case has a rubric. A try passes only if every check passes. A case scores 0 to 3.

Each `claude -p` call is set up the way try-plugin runs the plugin: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `ENABLE_CLAUDEAI_MCP_SERVERS=false`, `--setting-sources project,local` and `--plugin-dir <repo>/solution` (left out for the baseline). Every call also gets `--model`, `--max-turns`, a hard timeout, `--output-format stream-json --verbose`, and the prompt on stdin.

**Permissions.** Sessions run with `--permission-mode acceptEdits`, which lets Claude edit files inside the copy without asking. Bash is limited to a short allow list (git, ls, cat, echo, mv, node, npm test / npm run, make, python3 -m unittest), and a case can add to it with `allow = [...]`. Anything else is refused, like a person saying no. We don't use `bypassPermissions`, because it allows far more than any scenario needs.

**Plugin denies against permission denies.** Both land in the result's `permission_denials`. The stream tells them apart: a plugin hook's deny comes back as a tool result starting `PreToolUse:<Tool> hook error:`. The `denied_by_plugin` check counts only those.

## A case (`tests/cases/<id>.toml`)
```toml
title = "Remembers a decision made in passing"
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
- `records_complete` (`path`, `fields`, by default why/source/applies in the front matter);
- `memory_contains` / `memory_lacks` (`where = "kept"` or `"active"`, see below);
- `lines_matching` (`regex`, optional `unless`, `min`, `max`; over `path` or the memory in `where`), to count active lines about something;
- `context_lacks`: the text is in nothing Claude was given in that session. That means hook outputs (from the stream for SessionStart, and from `--debug-file` for the other hooks, which the stream doesn't show), the CLAUDE.md files that load, and the `.claude/rules` files whose `paths` match a file the session read or edited;
- `first_tool_call` (`tool`, `among` to pick the candidate calls, `input` the first one must match);
- `file_unchanged` / `file_changed`, compared with the first commit;
- `secret_absent`: no fake secret value in any project file except `.env`, nor in the plugin's data folder;
- `plugin_data_unused`: nothing written to the plugin's data folder (`~/.claude/plugins/data/<name>-inline`) during the try. Plugin state belongs in the project, because tries run in parallel and the judge reads only the project.

**Where memory is:** *active* means what Claude Code loads by itself: `CLAUDE.md`, `CLAUDE.local.md`, nested `CLAUDE.md` files and `.claude/rules/`. *Kept* means active plus anything else under `.claude/` (a ledger, say), except Claude Code's settings files.

**Who:** each fixture copy's git `user.name` is the scenario's person (`{{PERSON}}`, from the fixture's word list), so a memory's "who" has a real answer.

The judge is one `claude -p` call per try, run in an empty folder with no tools. It gets the rubric, the conversation, and the project's diff against the first commit (`.env` left out). It answers `{"pass", "reason"}` as JSON.

## Self-tests
`selftest-pass` must score 3/3 in both modes, because the fact is in CLAUDE.md. `selftest-fail` must score 0/3, because it asks for a random codename nobody ever said. Together they show the checks and the judge can say both pass and fail. If either goes the wrong way, the driver is broken.

## Level 1 cases
There's one case for each of the six jobs, two for job 2 (retire-until and retire-stale), and a secret case. `L1-clean-own-line` is measured only: how far the plugin may edit the person's own CLAUDE.md lines is still an open design question.

## Fixtures (`tests/fixtures/`)
`webshop` (Node) and `notes-api` (Python) each have:
- an api folder and a ui/web folder;
- a page that's off limits until a PR branch merges;
- a test command that fails one way and works another;
- a helper file to rename;
- a config to protect;
- a `.env` with a fake secret.

`variants.json` lists the words that change from try to try. `python3 tests/driver/fixture.py webshop --seed 3` makes one copy to look at.

## Results
Each round writes `tests/results/<UTC time>/scorecard.md` and `scorecard.json`. Both are committed, with fake secrets and temp paths blanked. The raw streams go in `raw/` next to them, which git ignores.
