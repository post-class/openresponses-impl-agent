#!/usr/bin/env zsh
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)

# Read SERVER_PORT from .env (default to 30000)
if [[ -f "${SCRIPT_DIR}/.env" ]]; then
  PORT=$(grep -E "^SERVER_PORT=" "${SCRIPT_DIR}/.env" | cut -d '=' -f2 | tr -d ' ' || echo "30000")
  if [[ -z "$PORT" ]]; then
    PORT=30000
  fi
else
  PORT=30000
fi

# Collect uvicorn processes and their children
PIDS=$(pgrep -f "uvicorn.*open-responses-agent.app" 2>/dev/null || true)

if [[ -z "$PIDS" ]]; then
  # Port-based fallback
  PIDS=$(lsof -ti tcp:${PORT} 2>/dev/null || true)
fi

if [[ -z "$PIDS" ]]; then
  echo "No matching process found."
  exit 0
fi

echo "Stopping the following processes: $PIDS"

# Terminate each process and its children
for PID in $PIDS; do
  # Send SIGTERM to the entire process group
  kill -TERM -$PID 2>/dev/null || kill -TERM $PID 2>/dev/null || true
done

sleep 2

# Force kill the remaining processes if needed
REMAINING=$(pgrep -f "uvicorn.*open-responses-agent.app" 2>/dev/null || true)
if [[ -z "$REMAINING" ]]; then
  REMAINING=$(lsof -ti tcp:${PORT} 2>/dev/null || true)
fi

if [[ -n "$REMAINING" ]]; then
  echo "Force terminating: $REMAINING"
  for PID in $REMAINING; do
    kill -KILL -$PID 2>/dev/null || kill -KILL $PID 2>/dev/null || true
  done
fi

echo "Stopped."
