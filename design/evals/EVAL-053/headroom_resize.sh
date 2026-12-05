#!/usr/bin/env bash
# Probe the post-CTS timing resizer with a stricter SDC fanout target.
# This step does not repair fanout, so use it only to show that.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

run=$(realpath "${1:?pass a completed CHG-031 route run}")
base=$(realpath "${2:?pass the CHG-031 configuration trial}")
target=${3:?pass the fanout target, 2 to 8}
to=${4:-OpenROAD.ResizerTimingPostCTS}
[[ $target =~ ^[2-8]$ ]]
[[ $to == OpenROAD.ResizerTimingPostCTS ]] || { echo 'This probe only stops after the resizer' >&2; exit 2; }
root=$(realpath "$BUILD_DIR/chg031")
case "$run:$base" in "$root/"*:"$root/"*) ;; *) echo 'Expected isolated CHG-031 inputs' >&2; exit 2 ;; esac
[[ $(<"$run/../exit-status") == 0 ]]
steps=("$run"/*-openroad-globalrouting/state_in.json)
[[ ${#steps[@]} -eq 1 && -s ${steps[0]} ]]
config="$base/src/config_merged.json"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$run/resolved.json")
trial=$(mktemp -d "$root/headroom.XXXXXX")
echo "Fanout target $target: $trial"

python3 - "${steps[0]}" "$trial/state.json" <<'PY'
import json
import sys
from pathlib import Path

state = json.loads(Path(sys.argv[1]).read_text())
for view in ('def', 'nl', 'pnl', 'sdf'):
    state.pop(view, None)
if not {'odb', 'sdc', 'json_h', 'vh'} <= set(state):
    raise SystemExit('Checkpoint is missing a required view')
Path(sys.argv[2]).write_text(json.dumps(state, indent=2) + '\n')
PY

mkdir "$trial/run"
container="protoemu-${trial##*.}-headroom"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp
    --volume "$PROTOEMU_ROOT:$PROTOEMU_ROOT:ro" --volume "$root:$root:ro"
    --volume "$pdk_root:$pdk_root:ro"
    --volume "$trial:$trial" --workdir "$trial")
image="ghcr.io/librelane/librelane:$LIBRELANE_TAG"
flow=(librelane --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8)

status=0
timeout --kill-after=15s 120m "${docker_args[@]}" "$image" "${flow[@]}" \
    --run-tag chg031-headroom --force-run-dir "$trial/run" \
    --with-initial-state "$trial/state.json" \
    --from OpenROAD.ResizerTimingPostCTS --to "$to" \
    -c CLOCK_PERIOD=16.6666 -c "MAX_FANOUT_CONSTRAINT=$target" "$config" \
    > "$trial/console.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
tail -20 "$trial/console.log"
exit "$status"
