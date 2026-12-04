# never-say-it-twice

A Claude Code plugin that gives Claude a project memory. When you agree something in passing ("dates on receipts are always ISO, because the import parses them"), it keeps it as a small record that says **what**, **why**, **who said it and when**, and **where it applies**. The next session follows it without being told again.

This is an early version. It does the first job end to end: it notices a decision, keeps it with its reason and source, blanks out secrets, and brings it back in later sessions and after compaction. Retiring old memories, scoping, learning from failures, cleaning up and blocking come next. Each will be built against a test case first (see [Tests](#tests)).

## Install

From this repo's marketplace:

```
/plugin marketplace add <owner>/<repo>
/plugin install never-say-it-twice@never-say-it-twice
```

Or try it from a clone without installing it: `claude --plugin-dir /full/path/to/this-repo/solution`. The repo's `./try-plugin <project>` does the same with none of your own setup loaded.

**Needs:** `python3` (3.9 or newer, standard library only) and `git` on the PATH. There's nothing to install. Every hook fails safe: if `python3` is missing or a script errors, the hook exits quietly and never blocks or injects anything (`tests/unit/test_failsafe.py` checks this).

## How it works

All of it is plain command hooks: `solution/hooks/hooks.json`, with scripts in `solution/scripts/`.

1. **Spot** (`UserPromptSubmit`, `on_prompt.py`). A cheap check in plain code looks for cue words ("decision", "let's", "always", "never", "rule", "correction", "remember", "from now on", …) together with a reason ("because", a colon, …). When it fires, it adds a one-line note for Claude and keeps the message, redacted, until the reply ends. Every check is logged, fired or not, without the message's text, so the word lists can be tuned.
2. **Record** (`Stop`, `on_stop.py`). When the reply ends after a spotted message, the hook asks Claude once (by blocking the stop with a reason) to give the record in a fenced `nsit-memory` block in its reply. It hands Claude who said it (from `git config user.name`), today's date and the words. On the next stop, the hook reads the reply, redacts it and writes the record file itself. Claude never needs a tool for it, so no permission prompt appears. Claude Code asks before Claude edits anything under `.claude/`, even when edits are auto-accepted. The hook lets the stop through when `stop_hook_active` is set, so it never loops.
3. **Redact** (`redact.py`). Every write to memory goes through the filter, and a match becomes `[secret]`. The filter covers:
   - values from `.env` files and env-style lines in gitignored files, whole or as any 12-character piece, in any letter case;
   - key and token patterns;
   - a password written into a URL (the `user:password@host` part);
   - values whose name says they're secret.

   A variable's *name* is kept, so a memory can still say where a secret lives. A `PostToolUse` hook (`after_edit.py`) also redacts anything Claude writes to `CLAUDE.md` or under `.claude/`.
4. **Serve** (`serve.py`). What Claude reads is generated from the records and never edited by hand:
   - Records that apply everywhere become one short line each, with its why and source, in a marked section of the project's `CLAUDE.md`.
   - Records limited to paths become `.claude/rules/nsit-<record>.md` with `paths:`, so Claude Code loads them only when Claude touches a matching file. A message that names such a path also gets the record as a reminder.
5. **Survive compaction** (`SessionStart`, `on_start.py`). Every session start redacts the records and regenerates the served files. After a compaction it also re-injects a short digest of the active records, capped at 2,000 characters, because scoped rules otherwise survive compaction only as a paraphrase.

When a newer decision contradicts a line *you* wrote in `CLAUDE.md`, Claude is asked to replace that line with the normal Edit tool, so you see the change. The record keeps the old line and its source.

## What it writes, and where

Everything stays inside your project. Nothing goes to Claude Code's plugin data folder or anywhere else on your machine.

| Path | What | In git? |
|---|---|---|
| `.claude/memory/<topic>.md` | The ledger: one record per memory, with front matter `kind`, `why`, `source`, `applies`, `until`, `status`, `broken`. | Yes, so git is its history |
| `CLAUDE.md`, between `<!-- never-say-it-twice:start -->` and `<!-- never-say-it-twice:end -->` | The generated section: active records that apply everywhere. Your own lines outside the markers stay as they are. | Yes |
| `.claude/rules/nsit-<topic>.md` | Generated rules for path-scoped records. | Yes |
| `.claude/never-say-it-twice/` | Working state: the pending note between a message and the end of the reply, and the spotting log (no message text). It has its own `.gitignore`. | No |

A record looks like this:

```
---
kind: decision
why: the accounting import parses them
source: Priya, 2026-12-04: "dates on receipts are always ISO 8601 … because the accounting import parses them"
applies: everywhere
until: none
status: active
broken: 0
---
Receipt dates are ISO 8601 (YYYY-MM-DD), never localized.
```

## Network calls

None. The plugin makes no network calls and uses no API keys and no embeddings. Its hooks are local Python scripts that read and write files in your project and run `git config user.name` and `git ls-files` there. The only model involved is the Claude you're already talking to.

## Tests

`tests/` holds the test harness, written before the plugin code. It uses only Python's standard library and bash; see `tests/README.md`.

- `python3 -m unittest discover -s tests/unit -t .` runs unit tests for the redaction filter, the generated section and record saving. These are free, with no model.
- `python3 tests/check_the_checks.py` tests the harness's own checks against fake plugin output. Also free.
- `python3 tests/run.py` plays scripted multi-session scenarios with `claude -p` on throwaway copies of two fixture projects, with and without the plugin, 3 tries each, and writes a scorecard to `tests/results/`. These runs use a model, so they cost money; each scorecard records how much.

## How it was built

It was built in Claude Code by the author's agent, working under the author's direction, design and review. The plan and the tests came first, then the plugin, one tested piece at a time. The `.worklog/` folder holds the log of every step. MIT licence (see `LICENSE`).
