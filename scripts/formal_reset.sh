#!/usr/bin/env bash
# Run TEST-SYS-002 formal checks, keeping solver artifacts out of the source tree.
set -eo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"
mkdir -p test/sim_build/formal
case "${1:-bounded}" in
    bounded|convergence|unbounded) task="${1:-bounded}" ;;
    *) echo "usage: $0 [bounded|convergence|unbounded]" >&2; exit 2 ;;
esac

sby -f -d "test/sim_build/formal/reset_$task" formal/reset_independence.sby "$task"
