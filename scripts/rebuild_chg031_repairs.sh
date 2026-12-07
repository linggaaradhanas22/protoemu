#!/usr/bin/env bash
# Replay the recorded placement edits, then route and verify the final design.
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"

if [[ $# != 1 ]]; then
    echo 'Usage: bash scripts/rebuild_chg031_repairs.sh <bootstrap run directory>' >&2
    exit 2
fi
build=$(realpath -e "$1")
root=$(realpath -e "$BUILD_DIR/chg031")
case "$build" in "$root"/source-cts.*) ;; *) echo 'Expected a CHG-031 bootstrap run' >&2; exit 2 ;; esac
eval_dir="$PROTOEMU_ROOT/design/evals/EVAL-053"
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
lib="$pdk_root/$PDK/libs.ref/sg13cmos5l_stdcell/lib/sg13cmos5l_stdcell_typ_1p20V_25C.lib"
echo "Preflight: build=$build PDK=$pdk_root"
test "$(git rev-parse HEAD:src)" = 6cf47d44a8a418a4fd8bb5b165bc922309edc5bd
test "$(git rev-parse HEAD:info.yaml)" = 17713b6f65abeebb42d0d5ef85f0cfe4b98cc45a
git diff --exit-code HEAD -- src info.yaml
for source in "$PROTOEMU_ROOT"/src/*.v; do cmp "$source" "$build/src/${source##*/}"; done
cmp info.yaml "$build/info.yaml"
test "$PDK" = ihp-sg13cmos5l
docker image inspect "$image" > /dev/null 2>&1 || docker tag "$pinned" "$image"
docker image inspect "$image" > /dev/null
echo "Preflight: source, bootstrap inputs and image ok"

check() { printf '%s  %s\n' "$1" "$2" | sha256sum -c; }
check b5d834ac86473054e4f49e117230c23f7b9064dfb36f3c794ad1cecbb3083d6a "$build/src/config_merged.json"
cts=("$build"/cts/*-openroad-resizertimingpostcts)
test "${#cts[@]}" = 1
check 2236ce08ebaed69baff994f2993ad9c821b7a5ff2d3280bc14ec52246f09ad6f "${cts[0]}/$top.sdc"
previous="${cts[0]}/$top.odb"
check 9599ece8da3e8a4d8f196fffd79137087929822d2bc27905d5b1add01ca99852 "$previous"

out=$(mktemp -d "$build/repair.XXXXXX")
printf 'Repair sequence: %s\n' "$out"
empty="$out/empty.swaps"
: > "$empty"
container="protoemu-${build##*/}-${out##*.}"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp
    --volume "$build:$build" --volume "$pdk_root:$pdk_root:ro"
    --volume "$eval_dir:/recipe:ro" --volume "$eval_dir/split_fanout.tcl:/split_fanout.tcl:ro")

stage() {
    local stage_dir="$out/$1" swaps="/recipe/$2" splits=$3 relay=$4 expected=$5
    local split_args=()
    mkdir "$stage_dir"
    if [[ $2 == - ]]; then swaps=$empty; fi
    if [[ $splits != - ]]; then split_args=(--env "FANOUT_SPLITS=/recipe/$splits"); fi
    timeout --kill-after=15s 3m "${docker_args[@]}" "${split_args[@]}" --workdir "$stage_dir" \
        --env "TRIAL_DIR=$stage_dir" --env "SAVED_ODB=$previous" --env "CELL_LIB=$lib" \
        --env "BUFFER_SWAPS=$swaps" --env "SLEW_RELAY=$relay" \
        "$image" openroad -no_splash -exit -threads 4 /recipe/resize_any.tcl > "$stage_dir/console.log" 2>&1 \
        || { tail -n 30 "$stage_dir/console.log"; return 1; }
    previous="$stage_dir/upsized.odb"
    check "$expected" "$previous"
}

stage size-eight cts8-refine12.swaps cts8-fanout.splits '_44631_ _44632_ _13408_' \
    1f43b7b698ab7f598ba576c9e43b6a952ada92bf41a62b28373c1a6101ad8134
stage residual cts8-residual-cap.swaps cts8-residual-fanout.splits '' \
    56e78346cd3878a8bc66a4c77e94f98f3cda3fb32979d23ed7fefc24f7c44e5e
stage residual2 cts8-residual2-cap.swaps cts8-residual2-fanout.splits '' \
    4ff794e86d0c89eef62056d36165a9343133a5f249dad173212bc5767e5b4842
stage residual3 cts8-residual3-cap.swaps cts8-residual3-fanout.splits '' \
    b0c83ce05b9cc43f572b206ecbe733008663a3fb6563dc6ec4144a37fb5c5779
stage residual4 - cts8-residual4-fanout.splits '' \
    c6ffe99f6fd1856a908c1a606d1c670f851ea2783c2e31d48c649c4b7a9b9204
stage diode-headroom cts8-diode-headroom.swaps cts8-diode-headroom.splits '' \
    b14f4ffebf39fbd6c749444909efafff7e943b05ac8dd8fb02402afb50dda711
stage final1 cts8-final-fix.swaps cts8-final-fix.splits '' \
    7268d994173d07e7b4629e84067342f9eae42cacc44fd15f0465cc9fcc2cbb1e
stage final2 - cts8-final-fix2.splits '' \
    80fd44257f95855387bf80f883092277877075423627628b33bbf558f471322b

final_dir="$out/final2"
python3 - "${cts[0]}/state_out.json" "$previous" "$final_dir/state.json" <<'PY'
import json
from pathlib import Path
import sys

source, odb, target = map(Path, sys.argv[1:])
state = json.loads(source.read_text())
state['odb'] = str(odb)
for view in ('def', 'nl', 'pnl', 'sdf', 'spef'):
    state.pop(view, None)
target.write_text(json.dumps(state, indent=2) + '\n')
PY
mkdir "$final_dir/run"
rc=0
timeout --kill-after=15s 90m "${docker_args[@]}" --workdir "$final_dir" "$image" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag chg031-electrical --force-run-dir "$final_dir/run" --with-initial-state "$final_dir/state.json" \
    --from OpenROAD.GlobalRouting --to OpenROAD.STAPostPNR -c CLOCK_PERIOD=16.6666 \
    -c DRT_ANTENNA_REPAIR_ITERS=6 -c GRT_ANTENNA_REPAIR_JUMPER_ONLY=True -c OPENROAD_THREADS=16 \
    "$build/src/config_merged.json" > "$out/route.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$final_dir/exit-status"
tail -n 18 "$out/route.log"
if ((rc)); then exit "$rc"; fi

routed="$final_dir/run/final"
(cd "$routed" && sha256sum def/*.def odb/*.odb nl/*.nl.v pnl/*.pnl.v spef/*/*.spef) > "$out/layout.sha256"
bash "$eval_dir/physical.sh" stream "$final_dir/run" "$build" "$out/layout.sha256" | tee "$out/stream.log"
stream=$(sed -n 's/^CHG-031 stream: //p' "$out/stream.log")
python3 "$PROTOEMU_ROOT/scripts/verify_chg031_build.py" "$routed" "$stream/final" | tee "$out/verification.log"
printf 'Verified route: %s\nVerified stream-out: %s\n' "$routed" "$stream/final"
