#!/usr/bin/env bash
# Route a candidate RTL with buffer swaps applied after the post-CTS resizer.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

rev=${1:?pass the candidate revision or worktree commit}
reference=$(realpath "${2:?pass the standard CHG-029 reference run}")
swaps=$(realpath "${3:?pass the buffer swap list}")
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
mkdir "$trial/place" "$trial/run"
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
timeout --kill-after=15s 70m "${docker_args[@]}" "$image" "${flow[@]}" \
    --run-tag "$tag-postcts" --force-run-dir "$trial/place" --to OpenROAD.GlobalRouting \
    -c CLOCK_PERIOD=16.6666 "$trial/src/config_merged.json" \
    > "$trial/place.log" 2>&1 || status=$?
if ((status)); then tail -20 "$trial/place.log"; printf '%s\n' "$status" > "$trial/exit-status"; exit "$status"; fi

gr_state=$(ls "$trial/place"/[0-9]*-openroad-globalrouting/state_in.json)
python3 - "$gr_state" "$trial/state.json" <<'PY'
import json
import sys
from pathlib import Path

state = json.loads(Path(sys.argv[1]).read_text())
state['odb'] = str(Path(sys.argv[2]).parent / 'upsized.odb')
for view in ('def', 'nl', 'pnl', 'sdf', 'spef'):
    state.pop(view, None)
Path(sys.argv[2]).write_text(json.dumps(state, indent=2) + '\n')
PY
saved_odb=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["odb"])' "$gr_state")

cat > "$trial/filter.tcl" <<'TCL'
read_db $::env(ODB)
set block [[[ord::get_db] getChip] getBlock]
set out [open $::env(OUT) w]
foreach line [split [string trim [read [open $::env(NAMES) r]]] "\n"] {
    lassign $line name old new
    set inst [$block findInst $name]
    if {$inst ne "NULL" && [[$inst getMaster] getName] eq $old} { puts $out $line }
}
close $out
TCL
timeout --kill-after=15s 3m "${docker_args[@]}" --env "ODB=$saved_odb" \
    --env "NAMES=$trial/buffers.swaps" --env "OUT=$trial/effective.swaps" \
    --volume "$trial/filter.tcl:/filter.tcl:ro" "$image" \
    openroad -no_splash -exit /filter.tcl
test "$(wc -l < "$trial/effective.swaps")" -ge 140
mv "$trial/effective.swaps" "$trial/buffers.swaps"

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
    -c CLOCK_PERIOD=16.6666 "$trial/src/config_merged.json" \
    2>&1 | tee -a "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
