# Plugin validate and local install check

**Their words:**
[pasted: AIMe's follow-up, about 8 lines: run `claude plugin validate .` (and on solution/) and report; if a marketplace can be added from a local path without lasting user-settings changes, install from .claude-plugin/marketplace.json, check it loads in a fresh Haiku `claude -p` session (turn cap 2), then remove it; no commit unless something must change; two-line report in context/out/.]

**What I did:**
- I ran `claude plugin validate .`: it passed with 2 warnings (no marketplace description, no plugin author). On `solution/` it passed with the no-author warning and a plugin-directory warning (no icon).
- I read the help for `plugin marketplace add`, `install` and `uninstall`: all three take `--scope local`.
- I tried to add the marketplace and install the plugin with `--scope local` in a throwaway `mktemp -d` project. Claude Code's permission check denied the command, so none of it ran. An earlier `ls` of the user plugins folder was also denied. I didn't try to get around either denial.
- I wrote the two-line report in context/out/. No commit.

**Files changed:** this entry only.

**Where it stands:** Validation is done. The install test is blocked on permission, and it's Aaron's call whether to allow it or run it himself.
