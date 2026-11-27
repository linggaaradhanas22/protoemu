#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

reference=$(realpath "${1:?pass the source LibreLane run directory}")
checkpoint="$reference/39-openroad-globalrouting/state_out.json"
cd "$(dirname "$reference")/.."
test -f "$checkpoint"
pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' \
    "$reference/resolved.json")
test -d "$pdk_root/$PDK"
trial=$(mktemp -d "$PWD/runs/eval036-postgrt.XXXXXX")
echo "Source run: $reference"
echo "Exploratory run: $trial"

librelane --docker-mount "$pdk_root" --docker-no-tty --dockerized \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag eval036-postgrt --force-run-dir "$trial" --with-initial-state "$checkpoint" \
    --from OpenROAD.RepairDesignPostGRT --to OpenROAD.STAPostPNR \
    -c RUN_POST_GRT_DESIGN_REPAIR=true -c RUN_POST_GRT_RESIZER_TIMING=true \
    -c GRT_RESIZER_SETUP_SLACK_MARGIN=0.20 src/config_merged.json
