#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR"

# Cleanup function
cleanup() {
    echo ""
    echo "Stopping server..."
    
    if [[ -n "${UVICORN_PID:-}" ]]; then
        # Send SIGTERM to the entire process group
        kill -TERM -$UVICORN_PID 2>/dev/null || kill -TERM $UVICORN_PID 2>/dev/null || true
        
        # Wait up to 5 seconds
        for i in {1..10}; do
            if ! kill -0 $UVICORN_PID 2>/dev/null; then
                echo "Server stopped"
                exit 0
            fi
            sleep 0.5
        done
        
        # Force kill when the process is still alive
        if kill -0 $UVICORN_PID 2>/dev/null; then
            echo "Force terminating..."
            kill -KILL -$UVICORN_PID 2>/dev/null || kill -KILL $UVICORN_PID 2>/dev/null || true
        fi
    fi
    
    echo "Server stopped"
    exit 0
}

# Register signal handlers
trap cleanup INT TERM

# Enable job control to manage process groups
set -m

export UV_CACHE_DIR="${SCRIPT_DIR}/.uv_cache"
mkdir -p "${UV_CACHE_DIR}"

# Disable reload by default
RELOAD_FLAG=false

# Parse CLI arguments
while [[ $# -gt 0 ]]; do
  case $1 in
    --reload|-r)
      RELOAD_FLAG=true
      shift
      ;;
    --help|-h)
      echo "Usage: $0 [options]"
      echo "Options:"
      echo "  --reload, -r    Enable hot-reload mode"
      echo "  --help, -h      Show this help message"
      exit 0
      ;;
    *)
      echo "Unknown option: $1"
      echo "Run with --help for usage information."
      exit 1
      ;;
  esac
done

# Read SERVER_PORT from .env, default to 30000 when missing
if [[ -f "${SCRIPT_DIR}/.env" ]]; then
  PORT=$(grep -E "^SERVER_PORT=" "${SCRIPT_DIR}/.env" | cut -d '=' -f2 | tr -d ' ' || echo "30000")
  if [[ -z "$PORT" ]]; then
    PORT=30000
  fi
else
  PORT=30000
fi

PIDS=$(lsof -ti tcp:${PORT} 2>/dev/null || true)
if [[ -n "$PIDS" ]]; then
  echo "Stopping existing process on port ${PORT}: ${PIDS}"
  echo "$PIDS" | xargs kill -TERM 2>/dev/null || true
  sleep 1
fi

# Launch uvicorn in the background
if [[ "$RELOAD_FLAG" == "true" ]]; then
  echo "🔄 Starting in hot-reload mode"
  uv run uvicorn --app-dir src openresponses_agent.app:create_app --factory --host 0.0.0.0 --port ${PORT} --reload &
else
  uv run uvicorn --app-dir src openresponses_agent.app:create_app --factory --host 0.0.0.0 --port ${PORT} &
fi
UVICORN_PID=$!

# Poll the health endpoint
echo "Starting server..."
HEALTH_URL="http://localhost:${PORT}/open-responses-agent/api/health"
MAX_ATTEMPTS=60
ATTEMPT=0

until curl -s "${HEALTH_URL}" > /dev/null 2>&1; do
  ATTEMPT=$((ATTEMPT + 1))
  if [ $ATTEMPT -ge $MAX_ATTEMPTS ]; then
    echo "Error: server startup timed out."
    kill $UVICORN_PID 2>/dev/null || true
    exit 1
  fi
  sleep 0.5
done

# Print endpoints
echo ""
echo "=================================="
if [[ "$RELOAD_FLAG" == "true" ]]; then
  echo "🚀 Server started (🔄 hot-reload mode)"
else
  echo "🚀 Server started"
fi
echo "=================================="
echo ""
echo "📍 Access URLs:"
echo "  - API: http://localhost:${PORT}/open-responses-agent/api/"
echo "  - Index: http://localhost:${PORT}/open-responses-agent/index.html"
echo ""
echo "=================================="
echo ""

# Wait in the foreground
wait $UVICORN_PID
