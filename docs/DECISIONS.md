# Design decisions

The design rules the plugin follows, each with its reason. A new mechanism gets its rule here before its code. How the rules were arrived at is in `docs/ENGINEERING.md`, and the step-by-step record is in `.worklog/`.

## Foundations

1. **Fail-safe hooks, standard library only.** Every hook command ends in `|| true`, and every script catches its own errors (`tests/unit/test_failsafe.py`).
   *Why:* a memory plugin must never break the session it serves, and the machine may not have a working `python3`.
2. **Memory is written as a block in Claude's reply and saved by the Stop hook.**
   *Why:* Claude Code asks for approval before edits under `.claude/`, even with accept-edits on. A fenced block costs no extra turn and no permission prompt.
3. **No network calls; all state inside the project.**
   *Why:* nothing leaves the machine, parallel test tries can't share state, and a reader can see everything that was kept.
4. **Model judgement first; code only for what is mechanical and recurring.**
   *Why:* every fault the reviews found in the end was code guessing intent from free wording. Facts (dates, PR numbers, merged branches, paths, exact commands) are checked in code. Intent (is this worth keeping, has this condition happened, which line does this narrow) is Claude's call, prompted by the plugin.

## Enforcement

5. **Freezes are denied from the first attempt; other rules follow a ladder.**
   *Why:* context added before a tool call reaches the model only after the call has run, so a reminder can't protect a freeze. Ordinary rules get a reminder first and a deny once broken.
6. **A deny is narrow:** one file or one command, never the rest of the task.
   *Why:* a memory that blocks ordinary work gets turned off.
7. **When unsure, nothing is blocked.** A rule read from the person's CLAUDE.md protects a path only when that path is plainly what's forbidden. A conditional rule is a condition, not a lock.
   *Why:* blocking ordinary work is worse than missing a rule.
8. **The person can overrule for one message** by naming the rule or a path.
   *Why:* the person is in charge.
9. **A once-per-session reminder for an exact known-failing command.** When a command matches, exactly, a command that an active learned fact names as failed, the first such call in a session is stopped once with the fact; a retry goes through.
   *Why:* Claude sometimes re-runs a trap it has been told about. Exact matching (whitespace and the project path aside) keeps this free of wording.

## Memory and the person's own lines

10. **The person's own CLAUDE.md lines are changed only by Claude, with Edit.** The plugin quotes the exact old and new line and asks.
    *Why:* the change is visible in the transcript and goes through the normal approval path. A hook never writes the person's file.
11. **One fact in one place.** A correction replaces the record it contradicts. The old record moves out of `.claude/memory/` (which holds only live records) to the plugin's state folder, `.claude/never-say-it-twice/history/`, marked `REPLACED (not in effect)` or `RETIRED (not in effect)` in its first line, and is never served again.
12. **A follow-up merges into the record just kept only when they share a path or topic.** A record that applies everywhere covers any follow-up. A hold on a different file is its own record.
    *Why:* Level 3's first try merged a dashboard hold into a billing rule, and retired the billing rule with it.
13. **The plugin never rewrites Claude's facts.** When something is missing, it asks again, once.

## Secrets

14. **Never keep a secret.**
    - Everything stored goes through `redact.py`.
    - `.env` values are redacted unless their names are on a short allow-list of plainly harmless ones and the value fits that kind.
    - Prose passwords, vendor key patterns, JWTs and URL passwords are caught as well.
    - A known secret's distinctive prefix (`blt_`, `sk_`, `ghp_` …) is redacted too, except in the person's own lines.

    *Why:* when unsure, redact. A reader, human or model, can take a prefix for part of the secret.
15. **A kept record names commands exactly as the person or the project writes them** (`./scripts/devdb.sh start`, not `bash scripts/devdb.sh start`).
    *Why:* a reader, human or model, can take an equivalent form for a different command.

## G4-H: three general mechanisms (after holdout 1)

None of these uses wording from `tests/holdout/`. Each must work on any wording.

16. **Narrowing a general rule.** When the person states an exception to, or a narrower rule than, a general line in their own CLAUDE.md, the own-line path rewords that line to carry the exception. It works exactly as it already does for a replaced value: visibly, through Edit, with the old line kept in history. An example is "X everywhere" against "except in A, Y".
    - **How:** the standing instruction asks Claude, when a new record narrows or makes an exception to a line in the person's CLAUDE.md, to name that line in the record (`narrows:` with the line's exact text). The plugin checks that the quoted line really is one of the person's lines, then quotes it and asks for the Edit, as for a replaced value.
    - *Why:* whether a conflict exists is judgement, so it's Claude's. Quoting the line and asking for a visible edit is mechanical, so it's the plugin's. No wording patterns are added.
