#!/usr/bin/env bash
# Swap the reported electrical offenders, legalize, reroute and re-extract the adopted layout.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

reference=$(realpath "${1:?pass the standard CHG-029 reference run}")
planted=$(realpath "${2:?pass the trial directory containing upsized.odb and state.json}")
swaps=${3:?pass a buffer swap list or - for a split-only repair}
if [[ ${FANOUT_SPLITS:-} == - ]]; then unset FANOUT_SPLITS; fi
swaps=${3:?pass a buffer swap list or - for a split-only repair}
if [[ $swaps == - ]]; then
    if [[ -z ${FANOUT_SPLITS:-} ]]; then
        echo 'No swaps and no fanout splits: checkpoint is reused unchanged'
    fi
else
    swaps=$(realpath "$swaps")
fi
design=$(cd "$reference/../.." && pwd)
config=$(realpath "${4:-$design/src/config_merged.json}")
route_settings=(-c CLOCK_PERIOD=16.6666)
if [[ -n ${DRT_REPAIR_ROUNDS:-} ]]; then
    [[ $DRT_REPAIR_ROUNDS =~ ^[1-9][0-9]?$ ]] || { echo 'Expected 1 to 99 detailed-route antenna repair rounds' >&2; exit 2; }
    route_settings+=(-c "DRT_ANTENNA_REPAIR_ITERS=$DRT_REPAIR_ROUNDS")
fi
if [[ -n ${EXTRA_CONFIG:-} ]]; then
    for setting in $EXTRA_CONFIG; do
        [[ $setting =~ ^[A-Z_]+=.*$ ]] || { echo "Expected KEY=VALUE, got: $setting" >&2; exit 2; }
        route_settings+=(-c "$setting")
    done
fi
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$reference/resolved.json")
test -s "$planted/upsized.odb"
root="$BUILD_DIR/chg031"
mkdir -p "$root"
trial=$(mktemp -d "$root/electrical.XXXXXX")
echo "Electrical repair: $trial"
if [[ $swaps == - ]]; then
    : > "$trial/buffers.swaps"
else
    cp -- "$swaps" "$trial/buffers.swaps"
fi

container="protoemu-${trial##*.}-electrical"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp --env "TRIAL_DIR=$trial"
    --volume "$design:$design:ro" --volume "$pdk_root:$pdk_root:ro"
    --volume "$(dirname "$planted"):$(dirname "$planted"):ro" --volume "$trial:$trial"
    --workdir "$trial")
image="ghcr.io/librelane/librelane:$LIBRELANE_TAG"
flow=(librelane --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8)

cell_lib=$(python3 -c '
import fnmatch, json, sys
cfg = json.load(open(sys.argv[1]))
(lib,) = [lib for glob, libs in cfg["CELL_LIBS"].items()
          if fnmatch.fnmatchcase(cfg["DEFAULT_CORNER"], glob) for lib in libs]
print(lib)
' "$reference/resolved.json")
script=$(realpath "${RESIZE_SCRIPT:-$(dirname "$0")/../../evals/EVAL-050/resize_fetch.tcl}")
fanout_args=()
if [[ -n ${FANOUT_SPLITS:-} ]]; then
    cp -- "$FANOUT_SPLITS" "$trial/fanout.splits"
    fanout_args=(--env "FANOUT_SPLITS=$trial/fanout.splits"
        --volume "$(realpath "$(dirname "$0")/split_fanout.tcl"):/split_fanout.tcl:ro")
fi
timeout --kill-after=15s 3m "${docker_args[@]}" --env "SAVED_ODB=$planted/upsized.odb" \
    --env "CELL_LIB=$cell_lib" --env "BUFFER_SWAPS=$trial/buffers.swaps" \
    --env "SLEW_RELAY=${SLEW_RELAY:-}" \
    --volume "$script:/resize_fetch.tcl:ro" "${fanout_args[@]}" "$image" \
    openroad -no_splash -exit -threads 4 /resize_fetch.tcl 2>&1 | tee -a "$trial/console.log"
test -s "$trial/upsized.odb"

python3 - "$planted/state.json" "$trial" <<'PY'
import json
import sys
from pathlib import Path

state = json.loads(Path(sys.argv[1]).read_text())
trial = Path(sys.argv[2])
state['odb'] = str(trial / 'upsized.odb')
for view in ('def', 'nl', 'pnl', 'sdf', 'spef'):
    state.pop(view, None)
(trial / 'state.json').write_text(json.dumps(state, indent=2) + '\n')
PY

mkdir "$trial/run"
status=0
timeout --kill-after=15s 90m "${docker_args[@]}" "$image" "${flow[@]}" \
    --run-tag chg031-electrical --force-run-dir "$trial/run" \
    --with-initial-state "$trial/state.json" \
    --from OpenROAD.GlobalRouting --to OpenROAD.STAPostPNR \
    "${route_settings[@]}" "$config" \
    2>&1 | tee -a "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
tail -20 "$trial/console.log"
exit "$status"
