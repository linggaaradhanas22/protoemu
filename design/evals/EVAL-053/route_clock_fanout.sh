#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

base=$(realpath "${1:?pass the chg031c trial directory}")
size=${2:-8}
case "$size" in 4|6|7|8) ;; *) echo 'Use a screened cluster size: 4, 6, 7, or 8' >&2; exit 2 ;; esac
checkpoint="$base/place/35-openroad-cts/state_in.json"
config="$base/src/config_merged.json"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$base/place/resolved.json")
test -s "$checkpoint"
test -s "$config"
trial=$(mktemp -d "$BUILD_DIR/chg031/cts${size}.XXXXXX")
echo "Clock fanout route: $trial"
mkdir "$trial/run"
sha256sum "$checkpoint" "$config" > "$trial/inputs.sha256"

container="protoemu-${trial##*.}-cts${size}"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
status=0
timeout --kill-after=15s 90m docker run --rm --name "$container" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$base:$base:ro" --volume "$pdk_root:$pdk_root:ro" \
    --volume "$trial:$trial" --workdir "$trial" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" \
    librelane --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag "chg031-cts${size}" --force-run-dir "$trial/run" \
    --with-initial-state "$checkpoint" --from OpenROAD.CTS --to OpenROAD.STAPostPNR \
    -c CLOCK_PERIOD=16.6666 -c "CTS_SINK_CLUSTERING_SIZE=$size" "$config" \
    2>&1 | tee "$trial/console.log" || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
