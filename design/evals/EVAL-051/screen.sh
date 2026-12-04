#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
exec python3 "$(dirname "$0")/screen.py" "$@"
