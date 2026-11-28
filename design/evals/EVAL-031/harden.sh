#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

revision=$(git rev-parse --verify "${1:?pass candidate commit}^{commit}")
tag=${2:-chg019}
if [[ ! "$tag" =~ ^chg[0-9]+$ ]]; then
    echo "Expected a run tag of the form chgNNN" >&2
    exit 2
fi
flow_limit=()
case ${3:-} in
    '') ;;
    --sta-only) flow_limit=(--to OpenROAD.STAPostPNR -j 8) ;;
    *) echo "Expected --sta-only or no third argument" >&2; exit 2 ;;
esac
baseline="$BUILD_DIR/runs/wokwi"
cmp reports/harden/20261124_1106/metrics.json "$baseline/final/metrics.json"
git diff --exit-code 1ad975f "$revision" -- src/config.json info.yaml
pdk_version_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' \
    "$baseline/resolved.json")
test -d "$pdk_version_root/$PDK"

trial=$(mktemp -d "$HOME/protoemu-$tag.XXXXXX")
echo "Candidate $revision: $trial"
git archive "$revision" src | tar -xC "$trial"
template="tt/tech/$PDK/def/tt_block_8x4_pgvdd.def"
mkdir -p "$trial/${template%/*}" "$trial/runs/$tag"
cp "$BUILD_DIR/$template" "$trial/$template"
cp "$BUILD_DIR/src/config_merged.json" "$trial/src/config_merged.json"

synth_override=()
if [[ -n ${4:-} ]]; then
    cp -- "$4" "$trial/src/trial.abc"
    synth_override=(-c "SYNTH_ABC_STRATEGY_SCRIPT=$trial/src/trial.abc")
fi
cd "$trial"

exec librelane --docker-mount "$pdk_version_root" --docker-no-tty --dockerized \
    --pdk-root "$pdk_version_root" --manual-pdk -p "$PDK" --condensed \
    --run-tag "$tag" --force-run-dir "$trial/runs/$tag" "${flow_limit[@]}" \
    "${synth_override[@]}" src/config_merged.json
