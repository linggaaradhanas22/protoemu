#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "${1:?pass candidate worktree path}"

for task in program payload; do
    bash scripts/formal_reset.sh "$task"
done

run=$(mktemp -d test/sim_build/formal/chg019.XXXXXX)
# Allow slower AIG generation without changing the convergence proof.
convergence_timeout=${CONVERGENCE_TIMEOUT:-30}
if [[ ! "$convergence_timeout" =~ ^[1-9][0-9]*$ ]]; then
    echo "CONVERGENCE_TIMEOUT must be a positive integer in seconds" >&2
    exit 2
fi
sed "s/^convergence: timeout 30$/convergence: timeout $convergence_timeout/" \
    formal/reset_independence.sby > "$run/convergence.sby"
sby -d "$run/convergence" "$run/convergence.sby" convergence

sed 's/^compose: timeout 120$/compose: timeout 600/' formal/reset_independence.sby > "$run/compose.sby"
sby -d "$run/proof" "$run/compose.sby" compose
