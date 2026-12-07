#!/usr/bin/env bash
# Replay the finishing physical repair from the recorded pre-route checkpoint.
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"

eval_dir="$PROTOEMU_ROOT/design/evals/EVAL-053"
manifest="$eval_dir/chg031-final-layout.sha256"
top=tt_um_linggaaradhanas22_protoemu

check() {
    printf '%s  %s\n' "$1" "$2" | sha256sum -c
}

verify() {
    local route stream archive prechecked expected_spef replay_spef file
    route=$(realpath -e "$1")
    stream=$(realpath -e "$2")
    archive="$PROTOEMU_ROOT/runs/adopted/chg031-final/final"
    prechecked="$PROTOEMU_ROOT/runs/task130-precheck/artifact"
    (cd "$archive" && sha256sum -c "$manifest")
    (cd "$route" && sha256sum -c <(grep -v '  spef/' "$manifest"))
    (cd "$stream" && sha256sum -c <(grep -v '  spef/' "$manifest"))
    expected_spef="$archive/spef/nom/$top.nom.spef"
    replay_spef="$route/spef/nom/$top.nom.spef"
    for file in "$expected_spef" "$replay_spef"; do
        sed -n '3p' "$file" | grep -Eq '^\*DATE "[^"]+"$'
    done
    cmp <(sed '3d' "$expected_spef") <(sed '3d' "$replay_spef")
    cmp "$replay_spef" "$stream/spef/nom/$top.nom.spef"
    echo 'SPEF matches except for the date field.'
    check 5ed6eedba27e4b01690029c5386ce0d8351981fc078fe32ede0cfb19c2392b2d "$stream/lef/$top.lef"
    check 6ba49bc6084eb53cb0117c9b2bebaeac49378de5aa9bddae532ed3b73419b8b1 "$prechecked/$top.gds"
    python3 "$PROTOEMU_ROOT/scripts/compare_gds.py" "$prechecked/$top.gds" "$stream/gds/$top.gds"
}

if [[ $# == 3 && $1 == --verify ]]; then
    verify "$2" "$3"
    exit
fi
if [[ $# != 1 || $1 == --verify ]]; then
    echo 'Usage: bash scripts/replay_chg031.sh <CHG-029 reference run directory>' >&2
    echo '       bash scripts/replay_chg031.sh --verify <route/final> <stream/final>' >&2
    exit 2
fi

reference=$(realpath "$1")
root=$(realpath "$BUILD_DIR/chg031")
parent="$root/electrical.d2Tzy3"
base="$root/chg031c.bZgjv4"

git diff --exit-code 7dd55ca HEAD -- src info.yaml
git diff --exit-code HEAD -- src info.yaml
for source in "$PROTOEMU_ROOT"/src/*.v; do cmp "$source" "$base/src/${source##*/}"; done
test "$PDK" = ihp-sg13cmos5l
test "$LIBRELANE_TAG" = 3.1.0.dev4
test "$(docker image inspect "ghcr.io/librelane/librelane:$LIBRELANE_TAG" --format '{{.Id}}')" = \
    sha256:af2405f5d48d8fe14d406ecce913811177a95e365e3b625859677307cace2469

check 5968dca42f0d24b1776a389a3f6a13353499fb281f9d1128eb778556c83a3a05 "$reference/resolved.json"
check b5d834ac86473054e4f49e117230c23f7b9064dfb36f3c794ad1cecbb3083d6a "$base/src/config_merged.json"
check d1468bebcce85c48b3ebba6a51698a12b9f77ad703178a1a8cb39397e7631400 "$parent/state.json"
check 7268d994173d07e7b4629e84067342f9eae42cacc44fd15f0465cc9fcc2cbb1e "$parent/upsized.odb"
check f3a865794904885bc11846cee301eb0ac47fbecbb0e3c1a0cabcbd1883e67e04 \
    "$base/place/05-yosys-jsonheader/$top.h.json"
check a8ac2d331404f9ef0b64c2a8e83855421de2bd36bd41e1fe6fe4f23b7190fd46 \
    "$base/place/29-odb-writeverilogheader/$top.vh"
check 2236ce08ebaed69baff994f2993ad9c821b7a5ff2d3280bc14ec52246f09ad6f \
    "$root/cts8.BNAZHz/run/03-openroad-resizertimingpostcts/$top.sdc"
check 7969d2597325dc49e1ce67bf1c60a8ae92ae049cbea50a0c3ca8e385892568fb "$eval_dir/cts8-final-fix2.splits"

mkdir -p "$PROTOEMU_ROOT/runs/replay-chg031"
logs=$(mktemp -d "$PROTOEMU_ROOT/runs/replay-chg031/run.XXXXXX")
echo "Replay logs: $logs"

SLEW_RELAY='' RESIZE_SCRIPT="$eval_dir/resize_any.tcl" \
    FANOUT_SPLITS="$eval_dir/cts8-final-fix2.splits" DRT_REPAIR_ROUNDS=6 \
    EXTRA_CONFIG='GRT_ANTENNA_REPAIR_JUMPER_ONLY=True' \
    bash "$eval_dir/electrical_repair.sh" "$reference" "$parent" - "$base/src/config_merged.json" \
    | tee "$logs/repair.log"
trial=$(sed -n 's/^Electrical repair: //p' "$logs/repair.log")
test -d "$trial/run/final"
(cd "$trial/run/final" && sha256sum def/*.def odb/*.odb nl/*.nl.v pnl/*.pnl.v spef/*/*.spef) \
    > "$logs/replay-layout.sha256"
diff -u "$manifest" "$logs/replay-layout.sha256" > "$logs/layout.diff" || [[ $? == 1 ]]

bash "$eval_dir/physical.sh" stream "$trial/run" "$base" "$logs/replay-layout.sha256" \
    | tee "$logs/stream.log"
stream=$(sed -n 's/^CHG-031 stream: //p' "$logs/stream.log")
gds="$stream/final/gds/$top.gds"
sha256sum "$gds" | tee "$logs/replay-gds.sha256"
printf 'Repair: %s\nStream-out: %s\nLogs: %s\n' "$trial" "$stream" "$logs"
verify "$trial/run/final" "$stream/final" | tee "$logs/verification.log"
