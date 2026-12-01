#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

if [[ $# -gt 3 || ( $# -eq 3 && $3 != --unlimited ) ]]; then
    echo "Usage: $0 ORIGINAL_RUN [GLOBAL_ROUTE_RUN [--unlimited]]" >&2
    exit 2
fi

reference=$(realpath "${1:?pass the original CHG-030 run directory}")
design=$(cd "$reference/../.." && pwd)
saved_design=$(python3 -c 'import json, pathlib, sys; print(pathlib.Path(json.load(open(sys.argv[1]))["DESIGN_DIR"]).parent)' \
    "$reference/resolved.json")
pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' \
    "$reference/resolved.json")
checkpoint="$reference/39-openroad-globalrouting/state_in.json"
container_checkpoint="$saved_design/${checkpoint#"$design/"}"
stage=grt
limit=25m
steps=(--only OpenROAD.GlobalRouting)
mounts=()
if [[ $# -gt 1 ]]; then
    global=$(realpath "$2")
    python3 -c 'import json, sys; sys.exit(json.load(open(sys.argv[1]))["GRT_ADJUSTMENT"] != 0.12)' \
        "$global/resolved.json"
    if ! awk '/^Total[[:space:]]+[0-9]/ { overflow=$NF } END { exit !(overflow == "0") }' \
        "$global/01-openroad-globalrouting/openroad-globalrouting.log"; then
        echo "Detailed routing requires a global route with zero overflow." >&2
        exit 2
    fi
    checkpoint="$global/01-openroad-globalrouting/state_out.json"
    saved_global=$(python3 -c 'import json, pathlib, sys; print(pathlib.Path(json.load(open(sys.argv[1]))["odb"]).parents[1])' \
        "$checkpoint")
    container_checkpoint="$saved_global/${checkpoint#"$global/"}"
    stage=sta
    limit=35m
    steps=(--from OpenROAD.CheckAntennas --to OpenROAD.STAPostPNR)
    mounts=(--volume "$global:$saved_global:ro")
fi
test -f "$checkpoint"
test -d "$pdk_root/$PDK"

runner=(timeout --kill-after=15s "$limit")
if [[ ${3:-} == --unlimited ]]; then
    runner=()
    limit=none
fi

output="$PROTOEMU_ROOT/runs/chg030"
mkdir -p "$output"
trial=$(mktemp -d "$output/$stage.XXXXXX")
mkdir "$trial/run"
container="protoemu-${trial##*.}-chg030-$stage"
echo "Probe directory: $trial ($stage, limit $limit)"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT

status=0
"${runner[@]}" docker run --rm --name "$container" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$design:$saved_design:ro" --volume "$pdk_root:$pdk_root:ro" \
    --volume "$trial:$trial" "${mounts[@]}" --workdir "$trial" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag "chg030-$stage" --force-run-dir "$trial/run" --with-initial-state "$container_checkpoint" \
    "${steps[@]}" -c GRT_ADJUSTMENT=0.12 "$saved_design/src/config_merged.json" \
    2>&1 | tee "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
