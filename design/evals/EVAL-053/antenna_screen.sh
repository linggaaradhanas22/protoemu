#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

run=$(realpath "${1:?pass the CHG-031 route run}")
base=$(realpath "${2:?pass the CHG-031 configuration trial directory}")
mode=${3:?pass jumper-only or nominal-margin}
root=$(realpath "$BUILD_DIR/chg031")
case "$run:$base" in "$root/"*:"$root/"*) ;; *) echo 'Expected isolated CHG-031 inputs' >&2; exit 2 ;; esac
case "$mode" in
    jumper-only) override=GRT_ANTENNA_REPAIR_JUMPER_ONLY=True ;;
    nominal-margin) override=GRT_ANTENNA_REPAIR_MARGIN=0 ;;
    *) echo "Unknown antenna screen: $mode" >&2; exit 2 ;;
esac
steps=("$run"/*-openroad-repairantennas/state_in.json)
[[ ${#steps[@]} -eq 1 && -s ${steps[0]} ]]
checkpoint=${steps[0]}
config="$base/src/config_merged.json"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$run/resolved.json")
trial=$(mktemp -d "$root/antenna-$mode.XXXXXX")
echo "Antenna screen ($mode): $trial"
sha256sum "$checkpoint" "$config" > "$trial/inputs.sha256"
container="protoemu-${trial##*.}-antenna"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
status=0
timeout --kill-after=15s 10m docker run --rm --name "$container" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$root:$root:ro" --volume "$trial:$trial" \
    --volume "$pdk_root:$pdk_root:ro" --workdir "$trial" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag "chg031-$mode" --force-run-dir "$trial" --with-initial-state "$checkpoint" \
    --from OpenROAD.RepairAntennas --to OpenROAD.RepairAntennas \
    -c CLOCK_PERIOD=16.6666 -c "$override" "$config" > "$trial/console.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
if ((status)); then tail -20 "$trial/console.log"; exit "$status"; fi
grep -E 'Found .* antenna violations|Inserted .*jumpers|.*diode.*inserted' \
    "$trial"/*-openroad-repairantennas/*-openroad-*/openroad-*.log || true
python3 - "$trial/final/metrics.json" <<'PY'
import json
import sys

with open(sys.argv[1]) as stream:
    metrics = json.load(stream)
for key in ('antenna_diodes_count', 'route__antenna_violation__count'):
    print(f'{key}: {metrics[key]}')
PY