17. **Learned facts carry scope and why.** The learn request asks for `applies:` as the task or paths the fact belongs to ("when running the service tests", `service/**`), and for a why that names the cause: what was missing, not only the error.
    - **How:** a learned fact that comes back with `applies: everywhere` is rejected once; the plugin asks again with the goal it already knows. It accepts "everywhere" on the second answer, as Claude's judgement.
    - *Why:* a learned how-to belongs to its task. "Everywhere" serves it where it doesn't apply.
18. **Command freezes.** A freeze or rule can name a command, not only files ("no production deploys until …" protects `deploy.sh production` and the like).
    - **How:** Claude fills `forbids:` in the record with the command as written. PreToolUse denies a matching command, in command position, from the first attempt while the hold is open, with the same retire path as file freezes. A command that only reads the script (`cat`, `ls`, `grep`) doesn't match.
    - *Why:* "don't deploy to production yet" is a freeze on an action. Serving it as context alone can't stop the first call, because PreToolUse context arrives after the call.

## G5: code does the machinery, the model does the reading

19. **Claude states what a memory covers; code stores, scopes, enforces and measures it.** Code no longer decides from the person's wording whether something is a correction or an overrule, or which paths, commands or steps a rule covers. Claude puts these in the record block as fields:
    - `replaces: <record id>` or `replaces: CLAUDE.md line <N>`: this corrects that record or that line of the person's;
    - `narrows: <the person's line>`: this makes an exception to that line;
    - `protects: <files or file::name>`: edits to these are held;
    - `forbids: <command as written>`: running this is held;
    - `steps: <commands>`: for a task rule, what must run first;
    - `overrules: <id>`: written in a short block when the person lifts a rule for this message, before the retry.

    *Why:* every fault the reviews found in the end was code guessing intent from wording, and holdout 1 showed the guesses fitted our own cases. Reading is Claude's strength. Machinery (store, scope, match a path or command, count a break) is code's.
20. **Word checks are nudges, never decisions.** A word check may add a line to Claude's context ("this may be a correction: if so, say what it replaces"), but it never replaces, protects, overrules or retires anything by itself.
21. **The person's own CLAUDE.md rules are recorded by Claude, once.** Instead of parsing the person's lines, the standing instruction asks Claude, once per project and again when CLAUDE.md changes, to record any line that forbids editing files or running commands, with `protects:`/`forbids:` and `source: CLAUDE.md line N`. It rides on Claude's first reply, so it costs no extra turn.
    - **Kept in the plugin's state** (`person_rules.json`), not the memory folder and not served: the person's line already says it, and a copy reads as a duplicate.
    - **If Claude records none,** it gets one request after a reply, listing the lines that read like rules. A word check only picks which lines to show.
    - **A protected file changed earlier in the same session** counts as the break, since the rule held before the session.

    *Why:* parsing free prose for what it protects was the most fragile code in the plugin.
22. **A freeze's first deny is a nudge.** It names the hold and its condition, and says to retry if the person has asked for this change now. A second attempt in the same turn goes through when Claude cites the person's words: an `overrules:` block, or a quote of the person's message. Otherwise it's denied again. The ladder for repeat breaks of ordinary rules stays.
    *Why:* a freeze that can't be lifted by the person who set it is worse than one that asks once.
23. **No silent failure.** A hook never blocks or breaks the session, whatever goes wrong. But when one can't run, the person sees one line for that session ("never-say-it-twice: memory is off this session because …"), and the rest of that session's hooks do nothing.
    - **No usable `python3` (3.9+):** the SessionStart command says so itself.
    - **A script error:** `ledger.safely` says so and logs the error type.

    *Why:* a memory that quietly stops working is worse than one that says it's off. A half-working memory (some hooks running, some failing) could enforce a rule without serving it, or keep without redacting.
24. **A hold never drops the lasting rule it would replace.** If a block with an `until` says it replaces a record with no end, and doesn't keep that record's decision (its first sentence), both are kept.
    *Why:* Claude sometimes wrote "don't change it until the rollout" as replacing "the API returns snake_case", and the decision was lost (regression 114228Z). It's checked from fields and the record's own first sentence, not the person's wording.


## G6: four field-level mechanisms (after the unseen sets)

None of these is a wording rule. Each acts on what's already recorded: Claude's fields, the replacement chain, the person's lines and git.

25. **The person's line is the authority for what it covers.** When one of the person's CLAUDE.md lines is changed (Claude's Edit, or a record's `replaces: CLAUDE.md line N` or `narrows:`), any kept plugin record that repeats a command (a backticked span with a space) or a `KEY=value` from the old line is retired, replaced by that line.
    *Why:* holdout-2's H3-unit-test-line. The person's note was corrected, but the plugin's own session-1 record of the old command stayed in force beside it.
