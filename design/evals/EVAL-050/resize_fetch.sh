#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

reference=$(realpath "${1:?pass the standard CHG-029 run directory}")
mode=${2:-}
if [[ -n $mode && $mode != --prepare-only && ! -d $mode ]]; then
    echo "Second argument must be --prepare-only or a prepared trial directory." >&2
    exit 2
fi
design=$(cd "$reference/../.." && pwd)
checkpoint="$reference/39-openroad-globalrouting/state_in.json"
cmp "$PROTOEMU_ROOT/design/evals/EVAL-047/candidate-metrics.json" "$reference/final/metrics.json"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$reference/resolved.json")
test -d "$pdk_root/$PDK"

if [[ -z $mode || $mode == --prepare-only ]]; then
    output="$BUILD_DIR/chg029"
    mkdir -p "$output"
    trial=$(mktemp -d "$output/fetch-resize.XXXXXX")
    : > "$trial/console.log"
else
    trial=$(realpath "$mode")
    test -s "$trial/upsized.odb"
fi
echo "CHG-029 fetch buffer trial: $trial"

container="protoemu-${trial##*.}-fetch-resize"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp --env "TRIAL_DIR=$trial"
    --volume "$design:$design:ro" --volume "$pdk_root:$pdk_root:ro"
    --volume "$trial:$trial" --workdir "$trial")
image="ghcr.io/librelane/librelane:$LIBRELANE_TAG"
flow=(librelane --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8)

if [[ -z $mode || $mode == --prepare-only ]]; then
    odb=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["odb"])' "$checkpoint")
    cell_lib=$(python3 -c '
import fnmatch, json, sys
cfg = json.load(open(sys.argv[1]))
(lib,) = [lib for glob, libs in cfg["CELL_LIBS"].items()
          if fnmatch.fnmatchcase(cfg["DEFAULT_CORNER"], glob) for lib in libs]
print(lib)
' "$reference/resolved.json")
    script=$(realpath "$(dirname "$0")/resize_fetch.tcl")
    swap_args=()
    if [[ -n ${BUFFER_SWAPS:-} ]]; then
        cp -- "$BUFFER_SWAPS" "$trial/buffers.swaps"
        swap_args=(--env "BUFFER_SWAPS=$trial/buffers.swaps")
    fi
    timeout --kill-after=15s 3m "${docker_args[@]}" --env "SAVED_ODB=$odb" --env "CELL_LIB=$cell_lib" \
        "${swap_args[@]}" --volume "$script:/resize_fetch.tcl:ro" "$image" \
        openroad -no_splash -exit -threads 4 /resize_fetch.tcl 2>&1 | tee -a "$trial/console.log"
    test -s "$trial/upsized.odb"
    python3 - "$checkpoint" "$trial" <<'PY'
import json
import sys
from pathlib import Path

state = json.loads(Path(sys.argv[1]).read_text())
trial = Path(sys.argv[2])
state['odb'] = str(trial / 'upsized.odb')
for view in ('def', 'nl', 'pnl', 'sdf'):
    state.pop(view, None)
(trial / 'state.json').write_text(json.dumps(state, indent=2) + '\n')
PY
    mkdir "$trial/grt"
    timeout --kill-after=15s 10m "${docker_args[@]}" "$image" "${flow[@]}" \
        --run-tag chg029-fetch-global --force-run-dir "$trial/grt" \
        --with-initial-state "$trial/state.json" --only OpenROAD.GlobalRouting \
        "$design/src/config_merged.json" 2>&1 | tee -a "$trial/console.log"
fi

steps=("$trial/grt"/[0-9]*-openroad-globalrouting)
test "${#steps[@]}" -eq 1 && test -s "${steps[0]}/state_out.json"
if ! awk '/^Total[[:space:]]+[0-9]/ { overflow=$NF } END { exit !(overflow == "0") }' \
    "${steps[0]}/openroad-globalrouting.log"; then
    echo "Refusing detailed route: global routing did not report zero overflow." >&2
    exit 1
fi
if [[ $mode == --prepare-only ]]; then exit 0; fi

mkdir "$trial/run"
status=0
timeout --kill-after=15s 55m "${docker_args[@]}" "$image" "${flow[@]}" \
    --run-tag chg029-fetch-route --force-run-dir "$trial/run" \
    --with-initial-state "${steps[0]}/state_out.json" \
    --from OpenROAD.CheckAntennas --to OpenROAD.STAPostPNR \
    -c DRT_SAVE_DRC_REPORT_ITERS=5 "$design/src/config_merged.json" \
    2>&1 | tee -a "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
