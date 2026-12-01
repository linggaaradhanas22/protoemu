# EVAL-033 — Drive deadline lookahead trial
- Status: done
- Traces to: BLK-DRIVE, BLK-CORE, BLK-TIMER, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-020 candidate `7a44efc` versus CHG-019 `52fd92d` and frozen `1ad975f`
- Model: RTL simulation, formal reset proof, and LibreLane hardening at 16.667 ns on the IHP 8×4 template

## Candidate

Each drive slot stores the deadline match for the next cycle. The held and incoming deadlines are compared in parallel. Allocation chooses which match to store. Live state and flush still control credit and pad retirement on their original edges. No port, clock constraint, or production RTL on `main` changed.

## Reproduce

Use the `experiment/chg020` worktree at `7a44efc`:

```sh
# In the candidate worktree:
bash scripts/lint.sh
bash scripts/sim.sh COCOTB_TEST_MODULES=test_timed_drive SIM_BUILD=sim_build/chg020-unit \
  COCOTB_RESULTS_FILE=sim_build/chg020-unit/results.xml COCOTB_PLUSARGS=+NO_WAVES

# In the main worktree:
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg020
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg020
bash design/evals/EVAL-031/harden.sh 7a44efc chg020
```

## Functional results

Lint and TEST-UNIT-003 passed. The added case fills all four slots, retires two disjoint updates on cycle `0xFFFFFF`, and accepts a replacement into a retiring slot on that same edge. The old updates merge into mask `0x21` on `0xFFFFFF`. The replacement drives mask `0x08` on `0x000000`, one cycle after admission. The unit test also passed its existing reject, flush, fault, and seeded randomized cases.

The candidate reset proof passed. Boolector passed the base case and temporal induction in 165 s. The run used a 600 s timeout at the existing proof depth. The proof compares live drive slots, including their new match bits, and checks reset independence for the candidate only. Its `PASS` record is in the candidate worktree at `test/sim_build/formal/chg019.9z8zAM/proof/status`.

All 16 selected cocotb tests passed on `7a44efc` with seed `1795793627`. The side-by-side top-level simulation found no pin mismatch against `1ad975f`, including the 11 contention scenarios. The selected suite also covered stop, reset, deselect, fault, reload, SPI, I2C, PS/2, and the core, capture, and drive unit tests. GNU Make warned about file timestamps; Icarus compiled the sources and cocotb reported zero failures and zero skips. Results are in the candidate worktree at `test/sim_build/chg019-compare-7a44efc777de/results.xml`.

## Routed results

LibreLane saved final views in `$HOME/protoemu-chg020.j2ZdPJ/runs/chg020`. It exited 1 because slow-corner setup failed. The IHP 8×4 die area is unchanged at about 1.225 mm². See the [raw metrics](EVAL-033/candidate-metrics.json).

Each cell lists setup slack / hold slack in ns, then setup / hold violating endpoint counts.

| Corner | Frozen `1ad975f` | CHG-019 | CHG-020 |
|---|---:|---:|---:|
| Fast, 1.32 V, −40 °C | +7.673 / +0.105 (0 / 0) | +8.396 / +0.101 (0 / 0) | +8.354 / +0.107 (0 / 0) |
| Typical, 1.20 V, 25 °C | +3.052 / +0.284 (0 / 0) | +4.147 / +0.283 (0 / 0) | +4.088 / +0.285 (0 / 0) |
| Slow, 1.08 V, 125 °C | −4.786 / +0.603 (1,167 / 0) | −3.072 / +0.605 (1,116 / 0) | −3.178 / +0.603 (1,115 / 0) |

Slow-corner worst setup improved by 1.608 ns versus frozen RTL but regressed by 0.106 ns versus CHG-019. Compared with CHG-019, total negative slack improved from −2,355.893 ns to −2,163.239 ns, with one fewer violating endpoint. The candidate still fails 60 MHz.

Routing DRC, Magic DRC, LVS, and antenna checks passed. The flow skipped KLayout DRC. Slow-corner maximum slew violations rose from 2 to 12 versus CHG-019. Maximum capacitance violations fell but remain at all three corners: 37 fast, 30 typical, and 27 slow.

## Slow-corner path attribution

The worst path runs from shared timer bit 8 (netlist alias `capture.cycle[8]`) to `core.regs[10][0]` at −3.177846 ns. All 1,000 failing paths in the capped report launch from the shared timer. The old drive-slot equality no longer dominates this sample. Two core wait-target comparison cones account for the entire sample: 769 paths through `_34458_/Y` for context 0 and 231 through `_34704_/X` for context 1. Both feed the issue logic and reach endpoints outside the core. These path counts are not unique endpoint counts. See the [path summary](EVAL-033/path-counts.txt).

Targeted OpenROAD checks reproduced the run's worst setup slack. All four `deadline_match` flops fail setup in both directions at the slow corner. The worst path into a match flop is −1.890403 ns, from the timer through context 0's wait comparison and the slot allocation select, not through the incoming match data input. The worst path out of a match flop is −1.405887 ns, from `deadline_match[3]` to `core.regs[10][0]`. Neither is the global worst path. See the [targeted STA](EVAL-033/match-sta.txt).

The slow-corner asynchronous paths in `max.rpt` and `min.rpt` show no failures. The worst reported recovery slack is +9.526960 ns and the worst reported removal slack is +3.639703 ns. This does not resolve the separate baseline formal proof timeout in TEST-SYS-002.

## Reproduce the timing analysis

```sh
run="$HOME/protoemu-chg020.j2ZdPJ/runs/chg020"
eval=design/evals/EVAL-033
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py reports/harden/20261124_1106/metrics.json "$eval/candidate-metrics.json"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-031/candidate-metrics.json "$eval/candidate-metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
awk '/^Startpoint: / { a=b=0 }
     /_34458_\/Y/ { a=1 }
     /_34704_\/X/ { b=1 }
     /slack \(VIOLATED\)/ { counts[a,b]++ }
     END { print "context 0 only:", counts[1,0]+0, "context 1 only:", counts[0,1]+0,
                 "both:", counts[1,1]+0, "neither:", counts[0,0]+0 }' "$slow/max.rpt"

pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$run/resolved.json")
docker run --rm --network none -v "$run:/run:ro" -v "$pdk_root/ihp-sg13cmos5l:/pdk:ro" \
  -v "$PWD/$eval:/eval:ro" --entrypoint openroad ghcr.io/librelane/librelane:3.1.0.dev4 \
  -no_init -exit /eval/check_match_sta.tcl
```

## Recommendation

Keep CHG-020 unmerged and defer a general execute pipeline (TASK-092). Ask Lingga to approve an isolated model of next-cycle `pending_future` and `guard_hit` for each core context. Use the wait target that becomes current on that edge. Keep live credit and ready inputs in the same-cycle scheduler. Check new wait targets, wrap, exact guard and expiry edges, same-edge retry, and `STOP`, deselect, and fault before proposing RTL. If the model preserves those edges, route a prototype against CHG-020 to isolate the effect. Require improvement over CHG-019 as well, including the paths into and out of the match flops. Neither trial changes sign-off on `main`.
