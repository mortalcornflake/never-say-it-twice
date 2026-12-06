**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Next piece: the cut of v4 to 3:00, with Aaron's new notes. Before it, I'll clear your context, because you're at ~715k tokens and every turn now costs that much to read. So first, write a handoff note only, and don't start the piece.
> [pasted: about 20 lines: write context/out/HANDOFF_VIDEO.md for a fresh session, covering the render pipeline and commands with timings, where shots, cues, focus boxes, holds and beats are set, how holds and CUE WARNINGS work, how the test-round shots are built and checked, the frame check, gotchas, and the commit state; commit it if it belongs in the repo, else leave it in context/out; then stop. Included Aaron's notes on v4 (6 Dec 05:08 UTC), verbatim: "The video needs to be punchy and the current highlighting and text render speed mean I don't even really see what the user prompt was because it's typically not highlighted. We could highlight the user prompt as the rest of the text still renders in the background for example. See where we can take back time by improving the flow and momentum." and the approved cut: faster builds, shot 3's first two boxes merged, beats 1.0 s, shorter title and end cards, replay boxes trimmed to the stop, the prompt highlighted first; dropping "...and ends when it's merged" held in reserve]

**What I did:**
- Wrote `context/out/HANDOFF_VIDEO.md`, covering the piece and its rules, then:
  - the pipeline and its commands with times;
  - where every setting lives;
  - the reading-speed formula and CUE WARNINGS;
  - the test-round shot builder and its checks;
  - the frame-check method and the screen-dump snippet;
  - a note on where the prompt highlight would have to go;
  - the gotchas and the commit state.
- Left the note in `context/out/`, not the repo: it carries this piece's plan and links to the reports there.
- Copied the gitignored recordings (`demo/runs/`, `demo/runs-extra/`) to `context/out/demo-runs-backup-2026-12-06/`, since re-recording them would cost money.
- Didn't start the piece. No helper agents were used.

**Files changed:** this entry. Outside the repo: `context/out/HANDOFF_VIDEO.md`, `context/out/demo-runs-backup-2026-12-06/`.

**Where it stands:** Stopped, as asked. The cut of v4 to 3:00 is for a fresh session, from the handoff note.
