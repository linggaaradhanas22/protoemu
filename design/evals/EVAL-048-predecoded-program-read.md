# EVAL-048 — Predecode the program-store read address
- Status: done
- Traces to: BLK-PROGRAM, BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-030 `6c02296` RTL versus CHG-029 `c4779f4`
- Model: Icarus Verilog simulation, Boolector, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-029's worst path starts at `host.enabled`, crosses arbitration, and reaches the program-read mux through PC bit 0. Test a two-stage read with a shared one-hot decode for the low four PC bits and another for the high three bits. Keep the write port and registered fetch response unchanged, including the last instruction held on idle or fault. Compare fetch and execute slack, area, and electrical limits.

```sh
candidate=$(git worktree list --porcelain | awk '
    /^worktree / { path=substr($0, 10) }
    $0 == "branch refs/heads/experiment/chg030" { print path }')
test -n "$candidate"
(cd "$candidate" && bash scripts/lint.sh && bash scripts/formal_reset.sh store)
bash design/evals/EVAL-031/compare_rtl.sh "$candidate" \
  COCOTB_TEST_MODULES=test_blocks,test_issue_core,test_contention,test_integration,test_system_ps2
CONVERGENCE_TIMEOUT=180 bash design/evals/EVAL-031/prove_reset.sh "$candidate"
```

Lint and the standalone store freshness proof passed. Boolector proved freshness in 6 s. The candidate worktree is at `b68c1a7`, which adds only the previously checked store proof harness correction to `6c02296`.

All six focused simulations passed, including program-store visibility at all 128 addresses and the PS/2 receiver (TEST-SYS-012). All 11 contention scenarios matched the frozen pins. The candidate worktree records the simulation results in `test/sim_build/chg019-compare-b68c1a7ffa7e/results.xml` (seed `1795873740`).

The first convergence job hit its 30 s limit while Yosys was building the AIG, before ABC ran. The retry changed only that limit to 180 s. ABC passed the convergence check in 87 s, and Boolector passed the composed reset proof in 136 s elapsed. Both results are under `test/sim_build/formal/chg019.QOtR8R/` in the candidate worktree. These checks establish reset independence, not equivalence to frozen RTL.

## Incomplete routing run

| Global routing metric | CHG-029 | CHG-030 |
|---|---:|---:|
| Track usage | 39.38% | 52.60% |
| Total overflow (track demand above capacity) | 0 | 601 |
| Reported wire length | 2,565,424 µm | 3,440,138 µm |

CHG-029 finished detailed routing in 21 min 21 s with zero violations. CHG-030 started with 42,698 violations and still had 99 after iteration 52, mostly Metal2 shorts and spacing violations. Iteration 51 took 48 min 19 s and fixed none. Peak router memory in the saved log was 3,406.52 MB, below CHG-029's logged peak of 3,684.57 MB. This does not measure total host memory pressure.

CHG-030's log last changed at 01:40:54 local on November 29, 2026. Docker Desktop's backend exited at 05:35:34, and Windows logged sleep at 05:35:42. These events occurred hours after the last router output. The logs do not show exactly when or why OpenROAD stopped. The detailed-routing step has no `state_out.json`, and no extracted timing was produced. The reports show a routing bottleneck, not a 60 MHz result.

The source logs are in `runs/chg030/archive/protoemu-chg030.fyPLpJ/runs/chg030` and `$HOME/protoemu-chg029.gt9ZO0/runs/chg029`, under `39-openroad-globalrouting/` and `44-openroad-detailedrouting/`.

## Bounded global-routing probe

The `experiment/chg030` worktree is at `runs/worktrees/protoemu-chg030` inside the project, at `b68c1a7`. The move preserved the simulation and proof results. New probe runs write to `runs/chg030/`. The original runs are in `runs/chg030/archive/`. The probe mounts archived inputs at their original paths inside Docker because the saved checkpoints contain absolute paths.

```sh
archive=runs/chg030/archive
bash design/evals/EVAL-048/probe_route.sh "$archive/protoemu-chg030.fyPLpJ/runs/chg030"
```

