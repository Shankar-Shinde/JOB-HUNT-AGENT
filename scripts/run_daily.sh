#!/usr/bin/env bash
# Convenience wrapper for a scheduled pipeline run (e.g. via cron).
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
    echo "No .env found. Copy .env.example to .env and fill in your API keys first."
    exit 1
fi

python -m src.pipeline run \
    --query "backend engineer" \
    --query "database engineer" \
    --query "C++ developer" \
    --location "Pune"
