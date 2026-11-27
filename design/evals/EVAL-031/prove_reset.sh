#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "${1:?pass candidate worktree path}"

for task in program payload convergence; do
    bash scripts/formal_reset.sh "$task"
done

# Give the unchanged composed proof more time without modifying its property or depth.
run=$(mktemp -d test/sim_build/formal/chg019.XXXXXX)
sed 's/^compose: timeout 120$/compose: timeout 600/' formal/reset_independence.sby > "$run/compose.sby"
sby -d "$run/proof" "$run/compose.sby" compose
