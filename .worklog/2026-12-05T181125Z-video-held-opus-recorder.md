**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Under the freeze, record the video on 90f6239 now, with the L1-learn miss logged and not fixed. Commit the pending work-log entry first. Everything in my earlier video brief stands, with the one-line end-card install form from my correction.
>
> Shot 4 (a known failure isn't repeated) shows the learn reminder. If its recorded run doesn't show the reminder firing, because of this gap or anything else, don't stage it or change the code. Report what the shot shows, and stop before the rest of the take.
>
> Then report: the video's length, the shot list with start times in context/out/demo-final-shots.md, your frame check (no secrets, no local paths outside the temp project, nothing personal), time and cost. Then stop.

> ⟪sent by AIMe, Aaron's assistant⟫ Hold the take: don't run demo/make.sh or record.py yet. Aaron wants the on-screen sessions on Opus at medium effort, not Haiku. Change the recorder to use opus with --effort medium (record both in shots.json and in the title card's '(Haiku)' wording), commit that demo-only change, then wait for my go; I'm checking the shot list first. If a recording has already started, stop it and tell me.

**What I did:**
- Committed the pending work-log entry (5238265). Confirmed `solution/` was identical to 90f6239.
- **Started the recording** (`demo/record.py`, Haiku sessions), with a guard that would stop it if shot 4 showed no plugin denial.
- **Stopped it on the hold message.** The recording had begun, but it hadn't finished any shot: only shot 1's first session had started.
  - I stopped the task and checked that no recorder process was left.
  - I removed the partial output (`demo/runs/`) and the temp project it had made.
  - Nothing was rendered.
- **Changed the recorder** to Opus at medium effort (`claude --effort medium`, through the driver's session setting). Each shot in `shots.json` now records its model and effort. The title card reads them from there, so it says "(Opus, medium effort)" instead of "(Haiku)".
- **Committed the change** as 53cc866 (demo only; `./check` All good; `solution/` still identical to 90f6239).
- No helper agents were used.

**Files changed:** `demo/record.py`, `demo/show.py`, this entry.

**Where it stands:** Waiting for their go before recording. The partial Haiku start cost about one short session; I didn't measure its cost. This entry is uncommitted.
