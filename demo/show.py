#!/usr/bin/env python3
"""Replay one recorded shot (demo/runs/shots.json) in the terminal, with its caption, for the VHS tape.

  python3 demo/show.py title | end | <shot number>

The runs are real Claude Code sessions (see record.py), replayed at reading speed. A shot ends with a
dim '· · ·' line, which the tape waits for.
"""
import json
import re
import shutil
import sys
import textwrap
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / ("runs-extra" if "--extra" in sys.argv else "runs")
SIZE = shutil.get_terminal_size((113, 34))
WIDTH = SIZE.columns - 1  # the terminal's own width: the text spans the frame
RESET, BOLD, DIM = "\033[0m", "\033[1m", "\033[2m"
CAPTION, PERSON, CLAUDE, OK, DENY, VIEW = "\033[30;48;5;222m", "\033[38;5;117m", "\033[38;5;252m", "\033[38;5;114m", "\033[38;5;210m", "\033[38;5;180m"
HAIKU_BAR = "\033[30;48;5;213m"  # a Haiku take: a pink bar, never the yellow Opus one
REPLY_LINES = 5


SCREEN = []  # every line drawn on the current screen (with its colours), for the focus redraw
ANSI = re.compile(r"\033\[[0-9;?]*[A-Za-z]")


STILLS = "--stills" in sys.argv  # draw at once, then step through the cue states on Enter, for screenshots
if STILLS:
    time.sleep = lambda seconds: None  # no animation: the build is its own clip; only its final screen is captured


REVEAL = 0.25  # the speed of the reveal: every build pause is multiplied by this

# Prompt first: in a shot with a person's message, the build draws that message boxed (the focus look) the moment it
# appears, and every other line dimmed behind it, so the viewer reads what was asked while the rest builds. The
# build's last frame is the prompt state; the video holds it until the prompt's reading time is up.
PROMPT_FIRST = False
PROMPT = []  # SCREEN indices of the boxed person's lines in the current shot
PROMPT_ONLY = None  # the cue's `prompt_lines`: box only the person's lines containing one of these (None: all of them)
BUILD_FOCUS = None  # a shot with no person's message: its first box's lines, boxed as they're drawn


def styled(index, line, focused):
    """One screen line as drawn: the caption bar (index 0) and the plain screen (focused None) as they are; a focused
    line with a bar at the left edge and a band behind it; any other line dimmed. No text is added or changed."""
    plain = ANSI.sub("", line)
    if index == 0 or focused is None:
        return line
    if focused and plain.strip():
        body = plain[1:] if plain.startswith(" ") else plain
        return FOCUS_BAR + "▌" + RESET + FOCUS_TEXT + body.ljust(WIDTH - 1) + RESET
    return DIMMED + plain + RESET


def out(text="", pause=0.06, prompt=False):
    plain = ANSI.sub("", text)
    prompt = prompt and (PROMPT_ONLY is None or any(t in plain for t in PROMPT_ONLY))
    if prompt:
        PROMPT.append(len(SCREEN))
    focused = prompt or bool(BUILD_FOCUS and any(t in plain for t in BUILD_FOCUS))
    SCREEN.append(text)
    print(styled(len(SCREEN) - 1, text, focused) if PROMPT_FIRST else text, flush=True)
    time.sleep(pause * REVEAL)


def typed(prefix, text, colour, prompt=False):
    """A person's message or a view's command, a whole line at a time (no typing character by character)."""
    for n, line in enumerate(textwrap.wrap(text, WIDTH - 8) or [""]):
        out((prefix if not n else " " * 8) + colour + line + RESET, 0.1, prompt=prompt)
    time.sleep(0.4 * REVEAL)


def prompt_lines():
    """The person's lines on the current screen, as plain text: the prompt box's lines."""
    return [ANSI.sub("", SCREEN[i]).strip() for i in PROMPT]


def wrapped_count(text, indent, limit=None):
    """How many lines wrapped() prints for this text."""
    lines = []
    for para in (text or "").splitlines():
        lines += textwrap.wrap(para, WIDTH - len(indent)) or [""]
    if limit:
        lines = [l for l in lines if l.strip()]
        return min(len(lines), limit) + (1 if len(lines) > limit else 0)
    return len(lines)


def wrapped(text, indent, colour, limit=None):
    lines = []
    for para in text.splitlines():
        lines += textwrap.wrap(para, WIDTH - len(indent)) or [""]
    lines = [l for l in lines if l.strip() or False] if limit else lines
    shown = lines[:limit] if limit else lines
    for line in shown:
        out(indent + colour + line + RESET, 0.09)
    if limit and len(lines) > limit:
        out(indent + DIM + "…" + RESET, 0.05)


