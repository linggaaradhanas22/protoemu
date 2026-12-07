#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"

if [[ $# != 2 ]]; then
    echo 'Usage: bash scripts/build_chg031_artifact.sh <tt-support-tools checkout> <new output directory>' >&2
    exit 2
fi
tools=$(realpath -e "$1")
rev=$(git rev-parse HEAD)
echo "Preflight: repo=$PROTOEMU_ROOT rev=$rev tools=$tools output=$2"
test "$(git -C "$tools" rev-parse HEAD)" = 53ac72e47ea11d042505263ca35e0a7683d12a86
test ! -e "$2"
mkdir "$2"
out=$(realpath -e "$2")
echo "Preflight ok: out=$out"
bash scripts/bootstrap_chg031.sh "$rev" "$tools" | tee "$out/bootstrap.log"
build=$(sed -n 's/^Bootstrap run: //p' "$out/bootstrap.log")
bash scripts/rebuild_chg031_repairs.sh "$build" | tee "$out/repairs.log"
route=$(sed -n 's/^Verified route: //p' "$out/repairs.log")
stream=$(sed -n 's/^Verified stream-out: //p' "$out/repairs.log")
test -n "$route" && test -n "$stream"
python3 scripts/package_chg031.py "$build" "$route" "$stream" "$tools" "$out" "$rev"
