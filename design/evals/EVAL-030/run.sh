#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

cd "$BUILD_DIR"
baseline="$BUILD_DIR/runs/wokwi"
checkpoint="$baseline/39-openroad-globalrouting/state_out.json"
cmp "$PROTOEMU_ROOT/reports/harden/20261124_1106/metrics.json" "$baseline/final/metrics.json"
for file in "$PROTOEMU_ROOT"/src/*.v; do
    cmp "$file" "src/${file##*/}"
done
test -f "$checkpoint"
pdk_version_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' \
    "$baseline/resolved.json")
test -d "$pdk_version_root/$PDK"
candidate=$(mktemp -d "$BUILD_DIR/runs/chg018-postgrt.XXXXXX")
echo "Candidate run: $candidate"

librelane --docker-mount "$pdk_version_root" --docker-no-tty --dockerized \
    --pdk-root "$pdk_version_root" --manual-pdk -p "$PDK" --condensed \
    --run-tag chg018-postgrt --force-run-dir "$candidate" \
    --with-initial-state "$checkpoint" --from OpenROAD.RepairDesignPostGRT \
    -c RUN_POST_GRT_DESIGN_REPAIR=true -c RUN_POST_GRT_RESIZER_TIMING=true \
    src/config_merged.json