def caption(title, subtitle, haiku=False):
    print("\033[2J\033[H", end="")
    SCREEN.clear()
    out((HAIKU_BAR if haiku else CAPTION) + BOLD + f"  {title}".ljust(WIDTH) + RESET, 0.1)
    for line in textwrap.wrap(subtitle or "", WIDTH - 4):  # wrapped at word boundaries, never mid-word
        out(DIM + f"  {line}" + RESET, 0.1)
    out()


def reply_text(reply):
    """Claude's answer to the person, without the memory block (shown later as the kept file)."""
    text = reply.split("```nsit-memory")[0].strip()
    return text or "(kept a record; see below)"


def cut(text, limit):
    """A call's target cut to fit one line, the cut marked with "…" (never silently)."""
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def shown_calls(turn):
    return [c for c in turn["calls"] if not (c["tool"] in ("Read", "Grep", "Glob") and c["status"] == "ok")]


def fit(data):
    """(reply line limit, [view line limits]) so the whole shot fits on one screen: the longest views give way first,
    then the replies. Nothing scrolls the caption off the top."""
    views = data.get("views", [])
    reply, limits = data.get("reply_lines", REPLY_LINES), [14] * len(views)

    def total():
        n = 1 + len(textwrap.wrap(data.get("subtitle") or "", WIDTH - 4)) + 1
        for turn in data.get("turns", []):
            n += len(textwrap.wrap(turn["person"], WIDTH - 8)) or 1
            for call in shown_calls(turn):
                if call["status"] == "denied":
                    n += 1 + (wrapped_count(call["reason"], "      ") if data.get("verbatim") else wrapped_count("blocked: " + call["reason"], "      ", 4))
                else:
                    n += 1 + (1 if call["status"] == "permission" else 0)
            if turn.get("hook"):
                n += 2 + wrapped_count(turn["hook"]["text"], "    ")
            if turn["reply"]:
                n += 1 + wrapped_count(reply_text(turn["reply"]), "    ", reply) + 1
        for view, limit in zip(views, limits):
            n += (len(textwrap.wrap(view["command"], WIDTH - 8)) or 1) + wrapped_count(view["output"] or "-", "    ", limit) + 1
        return n + 1
    budget = SIZE.lines - 1
    while total() > budget and limits and max(limits) > 4:
        limits[limits.index(max(limits))] -= 1
    while total() > budget and reply > 2:
        reply -= 1
    return reply, limits


DEFAULT_CUES = {"beat": 2.2, "highlights": [], "hold_after_build": 6.0}  # with no cue file for a shot


def cues_for(number, data):
    """demo/cues/shot-NN.json: the title beat's length and each highlight's start (seconds from when the shot's
    screen appears), hold and lines (matched by text). Timing is data: narration can set it without code changes."""
    path = HERE / "cues" / f"shot-{number:02d}.json"
    cues = dict(DEFAULT_CUES)
    if path.exists():
        cues.update(json.loads(path.read_text()))
        if cues.get("caption") and cues["caption"] != data["caption"]:
            raise SystemExit(f"{path.name} is for '{cues['caption']}', not '{data['caption']}'")
    return cues


def play_cues(cues, started):
    """Each highlight on at its start and off after its hold (the plain screen between them); the shot ends when
    the last one does, or `hold_after_build` seconds after the build with no highlights. A start that falls
    before the build has finished begins as soon as it has."""
    hide_cursor()
    highlights = sorted(cues.get("highlights") or [], key=lambda h: h["start"])
    if not highlights:
        time.sleep(cues.get("hold_after_build", 6.0))
        return
    plains = [ANSI.sub("", l) for l in SCREEN]
    unmatched = [t for h in highlights for t in h["lines"] if not any(t in pl for pl in plains)]
    if unmatched:  # never on screen: noted for the builder to report
        with open(HERE / "out" / "cue-warnings.txt", "a") as f:
            f.write("".join(f"no line matches: {t!r}\n" for t in unmatched))
    for n, h in enumerate(highlights):
        time.sleep(max(0.0, started + h["start"] - time.time()))
        redraw(h["lines"])
        time.sleep(max(0.0, started + h["start"] + h["hold"] - time.time()))
        following = highlights[n + 1]["start"] if n + 1 < len(highlights) else None
        if following is not None and following > h["start"] + h["hold"]:
            redraw(None)


