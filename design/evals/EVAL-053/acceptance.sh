#!/usr/bin/env bash
# Replay the final acceptance cases on a mapped netlist through the external pins.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

rev=${1:?pass the RTL revision for the release corpus}
netlist_run=${2:?pass a flow run directory containing final/nl}
reference=$(realpath "${3:?pass the standard CHG-029 reference run}")
netlist=$(realpath "$(ls "$netlist_run"/final/nl/*.nl.v)")
suffix=$(basename "$netlist_run")
trial=$(mktemp -d "$BUILD_DIR/chg031/acceptance.XXXXXX")
echo "Final acceptance: $trial"

git archive "$rev" test sw models scripts info.yaml | tar -xC "$trial"
cp test/test_gate_acceptance.py "$trial/test/"
cp "$netlist" "$trial/test/gate_level_netlist.v"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$reference/resolved.json")
prefix=${PDK#ihp-}
io_models="$pdk_root/$PDK/libs.ref/${prefix}_io/verilog/${prefix}_io.v"
cells="$pdk_root/$PDK/libs.ref/${prefix}_stdcell/verilog"
python3 design/evals/EVAL-052/functional_models.py "$cells/${prefix}_stdcell.v" "$netlist" \
    "$trial/test/functional_stdcell.v" > "$trial/model-bindings.txt"
sha256sum "$netlist" "$io_models" "$cells/${prefix}_udp.v" "$cells/${prefix}_stdcell.v" > "$trial/inputs.sha256"

status=0
PDK_ROOT="$pdk_root" PYTHONPATH="$trial${PYTHONPATH:+:$PYTHONPATH}" \
    timeout --kill-after=15s 150m bash "$trial/scripts/gl_sim.sh" \
    COCOTB_TEST_MODULES=test_gate_acceptance COCOTB_TEST_FILTER=test_final_gate_level_regression \
    COCOTB_PLUSARGS=+NO_WAVES COCOTB_RANDOM_SEED=1796388754 \
    SIM_BUILD="sim_build/acceptance-$suffix" \
    "VERILOG_SOURCES=$io_models $cells/${prefix}_udp.v $trial/test/functional_stdcell.v $trial/test/gate_level_netlist.v $trial/test/tb.v" \
    > "$trial/console.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
tail -25 "$trial/console.log"
exit "$status"