The probe reuses the original pre-global-route checkpoint. It changes only the global router's track reservation from 30% to the suggested 12% and stops after global routing, with a 25 minute limit. Zero overflow with this setting would not establish detailed routability or timing.

| CHG-030 global routing metric | 30% reservation | 12% reservation |
|---|---:|---:|
| Available track resource | 681,091 | 875,377 |
| Track demand | 358,261 | 328,646 |
| Total track overflow | 601 | 0 |
| Reported wire length | 3,440,138 µm | 3,043,836 µm |
| OpenROAD global-routing time | 14 min 2 s | 8 s |

The successful checkpoint and [global-routing report](EVAL-048/global-routing-12pct.txt) are in `runs/chg030/archive/protoemu-chg030-congestion.5VNQWg/run/01-openroad-globalrouting/`. The router had more tracks available in its model and used fewer. The continuation requires a zero-overflow report before it starts. It uses the same reservation through antenna repair, detailed routing, and extracted STA, with a 35 minute limit. The target clock and routing layers are unchanged.

```sh
bash design/evals/EVAL-048/probe_route.sh "$archive/protoemu-chg030.fyPLpJ/runs/chg030" \
  "$archive/protoemu-chg030-congestion.5VNQWg/run"
```

The timeout stopped the continuation before detailed routing finished (exit 137 after the kill grace period). The last saved progress line was at 90% of the first optimization iteration, reporting 32,690 violations so far, not a final count. The log did not advance for about 24 minutes before the timeout. OpenROAD was still consuming CPU when sampled during that interval. There is no completed detailed-route checkpoint or extracted timing. Logs are under `runs/chg030/archive/protoemu-chg030-congestion.m71Q1B/`, including `console.log` and `run/05-openroad-detailedrouting/openroad-detailedrouting.log`.

Zero global-route overflow did not make this version finish detailed routing within the time limit. Do not adopt CHG-030 based on this evidence. Keep CHG-029 as the best measured baseline.

## Run without a wall-clock limit

Lingga asked for a completed result on this change. The new run starts from the same zero-overflow checkpoint with the same RTL, 12% track reservation, footprint, and 16.667 ns clock. Detailed routing starts again from its input; the timed-out run did not save a partial-route checkpoint.

```sh
archive=runs/chg030/archive
bash design/evals/EVAL-048/probe_route.sh "$archive/protoemu-chg030.fyPLpJ/runs/chg030" \
  "$archive/protoemu-chg030-congestion.5VNQWg/run" --unlimited
```

The live run is at `runs/chg030/sta.Xu8Cbk/`. `console.log` records flow output. `exit-status` is written when the runner exits. If the flow reaches extracted STA, compare setup slack, hold slack, failing endpoints, and routing violations with CHG-029. The runs use different track reservations, so the comparison does not isolate the RTL effect.

## Placement trial to relieve detailed-routing congestion

The unlimited run's last completed pass, iteration 56, reported 204 violations: 165 on Metal2, 19 on Metal3, and 20 on Metal4. Of these, 165 were shorts and 39 were spacing violations. At the 17:27 local check, the run was still active. Its last progress line was at 15:43, 70% through iteration 57. The original detailed router still has an internal end setting of 64 iterations even without a wall-clock limit. This is a detailed-routing bottleneck. Zero global overflow does not check exact tracks, spacing, or pin access. The reports do not yet identify which nets or regions dominate the persistent violations.

Start from the same saved input to global placement. Set the placement density target to 55% instead of 60% to give local wiring more room. Keep the same RTL, 16.667 ns clock, Metal4 routing limit, footprint, and 12% track reservation. The trial stops at global routing for comparison before attempting detailed routing. It does not interrupt `sta.Xu8Cbk`.

```sh
archive=runs/chg030/archive
bash design/evals/EVAL-048/probe_route.sh "$archive/protoemu-chg030.fyPLpJ/runs/chg030" --spread
```

