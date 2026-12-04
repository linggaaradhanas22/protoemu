# Adopted EVAL-051 timing evidence

Lingga approved this layout for G6 verification only. The RTL matches `c4779f43eb3854a76d77d2bbda67e3b7e4fcec2a`. The `src` tree is `0edc37dee54332e8216b4a8274e57bdb66776884`. The layout uses the [100 buffer swaps](../../../design/evals/EVAL-051/standard-top120-buf4.swaps), not the standard CHG-029 route or the EVAL-050 trial. Adoption did not reroute it.

The local archive is `runs/adopted/eval-051/`. `final/` contains the views from the LVS continuation. Its GDS matches the Magic DRC input. `strict-sta-final/` contains the views and metrics from `fetch-resize.Pl3oz4/period.XWwfZK/`. The ODB, DEF, both netlists and SPEF match across the two sets of views. `sta-reports/` contains the full per-corner reports, log, and step records. Their checkpoint paths refer to the original run.

```sh
sha256sum -c reports/harden/20261204_eval051/inputs.sha256
(cd runs/adopted/eval-051/final && sha256sum -c ../../../../reports/harden/20261204_eval051/layout.sha256)
```

## TEST-SYS-001

The saved [STA metrics](../../../design/evals/EVAL-051/candidate-metrics.json) come from LibreLane 3.1.0.dev4. [EVAL-051](../../../design/evals/EVAL-051-extracted-rc-buffer-sweep.md#routed-result) records the `CLOCK_PERIOD=16.6666` override. Each `clock.rpt` shows `clk` at **16.666599 ns**, below `50/3 ns`. The archived route SDC still uses `16.667 ns`. It is not the effective constraint from the STA override.

| Corner | Worst setup (ns) | Worst hold (ns) | Setup / hold violations |
|---|---:|---:|---:|
| Fast | +9.719321 | +0.102037 | 0 / 0 |
| Typical | +6.149223 | +0.280328 | 0 / 0 |
| Slow | +0.138058 | +0.596957 | 0 / 0 |

`check_setup` produced no diagnostics at any corner. This directory records each final `check_setup` section and the clock reports with trailing whitespace removed. The die measures `1724.16 × 710.64 µm` (8×4 tiles).

```sh
bash scripts/sim.sh SIM=icarus COCOTB_TEST_MODULES=test_system_timing \
  COCOTB_TEST_FILTER=test_routed_timing COCOTB_PLUSARGS=+NO_WAVES \
  COCOTB_RESULTS_FILE=sim_build/eval051-timing/results.xml SIM_BUILD=sim_build/eval051-timing
```

The canonical test passed with Icarus 12.0 and cocotb 2.0.1. It checks the fixed evidence files and source hashes instead of taking the newest hardening report. The test rejected a changed source file, a `16.667 ns` period and an added `check_setup` diagnostic in isolated negative checks. The old timing failure reports remain in `runs/adopted/eval-051/baseline-timing-xml/`, outside the trace checker's current-result search.

## Regression evidence

The short canonical rerun passed all 28 selected checks in 832 s, including both integration tests, capture ownership, and routed timing. Icarus reported no failures or skips among the selected checks. The XML contains two filtered entries for the long tests. The exit status, log and XML are in `runs/adopted/eval-051/canonical-rtl-short/`.

```sh
bash scripts/sim.sh SIM=icarus \
  "COCOTB_TEST_FILTER='^(?!.*\.(test_uart_rx_tolerance|test_rc5_benchmark)\Z)'" \
  COCOTB_RESULTS_FILE=results.xml SIM_BUILD=sim_build/eval051-rtl \
  COCOTB_PLUSARGS=+NO_WAVES COCOTB_RANDOM_SEED=1796371395
```

The Verilator UART RX tolerance and RC5 wrap passes from EVAL-052 apply to the identical RTL. Both tests, their models and software, and the preprocessed Verilog bench match the adopted sources. The RC5 helper differs only in an optional `frozen_project` branch. That instance was absent in both runs. The original XML and logs are in `runs/adopted/eval-051/rtl-uart.L4YkVj/` and `runs/adopted/eval-051/rtl-rc5.83J6ot/`.

The three XML files account for 30 distinct passing checks. The regression combines fresh canonical results with the two preserved Verilator results. It is not a final-netlist acceptance run.

`python3 scripts/check_trace.py --gate G6` returned `GATE G6: MET` with zero errors. The two existing warnings concern historical links to the replaced DEC-002. No G6 approval or tag was recorded.

[EVAL-052](../../../design/evals/EVAL-052-chg029-candidate-verification.md) records the physical checks and the separate gate-level results. The four-state pad failure, electrical violations and TEST-ACC-014 remain open. Passing timing is not sign-off.
