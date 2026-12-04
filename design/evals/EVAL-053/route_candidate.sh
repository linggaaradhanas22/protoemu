#!/usr/bin/env bash
# Route a candidate RTL with the EVAL-051 timing swaps, then recheck the strict period.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

rev=${1:?pass the candidate revision or worktree commit}
reference=$(realpath "${2:?pass the standard CHG-029 reference run}")
swaps=$(realpath "${3:?pass the timing buffer swap list}")
tag=${4:?pass a lowercase run tag}
if [[ ! "$tag" =~ ^[a-z0-9]+$ ]]; then
    echo "Run tag must be lowercase letters and digits" >&2
    exit 2
fi
design=$(cd "$reference/../.." && pwd)
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$reference/resolved.json")
root="$BUILD_DIR/chg031"
mkdir -p "$root"
trial=$(mktemp -d "$root/$tag.XXXXXX")
echo "Candidate route: $trial"
git archive "$rev" src | tar -xC "$trial"
cp "$design/src/config_merged.json" "$trial/src/"
cp -a "$design/tt" "$trial/"
cp -- "$swaps" "$trial/buffers.swaps"
mkdir "$trial/cts" "$trial/run"
(cd "$trial" && sha256sum src/*) > "$trial/inputs.sha256"

container="protoemu-${trial##*.}-route"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp --env "TRIAL_DIR=$trial"
    --volume "$design:$design:ro" --volume "$pdk_root:$pdk_root:ro"
    --volume "$trial:$trial" --workdir "$trial")
image="ghcr.io/librelane/librelane:$LIBRELANE_TAG"
flow=(librelane --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8)

status=0
timeout --kill-after=15s 60m "${docker_args[@]}" "$image" "${flow[@]}" \
    --run-tag "$tag-cts" --force-run-dir "$trial/cts" --to OpenROAD.CTS \
    -c CLOCK_PERIOD=16.667 "$trial/src/config_merged.json" \
    > "$trial/cts.log" 2>&1 || status=$?
if ((status)); then tail -20 "$trial/cts.log"; printf '%s\n' "$status" > "$trial/exit-status"; exit "$status"; fi

cts_state=$(ls "$trial/cts"/[0-9]*-openroad-cts/state_out.json)
python3 - "$cts_state" "$trial/state.json" <<'PY'
import json
import sys
from pathlib import Path

state = json.loads(Path(sys.argv[1]).read_text())
state['odb'] = str(Path(sys.argv[2]).parent / 'upsized.odb')
for view in ('def', 'nl', 'pnl', 'sdf', 'spef'):
    state.pop(view, None)
Path(sys.argv[2]).write_text(json.dumps(state, indent=2) + '\n')
PY
saved_odb=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["odb"])' "$cts_state")

cell_lib=$(python3 -c '
import fnmatch, json, sys
cfg = json.load(open(sys.argv[1]))
(lib,) = [lib for glob, libs in cfg["CELL_LIBS"].items()
          if fnmatch.fnmatchcase(cfg["DEFAULT_CORNER"], glob) for lib in libs]
print(lib)
' "$reference/resolved.json")
script=$(realpath "$(dirname "$0")/../../evals/EVAL-050/resize_fetch.tcl")
timeout --kill-after=15s 3m "${docker_args[@]}" --env "SAVED_ODB=$saved_odb" \
    --env "CELL_LIB=$cell_lib" --env "BUFFER_SWAPS=$trial/buffers.swaps" \
    --volume "$script:/resize_fetch.tcl:ro" "$image" \
    openroad -no_splash -exit -threads 4 /resize_fetch.tcl 2>&1 | tee -a "$trial/console.log"
test -s "$trial/upsized.odb"

timeout --kill-after=15s 90m "${docker_args[@]}" "$image" "${flow[@]}" \
    --run-tag "$tag-route" --force-run-dir "$trial/run" \
    --with-initial-state "$trial/state.json" \
    --from OpenROAD.GlobalRouting --to OpenROAD.STAPostPNR \
    -c CLOCK_PERIOD=16.667 "$trial/src/config_merged.json" \
    2>&1 | tee -a "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
if ((status)); then exit "$status"; fi

bash design/evals/EVAL-051/recheck_period.sh "$reference" "$trial/run" 2>&1 | tee -a "$trial/console.log"
