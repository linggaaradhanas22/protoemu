# EVAL-029 — Identify the sources of the slow-corner failures
- Status: done
- Traces to: SPEC-PHY-001, BLK-HOST, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Compares: Host control, timed-I/O and reset paths from the final EVAL-028 run
- Model: Archived 60 MHz LibreLane run, CHG-017 follow-up RTL (`1ad975f`)

## Method

Match the local run's `final/metrics.json` to the [archived metrics](../../reports/harden/20261124_1106/metrics.json) byte for byte. Map the start and end flop instances in each timing report to the signals connected to their Q pins in the routed netlist. Count reported paths, not unique endpoints. See the [raw summary](EVAL-029/path-counts.txt). No new place-and-route run was made.

```sh
run="$HOME/protoemu-build/runs/wokwi"
cmp reports/harden/20261124_1106/metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py \
  "$run/55-openroad-stapostpnr/nom_slow_1p08V_125C/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py \
  "$run/55-openroad-stapostpnr/nom_fast_1p32V_m40C/min.rpt" "$run"/final/nl/*.nl.v
```

## Results

| Start → end block | Reported setup violations | Worst slack (ns) | Worst start → end signal |
|---|---:|---:|---|
| Host → core | 451 | −4.785776 | `host.enabled` → `core.regs[0][7]` |
| Drive → capture | 38 | −3.984683 | `drive.due_at[2][21]` → `capture.slot[0].deadline[15]` |
| Host → capture | 51 | −3.798936 | `host.enabled` → `capture.result_stamp[0][15]` |
| Host → drive | 181 | −3.745964 | `host.enabled` → `drive.due_at[3][0]` |
| Host → host | 257 | −3.501611 | `host.enabled` → `host.payload.context_fifo[1].eg_tail[2]` |
| Drive → core | 22 | −3.431099 | `drive.due_at[2][21]` → `core.wait_target[0][7]` |

The worst path starts at the synchronized select signal (`host.enabled`), not an ALU operand. The loader uses that signal directly for local enables and to derive `flush`/`safe` for other blocks. The worst trace runs through a long chain of fanout buffers before reaching core logic. The endpoint alone does not establish that arithmetic is the cause. Of the 1,000 reported failing data paths, 940 are host-origin and 489 are host-origin paths that end outside the core. The report is capped; the flow metrics count 1,167 violating setup endpoints at this corner.

The 996 slow-corner asynchronous paths in `max.rpt` are recovery checks. **None fail**; worst slack is +9.540565 ns. The 996 fast-corner asynchronous checks in `min.rpt` are also passing, worst +3.162732 ns. These are the checks in the reports, not a claim about external reset timing on the board.

## Recommendation

Measure a same-edge control-distribution fix before adding an execute cycle. Isolate the local and cross-block loads on the host enable and flush cone without adding delay in clock cycles to the `STOP`, deselect or fault safe edges. Keep the clock target, tile size, and frozen encoding unchanged. Reroute and check what remains, including the separate drive-to-capture and drive-to-core paths. No timing gain has been measured for a candidate yet.
