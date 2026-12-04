#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

place=$(realpath "${1:?pass the chg031c placement run}")
cts="$place/35-openroad-cts"
mapfile -t inputs < <(python3 - "$cts/state_in.json" "$place/resolved.json" <<'PY'
import json
import sys

with open(sys.argv[1]) as f:
    state = json.load(f)
with open(sys.argv[2]) as f:
    config = json.load(f)
print(state['odb'], state['sdc'], config['PDK_ROOT'], sep='\n')
PY
)
[[ ${#inputs[@]} -eq 3 ]]
for file in "$cts/_env.tcl" "${inputs[0]}" "${inputs[1]}"; do test -s "$file"; done
trial=$(mktemp -d "$BUILD_DIR/chg031/clock-screen.XXXXXX")
printf 'Clock fanout screen: %s\n' "$trial"
sha256sum "$cts/_env.tcl" "${inputs[0]}" "${inputs[1]}" > "$trial/inputs.sha256"
script="$PROTOEMU_ROOT/design/evals/EVAL-053/clock_fanout_screen.tcl"
for size in auto 8 7 6 4; do
    timeout --kill-after=15s 5m docker run --rm --network none \
        --user "$(id -u):$(id -g)" --env HOME=/tmp --env "SCREEN_SIZE=$size" \
        --volume "$cts/_env.tcl:/input.tcl:ro" --volume "${inputs[0]}:/input.odb:ro" \
        --volume "${inputs[1]}:/input.sdc:ro" --volume "${inputs[2]}:${inputs[2]}:ro" \
        --volume "$script:/screen.tcl:ro" "ghcr.io/librelane/librelane:$LIBRELANE_TAG" \
        openroad -threads 4 -no_splash -exit /screen.tcl > "$trial/$size.log" 2>&1 || {
        tail -20 "$trial/$size.log"
        exit 1
    }
    grep '^RESULT ' "$trial/$size.log"
done