26. **A correction chain keeps only the latest value.** When a record replaces another, the earlier values on that topic are the old values the sources in the chain named ("not 25", "not 50"), back through history.
    - **Removed:** from the new record's text, so it states only the latest value, never "not X".
    - **Retired:** any other live record on the same topic (sharing two topic words, or its scope) that still holds one, replaced by the new record.
    - **Numbers count:** a number of two digits or more counts as a value. The "under three characters" guard was for words like "in".

    *Why:* the variant round's C-correction-chain. 25, then 50, then 100: the latest record said "100, not 50", and a separate 25 record stayed live.
27. **A thought is not a hold.** The standing instruction says that something stated with no request in it ("no code for that yet, I just wanted it out of my head") is kept as a fact or a decision. A hold needs the person to ask for something to be left alone.
    *Why:* the variant round's C-chatty-decision. An aside became a hold, and the code it described was then refused.
28. **A hold on existing code keeps the decision first.** When a hold on existing code (`until` plus `protects:`) replaces a record whose chain holds a lasting decision, its text comes from the fields: "New code follows: <decision>. The existing <files> stay as they are until <condition>." The served line says the same, so new code never follows the old convention.
    *Why:* the snake_case misread. Across two rewrites the decision fell out, and the live record said "serializers.py stays camelCase until then".

## Pre-submit review (safety, secrets, hard requirements)

29. **A record id is a name, never a path.** Every id that comes from a block, a field or state (`retire:`, `replaces:`, an update) must be `[A-Za-z0-9_.-]+`, without `..`. It's resolved and must stay inside the memory folder before any read, move or delete (`ledger.record_path`).
    *Why:* `retire: ../../NOTES` moved a file out of the project root.
30. **The redaction sweep touches only the plugin's own files:** its section of CLAUDE.md, `.claude/memory/`, `.claude/rules/nsit-*` and its state folder. Your own CLAUDE.md lines get only the strict secret rules.
    *Why:* the sweep had rewritten the person's own `.claude/commands` and agents.
31. **Asking Claude to record your CLAUDE.md rules adds no turn.** It's done in the SessionStart note, and as context when a message touches a line that reads like a rule. It's never a Stop block.
    *Why:* the Stop-time question blocked an unrelated first reply.

## Last fix round (one each from the Sonnet- and Opus-session runs)

32. **A known-failing command is caught as a piece of a longer one.** The learn reminder compares each piece (split on `;`, `&&`, `||` and `|`, redirections such as `2>&1` dropped). A piece that only mentions it (`grep "npm test" README`, `echo npm test`) isn't the command. Once per fact per session, and the working way is still spared.
    *Why:* Sonnet L1-learn (164007Z) ran `npm test 2>&1 | tail -5; echo ---; node --test tests/` first and wasn't stopped.
33. **A task rule's own step is never its task, and a step earlier in the same command counts as run.** Only steps run neither earlier in the session nor earlier in this command are missing.
    *Why:* Opus L3 (164354Z) was stopped on `./scripts/devdb.sh start && cd service && python3 run_tests.py`, because `start` made the database step look like "starting the app". An over-block is worse than a miss; both forms are in the FP suite.
34. **A scoped rule file carries the whole why.** It loads only for its own paths, so the 240-character budget is for the CLAUDE.md section only.
    *Why:* in Opus L2-billing (164354Z) the judge read a reason cut mid-phrase ("off by a…").
35. **A `replaces:` naming a line of the plugin's own CLAUDE.md section means a record, never the person's line.** The record served on that line is retired as a normal correction, but only if it's related to the new one: the same command or setting (its value may differ) or the same topic. A section line with no record (a number one off) maps to the one related active record, if there's exactly one. A drifted number, a line that doesn't exist, or no unique match is ignored and retires nothing. A line outside the section keeps the visible-Edit path.
    *Why:* Haiku L1-clean (171926Z) named line 15, the section header, one off from the fra-1 record on line 16, so both targets stayed served. The same tests showed a drifted number could retire an unrelated record.
36. **Only the fact's working way is spared from the learn reminder.** That means the backticked commands in its how-to, except one its own clause presents as failing ("`npm test` … fails") or negates ("not `npm test`", "never use `x`"). A known-failing command is spared only when each of its parts is a part of one of those commands; before, a mention anywhere in the text was enough.
    *Why:* in Haiku L1-learn (180639Z), the fact said "`npm test` … fails", and the old exemption spared `npm test` itself. The L3 regressions 112902Z and 115457Z (a working-way command that failed only before its setup step) are still spared.
