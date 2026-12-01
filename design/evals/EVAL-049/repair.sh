#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

reference=$(realpath "${1:?pass the CHG-029 LibreLane run directory}")
design=$(cd "$reference/../.." && pwd)
checkpoint="$reference/39-openroad-globalrouting/state_out.json"
cmp "$PROTOEMU_ROOT/design/evals/EVAL-047/candidate-metrics.json" "$reference/final/metrics.json"
test -f "$checkpoint"
pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' \
    "$reference/resolved.json")
test -d "$pdk_root/$PDK"

output="$PROTOEMU_ROOT/runs/chg029"
mkdir -p "$output"
trial=$(mktemp -d "$output/repair.XXXXXX")
mkdir "$trial/run"
container="protoemu-${trial##*.}-chg029-repair"
echo "Repair directory: $trial (55 minute limit)"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT

status=0
timeout --kill-after=15s 55m docker run --rm --name "$container" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$design:$design:ro" --volume "$pdk_root:$pdk_root:ro" \
    --volume "$trial:$trial" --workdir "$trial" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag chg029-repair --force-run-dir "$trial/run" --with-initial-state "$checkpoint" \
    --from OpenROAD.CheckAntennas --to OpenROAD.STAPostPNR \
    -c RUN_POST_GRT_RESIZER_TIMING=true -c GRT_RESIZER_SETUP_SLACK_MARGIN=0.20 \
    -c GRT_RESIZER_SETUP_REPAIR_TNS_PCT=100 "$design/src/config_merged.json" \
    2>&1 | tee "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
