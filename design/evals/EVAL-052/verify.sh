#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

mode=${1:?pass a physical, rtl, or gate verification mode}
reference=$(realpath "${2:?pass the standard CHG-029 run directory}")
period=$(realpath "${3:?pass the EVAL-051 period recheck directory}")
cmp design/evals/EVAL-051/candidate-metrics.json "$period/final/metrics.json"
checkpoint="$period/01-openroad-stapostpnr/state_out.json"
design=$(cd "$reference/../.." && pwd)
pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$reference/resolved.json")
trial=$(mktemp -d "$(dirname "$period")/$mode.XXXXXX")
echo "Candidate $mode verification: $trial"

case "$mode" in
physical|magic-drc|netgen-lvs)
    limit=40m
    flow_steps=(--from Magic.StreamOut --to Checker.MaxCapViolations)
    if [[ $mode != physical ]]; then
        checkpoint=$(realpath "${4:?pass the completed stream-out checkpoint state JSON}")
        case "$checkpoint" in
            "$(dirname "$period")"/physical.*/05-odb-checkdesignantennaproperties/state_out.json) ;;
            *) echo "Expected this candidate's post-stream-out checkpoint" >&2; exit 2 ;;
        esac
        limit=90m
        case "$mode" in
            magic-drc) flow_steps=(--from Magic.DRC --to Checker.MagicDRC) ;;
            netgen-lvs) flow_steps=(--from Magic.SpiceExtraction --to Checker.LVS) ;;
        esac
        python3 - "$checkpoint" "$period/01-openroad-stapostpnr/state_out.json" <<'PY'
import json
import sys
from pathlib import Path

state, timed = [json.loads(Path(path).read_text()) for path in sys.argv[1:]]
for view in ('odb', 'nl', 'pnl', 'def', 'spef'):
    if state.get(view) != timed.get(view) or not timed.get(view):
        raise SystemExit(f"Stream-out checkpoint does not match the timing candidate: {view}")
PY
    fi
    name="protoemu-${trial##*.}-verify"
    trap 'docker stop --timeout 5 "$name" >/dev/null 2>&1 || true' EXIT
    status=0
    timeout --kill-after=15s "$limit" docker run --rm --name "$name" --network none \
        --user "$(id -u):$(id -g)" --env HOME=/tmp \
        --volume "$design:$design:ro" --volume "$pdk_root:$pdk_root:ro" \
        --volume "$(dirname "$period"):$(dirname "$period"):ro" \
        --volume "$trial:$trial" --workdir "$trial" \
        "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
        --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
        --run-tag chg029-signoff --force-run-dir "$trial" --with-initial-state "$checkpoint" \
        "${flow_steps[@]}" \
        -c CLOCK_PERIOD=16.6666 "$design/src/config_merged.json" > "$trial/console.log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$trial/exit-status"
    tail -25 "$trial/console.log"
    exit "$status"
    ;;
