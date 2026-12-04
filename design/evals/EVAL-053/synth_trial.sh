#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

worktree=$(realpath "${1:?pass the isolated RTL worktree}")
base=$(realpath "${2:?pass the standard CHG-029 reference run}")
reference=$(cd "$base/../.." && pwd)
run_root="$BUILD_DIR/chg031"
mkdir -p "$run_root"
trial=$(mktemp -d "$run_root/synth.XXXXXX")
echo "Capture deadline trial: $trial"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$base/resolved.json")
cp -a "$worktree/src" "$trial/"
cp "$reference/src/config_merged.json" "$trial/src/"
cp -a "$reference/tt" "$trial/"
mkdir "$trial/run"
(cd "$trial" && sha256sum src/*) > "$trial/inputs.sha256"

name="protoemu-chg031-${trial##*.}"
trap 'docker stop --timeout 5 "$name" >/dev/null 2>&1 || true' EXIT
status=0
timeout --kill-after=15s 15m docker run --rm --name "$name" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$trial:$trial" --volume "$pdk_root:$pdk_root:ro" --workdir "$trial" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag chg031-synth --force-run-dir "$trial/run" \
    --to Checker.YosysSynthChecks -c CLOCK_PERIOD=16.6666 src/config_merged.json \
    > "$trial/console.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
tail -18 "$trial/console.log"
exit "$status"