The placement trial at `runs/chg030/spread.DbUcMg/` completed global routing and saved its checkpoint and final views. The wrapper returned 127 (`tate: command not found`) after LibreLane logged `Flow complete`. The wrapper was edited while it was running, which likely caused the shell error. The saved checkpoint was accepted by LibreLane on the next run.

| Global routing at 12% track reservation | 60% placement target | 55% placement target |
|---|---:|---:|
| Track overflow | 0 | 0 |
| Track demand | 328,646 | 326,403 |
| Reported wire length | 3,043,836 µm | 3,023,438 µm |
| Routed nets | 43,185 | 43,202 |

The new placement reduced global-route wire length by about 0.7%. That does not establish better detailed routing. The continuation is running at `runs/chg030/sta.prwf7J/` without a wall-clock limit. Its resolved configuration confirms the 55% density target, 12% track reservation, 16.667 ns clock, and a violation report every five detailed-routing iterations. The 60% run was left active.

```sh
bash design/evals/EVAL-048/probe_route.sh "$archive/protoemu-chg030.fyPLpJ/runs/chg030" \
  runs/chg030/spread.DbUcMg/run --unlimited
```

## Both runs stopped on December 2

Lingga asked to stop both jobs. Neither reached extracted STA. The 60% run ended its initial detailed route at iteration 64 with 191 violations, then entered antenna repair and rerouted. The last completed pass of that reroute had 5,231 violations. The 55% run had 1,055 violations after iteration 51 and was stopped during iteration 52. Both run directories and logs remain under `runs/chg030/`. No jobs were restarted.

## Slow-corner checkpoint comparison

```sh
bash design/evals/EVAL-048/compare_checkpoints.sh
```

The probe opened the saved post-global-route databases for CHG-029 `c4779f4` and the two CHG-030 `6c02296` placements. It used OpenROAD `dcf36133a369abc8f3c5e5738cd4d82e4903c0e0` from LibreLane `3.1.0.dev4`, the IHP `nom_slow_1p08V_125C` libraries, identical saved SDCs with a propagated 16.667 ns clock, and global-route parasitic estimates with Metal2–Metal4 tech LEF RC. The probe ran no router or extraction. CHG-029 used 30% track reservation; the CHG-030 checkpoints used 12%. This ranks the saved implementations, not the RTL change in isolation.

| Checkpoint | Worst setup (ns) | Worst host-to-fetch setup (ns) | Worst hold (ns) | Worst setup path |
|---|---:|---:|---:|---|
| CHG-029 standard | +1.619208 | +2.991381 | +0.610463 | `core.fetch_instruction[0]` to `capture.slot[0].deadline[16]` |
| CHG-030, 60% | +1.324246 | +1.602798 | +0.591196 | `host.stop_pending` to `core.fetch_instruction[10]` |
| CHG-030, 55% | +1.792815 | +2.145521 | +0.587299 | `host.stop_pending` to `core.fetch_instruction[10]` |

The targeted comparison checks `host.enabled` to all 19 surviving fetch instruction registers. Its worst endpoint is bit 23 for CHG-029 and bit 10 for both CHG-030 checkpoints. Estimated setup total negative slack was zero in all three. OpenSTA reported 248, 254, and 267 unannotated drivers, respectively, and no partially annotated drivers. See the [saved metrics](EVAL-048/checkpoint-timing.json). The full reports and logs are under `runs/chg030/sta-compare-029.823v5tcj/`, `runs/chg030/sta-compare-030-60.0nkxcc7n/`, and `runs/chg030/sta-compare-030-55.gxbkzost/`.

Both CHG-030 placements made the targeted path worse by 1.389 ns and 0.846 ns, respectively. The 55% placement gained only 0.174 ns in worst overall estimated setup. CHG-029's own estimate is +1.619 ns, but its extracted slow-corner setup is −1.650 ns. The positive estimates do not establish 60 MHz. Keep standard CHG-029 as the measured baseline and leave both CHG-030 routes stopped.
