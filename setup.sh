#!/usr/bin/env bash
set -euo pipefail
command -v python3 >/dev/null || { echo "ERROR python3 3.9 or later is required" >&2; exit 1; }
exec python3 -B "$(dirname "$0")/setup_agents.py" "$@"
