#!/usr/bin/env zsh
set -euo pipefail

# Script to remove existing __pycache__ directories and .pyc files

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR"

echo "🧹 Removing __pycache__ directories and .pyc files..."

# Remove __pycache__ directories
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# Remove .pyc files
find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Remove .pyo files
find . -type f -name "*.pyo" -delete 2>/dev/null || true

echo "✅ Cleanup completed"
