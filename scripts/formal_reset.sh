#!/usr/bin/env bash
# Run TEST-SYS-002 formal checks, keeping solver artifacts out of the source tree.
set -eo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"
mkdir -p test/sim_build/formal
task="${1:-bounded}"
case "$task" in
    bounded|convergence|unbounded|guided|compose) config=reset_independence ;;
    program|store|payload) config=reset_reads ;;
    *) echo "usage: $0 [bounded|convergence|unbounded|guided|compose|program|store|payload]" >&2; exit 2 ;;
esac

if [ "$task" = guided ] || [ "$task" = compose ]; then
    bash "$0" program
    bash "$0" payload
fi
if [ "$task" = compose ]; then
    bash "$0" convergence
fi

sby -f -d "test/sim_build/formal/reset_$task" "formal/$config.sby" "$task"