def shot(data, cues=None):
    global PROMPT_FIRST, PROMPT_ONLY, BUILD_FOCUS, REVEAL
    hide_cursor()  # no cursor block in any build frame
    cues = cues or dict(DEFAULT_CUES)
    REVEAL = cues.get("reveal", REVEAL)  # a cue's own build speed (0: the whole screen at once)
    started = time.time()
    PROMPT.clear()
    PROMPT_ONLY = cues.get("prompt_lines")
    highlights = sorted(cues.get("highlights") or [], key=lambda h: h["start"])
    BUILD_FOCUS = highlights[0]["lines"] if highlights and not data.get("turns") else None
    PROMPT_FIRST = bool(data.get("turns") or BUILD_FOCUS) and ("--build-only" in sys.argv or STILLS)
    reply_lines, view_limits = fit(data)
    caption(data["caption"], data.get("subtitle"), haiku=bool(data.get("haiku")))
    if data.get("skipped"):
        out(DENY + "  (shot not recorded: " + data["skipped"] + ")" + RESET)
    for turn in data.get("turns", []):
        typed(BOLD + PERSON + f"  {data.get('person_name', 'Maria')} ▸ " + RESET, turn["person"], PERSON, prompt=True)
        if turn.get("hook"):  # a hook's output as recorded, under the hook's own name from the log; the cut part is "…"
            out(DIM + f"  {turn['hook']['name']} hook ▸" + RESET, 0.1)
            out(DIM + "    …" + RESET, 0.05)
            wrapped(turn["hook"]["text"], "    ", VIEW)
        for call in turn["calls"]:
            if call["tool"] in ("Read", "Grep", "Glob") and call["status"] == "ok":
                continue  # looking around: left out for time
            if call["status"] == "gap":  # calls left out of a trimmed recording
                out(DIM + "  …" + RESET, 0.12)
                continue
            if call["status"] == "permission":  # Claude Code's own check, not the plugin: marked as such
                out(DIM + f"  · {call['tool']} {cut(call['what'], 80)}" + RESET, 0.12)
                out(DIM + "      " + call["reason"] + RESET, 0.12)
                continue
            if call["status"] == "denied":
                out(DENY + f"  ✗ {call['tool']} {cut(call['what'], WIDTH - 12)}" + RESET, 0.3)
                if data.get("verbatim"):  # the hook's own text, whole and unprefixed
                    wrapped(call["reason"], "      ", DENY)
                else:
                    wrapped("blocked: " + call["reason"], "      ", DENY, limit=4)
                time.sleep(1.2 * REVEAL)
            else:
                mark = OK + "  ✓" if call["status"] == "ok" else DIM + "  ·"
                out(mark + f" {call['tool']} {cut(call['what'], 80)}" + RESET, 0.12)
        if turn["reply"] or not turn.get("hook"):
            out(BOLD + CLAUDE + "  Claude ▸" + RESET, 0.05)
            wrapped(reply_text(turn["reply"]), "    ", CLAUDE, limit=reply_lines)
        out()
    for view, limit in zip(data.get("views", []), view_limits):
        typed(VIEW + "  $ " + RESET, view["command"], VIEW)
        empty = "(no changes)" if view["command"].startswith("git diff") else "(empty)"
        wrapped(view["output"] or empty, "    ", "", limit=limit)
        out()
    if "--build-only" in sys.argv:  # the build clip: the timed part is assembled from stills, in the video file
        hide_cursor()
    elif STILLS:
        print(DIM + "  · · ·" + RESET, flush=True)
        hide_cursor()
        for h in sorted(cues.get("highlights") or [], key=lambda h: h["start"]):
            input()
            redraw(h["lines"])
            hide_cursor()
        return
    else:
        play_cues(cues, started)
    print(DIM + "  · · ·" + RESET, flush=True)
    hide_cursor()


