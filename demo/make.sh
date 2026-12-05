#!/usr/bin/env bash
# Build the demo video in one command: record real Claude Code runs, then render the tape.
#   demo/make.sh <name> [--no-record]
# e.g.  demo/make.sh never-say-it-twice-demo-ROUGH
# Writes demo/out/<name>.mp4 and copies it to $DEMO_COPY_TO if that's set.
# Needs: claude (logged in), python3, vhs (with ttyd and ffmpeg).
set -euo pipefail
cd "$(dirname "$0")/.."
name="${1:?usage: demo/make.sh <name> [--no-record]}"
if [ "${2:-}" != "--no-record" ]; then
  python3 demo/record.py ${SHOTS:+--shots "$SHOTS"}
fi
mkdir -p demo/out
# the recording shell keeps this PATH (inherited), with no login profile to reset it (typed while hidden)
sed -e "s#^Output .*#Output demo/out/${name}.mp4#" -e "s#__PATH__#${PATH}#" "${TAPE:-demo/demo.tape}" > demo/out/build.tape
vhs demo/out/build.tape
rm -f demo/out/build.tape
if [ -n "${DEMO_COPY_TO:-}" ]; then
  cp "demo/out/${name}.mp4" "${DEMO_COPY_TO}/"
fi
ffprobe -v error -show_entries format=duration -of csv=p=0 "demo/out/${name}.mp4"
