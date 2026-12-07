#!/usr/bin/env bash
# Run the final gate-level acceptance suite on a packaged Tiny Tapeout netlist.
set -eo pipefail
source "$(dirname "$0")/env.sh"
cd "$PROTOEMU_ROOT"

netlist=$(realpath -e "${1:?pass the packaged gate-level netlist}")
results=${2:-$PROTOEMU_ROOT/test/results.xml}
pdk_root="$PDK_ROOT/ciel/ihp-sg13/versions/89d42ee6d2fd9b50b86a1aada6fee6673c3e6008"
prefix=${PDK#ihp-}
io_models="$pdk_root/$PDK/libs.ref/${prefix}_io/verilog/${prefix}_io.v"
cells="$pdk_root/$PDK/libs.ref/${prefix}_stdcell/verilog"
work=$(mktemp -d "$PROTOEMU_ROOT/runs/gl-acceptance.XXXXXX")
python3 design/evals/EVAL-052/functional_models.py "$cells/${prefix}_stdcell.v" "$netlist" \
    "$work/functional_stdcell.v" > "$work/model-bindings.txt"
cp "$netlist" "$work/gate_level_netlist.v"
PDK_ROOT="$pdk_root" PYTHONPATH="$PROTOEMU_ROOT${PYTHONPATH:+:$PYTHONPATH}" make -C test -B GATES=yes \
    SIM_BUILD="sim_build/gl-acceptance-${work##*.}" COCOTB_RESULTS_FILE="$results" \
    COCOTB_TEST_MODULES=test_gate_acceptance \
    COCOTB_TEST_FILTER="${GL_FILTER:-test_final_gate_level_regression}" \
    COCOTB_PLUSARGS=+NO_WAVES COCOTB_RANDOM_SEED=1796388754 \
    "VERILOG_SOURCES=$io_models $cells/${prefix}_udp.v $work/functional_stdcell.v $work/gate_level_netlist.v $PROTOEMU_ROOT/test/tb.v"
python -m cocotb_tools.check_results "$results"
