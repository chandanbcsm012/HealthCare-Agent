#!/usr/bin/env bash
# Polls a TCP host:port until it accepts connections or a timeout elapses.
# Usage: wait-for-it.sh <host> <port> [timeout_seconds]
set -euo pipefail

host="${1:?usage: wait-for-it.sh <host> <port> [timeout_seconds]}"
port="${2:?usage: wait-for-it.sh <host> <port> [timeout_seconds]}"
timeout="${3:-60}"

echo "Waiting for ${host}:${port} (timeout ${timeout}s)..."
elapsed=0
until (exec 3<>"/dev/tcp/${host}/${port}") 2>/dev/null; do
  sleep 1
  elapsed=$((elapsed + 1))
  if [ "${elapsed}" -ge "${timeout}" ]; then
    echo "Timed out waiting for ${host}:${port}" >&2
    exit 1
  fi
done
echo "${host}:${port} is accepting connections."
