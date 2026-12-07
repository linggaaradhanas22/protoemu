#!/usr/bin/env bash
# Rebuild the placement and size-eight CTS inputs before the CHG-031 repairs.
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"

if [[ $# != 2 ]]; then
    echo 'Usage: bash scripts/bootstrap_chg031.sh <source revision> <tt-support-tools checkout>' >&2
    exit 2
fi

rev=$(git rev-parse --verify "$1^{commit}")
tools=$(realpath -e "$2")
tools_rev=$(git -C "$tools" rev-parse --verify '53ac72e^{commit}')
pdk_root=$(realpath -e "$PDK_ROOT/ciel/ihp-sg13/versions/89d42ee6d2fd9b50b86a1aada6fee6673c3e6008" 2>/dev/null || true)
if [[ -z $pdk_root ]]; then
    pdk_root=$(find "$PDK_ROOT" -maxdepth 5 -type d -name 89d42ee6d2fd9b50b86a1aada6fee6673c3e6008 2>/dev/null | head -n 1)
fi
if [[ -z $pdk_root ]]; then
    echo "Pinned PDK not found under $PDK_ROOT"; find "$PDK_ROOT" -maxdepth 4 -type d 2>/dev/null | head -n 20; exit 1
fi
image=ghcr.io/librelane/librelane:3.1.0.dev4
pinned=ghcr.io/librelane/librelane@sha256:af2405f5d48d8fe14d406ecce913811177a95e365e3b625859677307cace2469
top=tt_um_linggaaradhanas22_protoemu
echo "Preflight: PDK=$pdk_root"
test "$(git rev-parse "$rev:src")" = 6cf47d44a8a418a4fd8bb5b165bc922309edc5bd
test "$(git rev-parse "$rev:info.yaml")" = 17713b6f65abeebb42d0d5ef85f0cfe4b98cc45a
test "$PDK" = ihp-sg13cmos5l
docker image inspect "$image" > /dev/null 2>&1 || docker tag "$pinned" "$image"
docker image inspect "$image" > /dev/null
echo "Preflight: tools, source and image ok"

root="$BUILD_DIR/chg031"
mkdir -p "$root"
build=$(mktemp -d "$root/source-cts.XXXXXX")
mkdir "$build/tt" "$build/place" "$build/cts"
printf 'Bootstrap run: %s\nSource: %s\nTT tools: %s\n' "$build" "$rev" "$tools_rev"
git archive "$rev" src info.yaml | tar -x -C "$build"
git -C "$tools" archive "$tools_rev" | tar -x -C "$build/tt"
cd "$build"
XDG_CACHE_HOME="$build/cache" "${TT_TOOLS_PYTHON:-python3}" tt/tt_tool.py \
    --pdk "$PDK" --create-user-config > config.log 2>&1 || { cat config.log; exit 1; }
sha256sum -c <<'HASHES'
b5d834ac86473054e4f49e117230c23f7b9064dfb36f3c794ad1cecbb3083d6a  src/config_merged.json
64b52f2150f699edc7fb500c2f486a51eca66fd91d3efb7347200bd2cf83a2ee  tt/tech/ihp-sg13cmos5l/def/tt_block_8x4_pgvdd.def
HASHES

container="protoemu-${build##*/}"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp
    --volume "$build:$build" --volume "$pdk_root:$pdk_root:ro" --workdir "$build")
flow=("$image" librelane --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8)
run() {
    local log=$1
    shift
    if timeout --kill-after=15s 70m "${docker_args[@]}" "${flow[@]}" "$@" \
        -c CLOCK_PERIOD=16.6666 -c OPENROAD_THREADS=16 "$build/src/config_merged.json" > "$log" 2>&1; then
        tail -n 12 "$log"
    else
        local rc=$?
        tail -n 30 "$log"
        return "$rc"
    fi
}

verify_views() {
    local dir=$1 odb=$2 def=$3 nl=$4 pnl=$5
    (
        cd "$dir"
        printf '%s  %s\n' "$odb" "$top.odb" "$def" "$top.def" "$nl" "$top.nl.v" \
            "$pnl" "$top.pnl.v" \
            2236ce08ebaed69baff994f2993ad9c821b7a5ff2d3280bc14ec52246f09ad6f "$top.sdc" \
            | sha256sum -c
    )
}

run place.log --run-tag chg031-source-place --force-run-dir place --to OpenROAD.DetailedPlacement
placement=(place/*-openroad-detailedplacement)
test "${#placement[@]}" = 1
verify_views "${placement[0]}" \
    2448ec40d2403504fc8dc78c4274f173fd1dd297635ace836aa515f14cbcda61 \
    855647734f54f339c1e9d927aa658c79cca30f56939d9f6a8a6f1c5132caf5ee \
    7a9581cc14a346c78d0062610c9c10a3450e61d858314c5fbd26b0071324ad81 \
    6bd4282c1bdf521ef746a6ebcaa11c559f580b4416f6c7d39eee7d83daac5450

run cts.log --run-tag chg031-source-cts8 --force-run-dir cts \
    --with-initial-state "$build/${placement[0]}/state_out.json" \
    --from OpenROAD.CTS --to OpenROAD.ResizerTimingPostCTS -c CTS_SINK_CLUSTERING_SIZE=8
resize=(cts/*-openroad-resizertimingpostcts)
test "${#resize[@]}" = 1
verify_views "${resize[0]}" \
    9599ece8da3e8a4d8f196fffd79137087929822d2bc27905d5b1add01ca99852 \
    d2b4ade8e5c77b74eee27a1844cc5901936efb4e45bfc306f90af8af6324a885 \
    ab99a5b1ddd9584e985972d7673f69af102f24c1de7fe4694d6e4ea857e86470 \
    eb513ecdd4a409b9a138f653ccd094a4e5f40457116760031a7f4d39d1c1d6ae
printf 'Matched pre-GRT checkpoint: %s/%s/state_out.json\n' "$build" "${resize[0]}"