def centred(lines):
    """Blank lines so a card of `lines` lines sits in the middle of the screen."""
    for _ in range(max(0, (SIZE.lines - lines) // 2)):
        out("", 0)


FOCUS_BAR, FOCUS_TEXT, DIMMED = "\033[38;5;222m", "\033[1;38;5;231;48;5;238m", "\033[38;5;240m"


def redraw(group):
    """The same screen again: the lines matching the group's texts highlighted (a bar at the left edge and a
    band behind them), every other line dimmed; the caption bar unchanged. No text is added or changed."""
    print("\033[2J\033[H", end="")
    for index, line in enumerate(SCREEN):
        plain = ANSI.sub("", line)
        print(styled(index, line, None if group is None else any(g in plain for g in group)))
    sys.stdout.flush()


def beat(data, card=None):
    """The shot's heading and subtitle alone, centred, before anything else moves (rendered at a larger font). A cue's
    `card` ({"title", "subtitle"}) gives the card its own wording (the short title the voice speaks)."""
    print("\033[2J\033[H", end="")
    card = card or {}
    # at word boundaries, never mid-word (nor at a hyphen inside a name such as claude-haiku-5-5)
    subtitle = textwrap.wrap(card.get("subtitle", data.get("subtitle") or ""), WIDTH - 6, break_on_hyphens=False)
    heading = textwrap.wrap(card.get("title", data["caption"]).strip(), WIDTH - 6, break_on_hyphens=False)
    centred(1 + len(heading) + len(subtitle))
    for line in heading:
        out(BOLD + line.center(WIDTH) + RESET, 0)
    out("", 0)
    for line in subtitle:
        out(DIM + line.center(WIDTH) + RESET, 0)
    hide_cursor()


def hide_cursor():
    print("\033[?25l", end="", flush=True)  # no cursor block left on the finished screen


def sessions_label():
    """The model and effort the shots were recorded with, from shots.json: "Opus, medium effort"."""
    try:
        first = json.loads((RUNS / "shots.json").read_text())[0]
    except (OSError, ValueError, IndexError):
        return "Opus, medium effort"
    model = first.get("model", "opus").capitalize()
    return f"{model}, {first['effort']} effort" if first.get("effort") else model


ACCENT = "\033[1;38;5;222m"  # the focus boxes' yellow
HOOK = ["Say it once. Claude keeps what was agreed,", "why, who said it, and where it applies."]


BAND = "\033[1;38;5;235;48;5;222m"  # dark text on the accent yellow, like the caption bar


def title():
    """The opening: the name typed on across a band of the accent yellow, then the hook (about 3 s); rendered
    at a large font. No logos, no music."""
    print("\033[2J\033[H", end="")
    hide_cursor()
    name = "  ".join(" ".join(word) for word in "NEVER SAY IT TWICE".split())
    band = f"   {name}   "
    note = f"real sessions: {sessions_label()}"
    centred(7)
    left = " " * max(0, (WIDTH - len(band)) // 2)
    sys.stdout.write(left + BAND + " " * len(band) + RESET + "\r" + left)
    sys.stdout.flush()
    time.sleep(0.25)
    for ch in band:
        sys.stdout.write(BAND + ch + RESET)
        sys.stdout.flush()
        time.sleep(0.03 if ch != " " else 0.01)
    print()
    out("", 0.35)
    for line in HOOK:
        out(BOLD + line.center(WIDTH) + RESET, 0.45)
    out("", 0)
    out(DIM + note.center(WIDTH) + RESET, 0)
    hide_cursor()


def summary():
    """The summary card (demo/cues/summary.json): each job and the on-screen cases that show it, in a centred block,
    the cases in a column; card style, nothing boxed (rendered at the cards' font)."""
    print("\033[2J\033[H", end="")
    s = json.loads((HERE / "cues" / "summary.json").read_text())
    left = max(len(job) for job, _ in s["rows"]) + 3
    block = left + max(len(cases) for _, cases in s["rows"])
    pad = " " * max(0, (WIDTH - block) // 2)
    centred(2 + len(s["rows"]))
    out(BOLD + s["title"].center(WIDTH) + RESET, 0)
    out("", 0)
    for job, cases in s["rows"]:
        out(pad + job.ljust(left) + BOLD + ACCENT + cases + RESET, 0)
    hide_cursor()


def end():
    print("\033[2J\033[H", end="")
    centred(6)
    out(BOLD + "Built by Aaron Clements with Claude Code.".center(WIDTH) + RESET, 0.3)
    out("Entered under Giulia Fortuna's registration.".center(WIDTH), 0.3)
    out()
    out(VIEW + "claude plugin install never-say-it-twice --marketplace mortalcornflake/never-say-it-twice".center(WIDTH) + RESET, 0.2)
    out()
    out(DIM + "· · ·".center(WIDTH) + RESET, 0)
    hide_cursor()


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "title":
        title()
    elif which == "sum":
        summary()
    elif which == "end":
        end()
    else:
        shots = json.loads((RUNS / "shots.json").read_text())
        number = int(sys.argv[2] if which == "beat" else which)
        data = shots[number - 1]
        beat(data, cues_for(number, data).get("card")) if which == "beat" else shot(data, cues_for(number, data))