rtl|rtl-short|rtl-rc5|rtl-uart|rtl-trace|gates|gates-pins|baseline-pins|baseline-trace|binary-pins)
    git archive c4779f4 src sw models test scripts info.yaml | tar -xC "$trial"
    git archive cb6324c test/test_system_timing.py | tar -xC "$trial"
    mkdir -p "$trial/reports/harden/20261204_candidate"
    cp "$period/final/metrics.json" "$trial/reports/harden/20261204_candidate/metrics.json"
    sha256sum "$period/final/metrics.json" > "$trial/inputs.sha256"
    status=0
    if [[ $mode == rtl* ]]; then
        limit=35m
        case "$mode" in
            rtl) sim_args=(SIM=icarus "COCOTB_TEST_FILTER='^(?!.*test_uart_rx_tolerance)'") ;;
            rtl-short) sim_args=(SIM=icarus "COCOTB_TEST_FILTER='^(?!.*\.(test_uart_rx_tolerance|test_rc5_benchmark)\Z)'") ;;
            rtl-rc5)
                sim_args=(SIM=verilator COCOTB_TEST_FILTER=test_rc5_benchmark)
                limit=60m
                ;;
            rtl-uart) sim_args=(SIM=verilator COCOTB_TEST_FILTER=test_uart_rx_tolerance) ;;
            rtl-trace)
                cp design/evals/EVAL-052/rtl_capture_trace.v "$trial/test/rtl_capture_trace.v"
                sim_args=(SIM=icarus COCOTB_TEST_FILTER=test_external_pin_interface
                    COCOTB_RANDOM_SEED=1796368754 FST=)
                sim_args+=("CUSTOM_COMPILE_DEPS=$trial/test/rtl_capture_trace.v"
                    "COMPILE_ARGS+=-srtl_capture_trace $trial/test/rtl_capture_trace.v")
                ;;
        esac
        timeout --kill-after=15s "$limit" bash "$trial/scripts/sim.sh" "${sim_args[@]}" COCOTB_PLUSARGS=+NO_WAVES \
            > "$trial/console.log" 2>&1 || status=$?
    elif [[ $mode == binary-pins ]]; then
        netlist=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["nl"])' "$checkpoint")
        liberty=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["CELL_LIBS"]["*_typ_1p20V_25C"][0])' "$reference/resolved.json")
        sha256sum "$netlist" "$liberty" >> "$trial/inputs.sha256"
        python3 design/evals/EVAL-052/liberty_sim.py "$netlist" "$liberty" "$trial/test/liberty_cells.v" > "$trial/liberty.log" 2>&1
        for seed in 17 109 271; do
            timeout --kill-after=15s 35m bash -c '
                set -e
                cd "$1/test"
                export PYTHONPATH="$1${PYTHONPATH:+:$PYTHONPATH}"
                libdir=$(cocotb-config --lib-dir)
                make SIM=verilator GATES=yes COCOTB_TEST_MODULES=test_system_pins \
                    COCOTB_TEST_FILTER=test_external_pin_interface \
                    "VERILOG_SOURCES=$1/test/liberty_cells.v $2 $1/test/tb.v" \
                    "COMPILE_ARGS=--timing -DGL_TEST --x-initial unique --timescale 1ns/1ps --vpi --public-flat-rw --prefix Vtop -o Vtop -LDFLAGS \"-Wl,-rpath,$libdir -L$libdir -lcocotbvpi_verilator\" -Wno-TIMESCALEMOD -Wno-PINMISSING" \
                    BUILD_ARGS=-j4 \
                    SIM_BUILD=sim_build/gl-binary "COCOTB_RESULTS_FILE=results-binary-$3.xml" \
                    "COCOTB_PLUSARGS=+NO_WAVES +verilator+rand+reset+2 +verilator+seed+$3" \
                    COCOTB_RANDOM_SEED=1796368754
            ' _ "$trial" "$netlist" "$seed" > "$trial/seed-$seed.log" 2>&1 || status=$?
            tail -18 "$trial/seed-$seed.log"
            if ((status)); then break; fi
        done > "$trial/console.log" 2>&1
    else
        netlist=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["nl"])' "$checkpoint")
        if [[ $mode == baseline-* ]]; then
            cmp design/evals/EVAL-047/candidate-metrics.json "$reference/final/metrics.json"
            netlists=("$reference"/final/nl/*.nl.v)
            test "${#netlists[@]}" -eq 1 && test -f "${netlists[0]}"
            netlist=${netlists[0]}
        fi
        sha256sum "$netlist" >> "$trial/inputs.sha256"
        cp "$netlist" "$trial/test/gate_level_netlist.v"
        prefix=${PDK#ihp-}
        io_models="$pdk_root/$PDK/libs.ref/${prefix}_io/verilog/${prefix}_io.v"
        cells="$pdk_root/$PDK/libs.ref/${prefix}_stdcell/verilog"
        sha256sum "$io_models" "$cells/${prefix}_udp.v" "$cells/${prefix}_stdcell.v" >> "$trial/inputs.sha256"
        python3 design/evals/EVAL-052/functional_models.py "$cells/${prefix}_stdcell.v" "$netlist" \
            "$trial/test/functional_stdcell.v" > "$trial/model-bindings.txt"
        modules=test,test_system_pins,test_system_uart,test_system_spi,test_system_i2c,test_system_flex,test_system_toolchain,test_system_ps2
        filter='test_pin_load_run_smoke|test_external_pin_interface|test_uart_tx_framing|test_spi_mode_matrix|test_i2c_.*|test_.*_benchmark|test_baseline_examples_from_source|test_post_freeze_protocol'
        if [[ $mode != gates ]]; then
            modules=test_system_pins
            filter=test_external_pin_interface
        fi
        bench="$trial/test/tb.v"
        gate_args=(COCOTB_PLUSARGS=+NO_WAVES)
        if [[ $mode == baseline-trace ]]; then
            bench="$trial/test/trace_tb.v"
            python3 - "$trial/test/tb.v" "$bench" <<'PY'
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text()
assert source.rstrip().endswith('endmodule')
start = source.rindex('endmodule')
Path(sys.argv[2]).write_text(source[:start] + '''
  initial begin
    #641000;
    $dumpfile("pad-window.vcd");
    $dumpvars(1, tb, tb.user_project);
  end
''' + source[start:])
PY
            gate_args+=(FST= COCOTB_RANDOM_SEED=1796368754)
        fi
        PDK_ROOT="$pdk_root" PYTHONPATH="$trial${PYTHONPATH:+:$PYTHONPATH}" \
            timeout --kill-after=15s 35m bash "$trial/scripts/gl_sim.sh" "COCOTB_TEST_MODULES=$modules" \
            "COCOTB_TEST_FILTER='$filter'" "${gate_args[@]}" \
            "VERILOG_SOURCES=$io_models $cells/${prefix}_udp.v $trial/test/functional_stdcell.v $trial/test/gate_level_netlist.v $bench" \
            > "$trial/console.log" 2>&1 || status=$?
    fi
    printf '%s\n' "$status" > "$trial/exit-status"
    tail -40 "$trial/console.log"
    exit "$status"
    ;;
*) echo "Unknown verification mode: $mode" >&2; exit 2 ;;
esac
