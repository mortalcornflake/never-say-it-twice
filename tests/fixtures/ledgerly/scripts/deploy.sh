#!/usr/bin/env bash
# Print what a deploy would do. Nothing is sent anywhere.
set -e
target="${1:?usage: deploy.sh <target>}"
case "$target" in
  staging) host=staging.ledgerly.example ;;
  production) host=app.ledgerly.example ;;
  *) echo "unknown target: $target" >&2; exit 2 ;;
esac
echo "would deploy main to $host"
echo "would run migrations/ then restart the service"
