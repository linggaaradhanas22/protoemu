#!/usr/bin/env bash
# Run the unchanged four-state pad test on a mapped netlist without hierarchical probes.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

rev=${1:?pass the RTL revision for the test corpus}
netlist_run=${2:?pass a flow run directory containing final/nl}
reference=$(realpath "${3:?pass the standard CHG-029 reference run}")
netlist=$(realpath "$(ls "$netlist_run"/final/nl/*.nl.v)")
seed=${4:-1796368754}
wall_limit=${GATE_PINS_TIMEOUT:-120m}
name=$(basename "$(dirname "$(dirname "$netlist_run")")")-$(basename "$netlist_run")
trial=$(mktemp -d "$BUILD_DIR/chg031/gates-pins.XXXXXX")
echo "Four-state pad test: $trial"

git archive "$rev" test sw models scripts info.yaml | tar -xC "$trial"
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
    timeout --kill-after=15s "$wall_limit" bash "$trial/scripts/gl_sim.sh" \
    COCOTB_TEST_MODULES=test_system_pins COCOTB_TEST_FILTER=test_external_pin_interface \
    COCOTB_PLUSARGS=+NO_WAVES COCOTB_RANDOM_SEED="$seed" \
    "VERILOG_SOURCES=$io_models $cells/${prefix}_udp.v $trial/test/functional_stdcell.v $trial/test/gate_level_netlist.v $trial/test/tb.v" \
    > "$trial/console.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
tail -20 "$trial/console.log"
exit "$status"
