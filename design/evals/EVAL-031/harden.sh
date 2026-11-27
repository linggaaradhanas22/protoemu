#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

revision=$(git rev-parse --verify "${1:?pass candidate commit}^{commit}")
baseline="$BUILD_DIR/runs/wokwi"
cmp reports/harden/20261124_1106/metrics.json "$baseline/final/metrics.json"
git diff --exit-code 1ad975f "$revision" -- src/config.json info.yaml
pdk_version_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' \
    "$baseline/resolved.json")
test -d "$pdk_version_root/$PDK"

trial=$(mktemp -d "$HOME/protoemu-chg019.XXXXXX")
echo "Candidate $revision: $trial"
git archive "$revision" src | tar -xC "$trial"
template="tt/tech/$PDK/def/tt_block_8x4_pgvdd.def"
mkdir -p "$trial/${template%/*}" "$trial/runs/chg019"
cp "$BUILD_DIR/$template" "$trial/$template"
cp "$BUILD_DIR/src/config_merged.json" "$trial/src/config_merged.json"
cd "$trial"

librelane --docker-mount "$pdk_version_root" --docker-no-tty --dockerized \
    --pdk-root "$pdk_version_root" --manual-pdk -p "$PDK" --condensed \
    --run-tag chg019 --force-run-dir "$trial/runs/chg019" src/config_merged.json
