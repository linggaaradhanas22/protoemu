#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"
parent=$(git rev-parse --verify --end-of-options "${1:-c32e04f}^{commit}")
candidate=$(git rev-parse --verify --end-of-options "${2:-ad992dc}^{commit}")

run=$(mktemp -d "$HOME/protoemu-core-miter.XXXXXX")
echo "Core miter workspace: $run ($parent vs $candidate)"
git show "$parent:src/issue_core.v" | sed 's/^module issue_core (/module parent (/' > "$run/parent.v"
git show "$candidate:src/issue_core.v" | sed 's/^module issue_core (/module candidate (/' > "$run/candidate.v"
cd "$run"
python3 "$PROTOEMU_ROOT/design/evals/EVAL-043/core_miter.py" "${@:3}" > core_miter.sv
sby -d proof "$PROTOEMU_ROOT/design/evals/EVAL-043/core_miter.sby"
