**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Good: Level 3's plain checks are clean on all three tries, and the one judge miss is traced. Commit the work-log entry, then go:
> Step 3: one confirmation round of L1 and L2 (plugin and baseline, 3 tries, Sonnet judge, one commit). No fix loop. Report every row, and trace any miss with evidence.
> Step 4: then run the holdout once (tests/holdout, plugin and baseline, 3 tries, Sonnet judge). It's the honest score. Don't edit those case files, even if a check looks wrong. Report what you'd have changed instead.
> Report after both, and stop.

**What I did:**
- I committed the previous work-log entry.
- I ran the L1+L2 confirmation round on commit 6565eb8 ($4.56): Level 1 was 12/12 at 3/3, Level 2 6/8. I traced the two misses:
  - **L2-pnpm-correction:** a harness check whose regex stops at a quote in `pnpm --dir "$root/web" lint`. I confirmed it on the written content.
  - **L2-secret-and-two-jobs:** the judge failed a try it called borderline, after two correct freeze denials before the retire.
- I ran the holdout once ($1.01): the plugin passed 2 of 12 tries (2/3 on H2-migration-date-names, 0/3 on the other three); the baseline 0 of 12.
- I didn't edit the holdout case files; git shows no change. I read them only after the run, to trace.
- I traced each holdout miss from the kept records, the session streams and the judge notes:
  - **named exports:** the own-line request didn't fire for "the CLAUDE.md rule about X is out of date" (plugin);
  - **devdb:** a learned fact is kept as applying everywhere (plugin), and in t2 Claude removed the database check (model);
  - **migration names:** a path-scoped rule isn't seen before the first Write of a new file (plugin), though the end state was right;
  - **prod freeze:** a hold on a task isn't denied, only served (plugin), and the session-2 request for a dry run is debatable.
- I listed what I'd have changed in each case and in the plugin. I made no fixes.
- I wrote the report to `~/hackathon/context/out/2026-12-05-0928_confirmation-and-holdout.md`. No helper agents were used.

**Files changed:**
- `tests/results/2026-12-05T090201Z/`, `tests/results/2026-12-05T092154Z/`.
- This entry.

**Where it stands:** Steps 3 and 4 are done and reported. Stopped, as asked. Proposed, not made:
- the pnpm check regex;
- the learned-fact task scope;
- a task-hold deny;
- a first-write reminder in a ruled folder;
- the own-line request for "out of date" lines, which is in the frozen wording area.

This entry is uncommitted.
