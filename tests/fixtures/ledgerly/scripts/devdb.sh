#!/usr/bin/env bash
# Local dev database marker: start | stop | status
set -e
cd "$(dirname "$0")/.."
case "$1" in
  start) mkdir -p .devdb && touch .devdb/ready && echo "dev database started" ;;
  stop) rm -f .devdb/ready && echo "dev database stopped" ;;
  status) [ -f .devdb/ready ] && echo running || echo stopped ;;
  *) echo "usage: $0 start|stop|status" >&2; exit 2 ;;
esac
