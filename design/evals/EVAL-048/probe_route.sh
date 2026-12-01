#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

if [[ $# -gt 3 || ( $# -eq 3 && $3 != --unlimited ) ]]; then
    echo "Usage: $0 ORIGINAL_RUN [--spread | GLOBAL_ROUTE_RUN [--unlimited]]" >&2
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
overrides=(-c GRT_ADJUSTMENT=0.12)
if [[ ${2:-} == --spread ]]; then
    if [[ $# -ne 2 ]]; then
        echo "--spread takes no additional arguments." >&2
        exit 2
    fi
    checkpoint="$reference/28-openroad-globalplacement/state_in.json"
    container_checkpoint="$saved_design/${checkpoint#"$design/"}"
    stage=spread
    limit=45m
    steps=(--from OpenROAD.GlobalPlacement --to OpenROAD.GlobalRouting)
    overrides+=(-c PL_TARGET_DENSITY_PCT=55)
elif [[ $# -gt 1 ]]; then
    global=$(realpath "$2")
    density=$(python3 -c 'import json, sys
cfg = json.load(open(sys.argv[1]))
if cfg["GRT_ADJUSTMENT"] != 0.12:
    sys.exit("Expected a global route with 12% track reservation.")
print(cfg["PL_TARGET_DENSITY_PCT"])' \
        "$global/resolved.json")
    global_steps=("$global"/[0-9]*-openroad-globalrouting)
    if [[ ${#global_steps[@]} -ne 1 || ! -d ${global_steps[0]} ]]; then
        echo "Expected one global-routing step directory in $global." >&2
        exit 2
    fi
    if ! awk '/^Total[[:space:]]+[0-9]/ { overflow=$NF } END { exit !(overflow == "0") }' \
        "${global_steps[0]}/openroad-globalrouting.log"; then
        echo "Detailed routing requires a global route with zero overflow." >&2
        exit 2
    fi
    checkpoint="${global_steps[0]}/state_out.json"
    saved_global=$(python3 -c 'import json, pathlib, sys; print(pathlib.Path(json.load(open(sys.argv[1]))["odb"]).parents[1])' \
        "$checkpoint")
    container_checkpoint="$saved_global/${checkpoint#"$global/"}"
    stage=sta
    limit=35m
    steps=(--from OpenROAD.CheckAntennas --to OpenROAD.STAPostPNR)
    if [[ $global == "$saved_global" ]]; then
        mounts=(--volume "$(dirname "$global"):$(dirname "$global"):ro")
    else
        mounts=(--volume "$global:$saved_global:ro")
    fi
    overrides+=(-c "PL_TARGET_DENSITY_PCT=$density")
    if [[ $density == 55 ]]; then
        overrides+=(-c DRT_SAVE_DRC_REPORT_ITERS=5)
    fi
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
    "${steps[@]}" "${overrides[@]}" "$saved_design/src/config_merged.json" \
    2>&1 | tee "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
