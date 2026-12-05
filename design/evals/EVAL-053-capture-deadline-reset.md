# EVAL-053 — Trial reset on the capture deadline registers
- Status: running
- Traces to: BLK-CAPTURE, SPEC-PIN-001, SPEC-PIN-002, SPEC-PIN-003, SPEC-PHY-001
- Compares: exact G6 netlist and a new CHG-031 synthesis
- Model: LibreLane, Icarus four-state functional models, and the unchanged pad regression

The two 24-bit deadline registers start with known data in CHG-031. A new arm still takes priority over an expiry reload. Do not change the netlist stimulus or mask unknown output enables. A synthesis-only result can guide placement and routing. It is not an acceptance result.

```sh
bash design/evals/EVAL-053/synth_trial.sh runs/worktrees/protoemu-chg031 \
  "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
bash design/evals/EVAL-053/gate_pins.sh g6-verified \
  "$BUILD_DIR/chg031/synth.UyiwgK/run" "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
```

The trial synthesis (`synth.UyiwgK`) passed lint and Yosys checks with no unmapped cells. It reports 567,815.9508 µm² of instance area, down from the standard CHG-029 synthesis because the flow stops before physical cells are added. The four-state pad test on this netlist is in `gates-pins.RNSgZk`.

The unchanged four-state pad test **passed** on the trial netlist. It completed 8.72 ms of simulated time in 1680 s with Icarus 12.0, with no unknown pad values. The same test failed at 642.7 µs on the G6 netlist. This isolates the failure to the mapped cone fed by the old deadline bits. Routing this change still requires its own timing, electrical and physical checks.

## Electrical repair

The 51 max-capacitance offenders on the G6 layout are all `sg13cmos5l_buf_1` instances. All seven slow-corner max-slew violations are mux select pins on `net397`, which `fanout397/X` drives. The repair upsizes those 51 buffers to `sg13cmos5l_buf_2`, whose output max capacitance is 0.6 pF instead of 0.3 pF. It starts from the post-CTS `upsized.odb` of the G6 trial, legalizes, reruns global and detailed routing, and re-extracts.

```sh
bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg029/fetch-resize.Pl3oz4" design/evals/EVAL-053/electric.swaps
```

The first repair (`electrical.Ghi292`) applied all 51 swaps and legalized with a 44.3 µm total displacement. Detailed routing finished with zero DRC violations. The strict-period STA at 16.666599 ns passed with +0.126809 ns worst setup and +0.102667 ns worst hold, with zero setup or hold violations. Max slew fell from seven to zero. Max capacitance fell from 51 fast, 44 typical and 42 slow to 7, 6 and 4. The remaining offenders are seven `sg13cmos5l_buf_1` instances whose loads grew during rerouting; all seven exist in the post-CTS database. A second pass can upsize them.

The 344 max-fanout reports rose to 347. They are clock leaf nets driven by `sg13cmos5l_buf_8` with 14 to 19 sinks against a library limit of 8. The slow-corner clock-leaf slew and capacitance checks pass. Closing this item requires a different clock tree, not a buffer swap.

## Final acceptance harness

`test/test_gate_acceptance.py` builds the released images, loads each through the real host loader at 1 MHz, and checks the external pin traffic only. It runs the UART transmit, UART receive, SPI mode 0 and I2C Fast-mode combined cases, plus a power-up reset and a reset with a pad held at `DONE`. A first run failed before the program started because the START frame's deselect edge was missing. The corrected harness passed on RTL in 104 s (`runs/adopted/eval-051/acceptance-rtl/`). It is not final-netlist evidence.

```sh
bash scripts/sim.sh SIM=icarus COCOTB_TEST_MODULES=test_gate_acceptance \
  COCOTB_TEST_FILTER=test_final_gate_level_regression COCOTB_PLUSARGS=+NO_WAVES
```

## First routed trial

`chg031a` restarted the clock tree from scratch and stopped before the post-CTS resizer, then applied the 100 timing swaps. Setup passed at all corners, but hold failed at the fast corner at ?0.132138 ns with 4,055 violations and at typical at ?0.069661 ns with 17. The adopted EVAL-051 route reused the standard run's resized clock tree, so it did not show this. Max slew was two at slow; max capacitance was 46, 42 and 38. The strict-period recheck could not load its saved state because the hierarchical JSON view was gone.

A second trial (`chg031b`) runs the standard flow through global routing, so the post-CTS resizer sets hold before any swap. It then applies all 151 upsizes (100 timing, 51 electrical) and reroutes at 16.6666 ns.

## Routed trial

`chg031b` ran the standard flow through global routing, so the post-CTS resizer set hold, then applied 151 upsizes and rerouted at 16.6666 ns. It completed with zero setup and hold violations:

| Corner | Worst setup (ns) | Worst hold (ns) |
|---|---:|---:|
| Fast | +9.701085 | +0.102051 |
| Typical | +6.098360 | +0.280437 |
| Slow | +0.038089 | +0.598311 |

Max capacitance was 13 fast, 9 typical and 8 slow. Max slew was two at slow on the cone driven by `_37270_/Y` (`nor4_1`) into a flop data pin. Every cap offender was a `sg13cmos5l_buf_1`. A second repair pass upsizes those 13 buffers and the `nor4_1` driver, then reroutes. The 151-swap database is the input, so the timing and reset changes stay together.

```sh
RESIZE_SCRIPT=$PWD/design/evals/EVAL-053/resize_any.tcl \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/chg031b-planted" design/evals/EVAL-053/chg031-pass2.swaps
```

## Routed four-state result

The CHG-031 RTL revision `7dd55ca` was routed at 16.6666 ns through the standard post-CTS resizer. Only 129 of the 151 planned upsizes matched its netlist; the other 22 names moved when the reset logic shifted Yosys numbering. That route (`chg031c`) fails slow setup at ?0.729074 ns with 45 endpoints, so it is not a timing candidate yet.

The unchanged four-state pad test **passed** on the `chg031c` routed netlist. It completed 8.72 ms in 850.80 s with no unknown pad values (`gates-pins.3T4rv3`). The same test fails at 642.7 ?s on every routed netlist without the reset change. This closes the four-state item at the logic level; the timing route still needs its own closure.

A follow-up (`chg031d`) reruns global and detailed routing from the 129-swap database with `RUN_POST_GRT_RESIZER_TIMING=True` and `RUN_POST_GRT_DESIGN_REPAIR=True`, so the flow can recover the missing timing and electrical fixes with its own STA.

## Electrical convergence

The first repair pass cleared all slew violations and reduced cap violations from 51/44/42 to 7/6/4. A second pass cleared slew again but left 3/3/2 cap violations on one new buffer and regressed slow setup to ?0.133932 ns after upsizing `nor4_1` to `nor4_2`. That candidate is not usable. Each reroute inserts new small buffers, so a fixed list cannot converge alone. The post-GRT design repair and resizer are the intended fix for the next route.

## Screen on the CHG-031 route

The fixed-RC screen on the `chg031c` extracted database reproduced its ?0.729074 ns slow setup. Upsizing the 30 highest-ranked buffers recovered to ?0.068511 ns, but no variant reached zero. The worst path after screening runs through `hold10850`, a `dlygate4sd3_1` hold-fix delay on a data path. The same path is hold-critical at the fast corner, so removing the delay would trade a 0.589 ns setup gain for a hold failure. A setup-only buffer ECO cannot resolve it.

```sh
source scripts/env.sh
python3 design/evals/EVAL-053/screen.py \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/run/17-openroad-stapostpnr"
```

`chg031e` reruns the full flow with `PL_RESIZER_FIX_HOLD_FIRST=True` and a 0.15 ns setup margin, then applies the matching timing and electrical swaps and enables the post-GRT resizer and design repair. This gives the setup repair a chance to see the hold delays instead of adding them afterward.

## Hold-first trial

`chg031e` applied `PL_RESIZER_FIX_HOLD_FIRST=True`, a 0.15 ns setup margin, and the post-GRT resizer and design repair. The resolved configuration confirms the settings. Its extracted result is identical to `chg031d`: slow setup ?0.848907 ns with 36 endpoints, hold positive, two slow slew violations and 34 to 36 cap violations. The hold delay `hold10850` remains on the failing path. The flow's resizers do not remove it because the same path is hold-critical at the fast corner.

The CHG-031 route therefore needs the same kind of dedicated buffer ECO that closed the standard CHG-029 route (EVAL-051), with setup and hold scored together. The fixed-RC screen reached ?0.068511 ns, so the remaining gap is small but not reachable by setup-only buffer upsizes.

## Final acceptance on the G6 netlist

`bash design/evals/EVAL-053/acceptance.sh g6-verified runs/adopted/eval-051 "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"` reached 3.4636 ms and failed on an unknown pad value in the SPI case. This is consistent with the earlier pad failure, but this replay did not trace the failing cone. Run the acceptance test on the eventual submission netlist.

## Three-corner CHG-031 repair screen

Lingga approved a dedicated timing repair on CHG-031. Use `chg031c.bZgjv4`, the route that passed the four-state pad test. The earlier top-30 screen left a critical path at −0.068511 ns. Rank the data buffers on the residual paths and include the capacitance offenders. Keep all hold-delay cells unchanged. The three runs (`rc-screen.jf7y95a4`, `rc-screen.8vyayg37`, `rc-screen.5wiwzy_9`) used identical swap lists. Each reproduced baseline setup and hold.

```sh
source scripts/env.sh
base="$BUILD_DIR/chg031/chg031c.bZgjv4"
seed="$BUILD_DIR/chg029/rc-screen.ej0cwiem"
for corner in nom_fast_1p32V_m40C nom_typ_1p20V_25C nom_slow_1p08V_125C; do
  python3 design/evals/EVAL-053/screen.py "$base/run/17-openroad-stapostpnr" \
    --corner "$corner" --seed-swaps "$seed/top30-buf4.swaps" \
    --refine-report "$seed/top30-buf4.rpt" --margin 0.45 --cap-repair
done
```

The selected [89-buffer list](EVAL-053/refine24-buf2-cap.swaps) gave 0 ns setup TNS at each corner. The wires remain fixed during this screen.

| Corner | Baseline setup (ns) | Screened setup (ns) | Hold, unchanged (ns) |
|---|---:|---:|---:|
| Fast | +9.385017 | +9.883796 | +0.057641 |
| Typical | +5.642539 | +6.501072 | +0.260891 |
| Slow | −0.729074 | +0.660799 | +0.595413 |

```sh
bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$base" design/evals/EVAL-053/refine24-buf2-cap.swaps "$base/src/config_merged.json"
```

The routed trial `electrical.ARgGqC` uses the CHG-031 post-CTS database and configuration. The baseline fanout report has 334 clock-leaf entries and 16 other entries at each corner. Buffer upsizing does not by itself fix fanout.

Verilator lint and the focused Icarus checks passed on `7dd55ca`: capture ownership, external pins and paired reset. The results are in `runs/worktrees/protoemu-chg031/test/sim_build/chg031-focused/results.xml`. These are RTL checks.

The gate-level acceptance replay `acceptance.GqmWK4` passed all cases at 10.639233 ms, with exit status 0 and one pass in `test/results.xml`. It exercised UART TX and RX, SPI, I2C, reload, and reset. This pass applies only to the earlier `chg031c` route. Its logical netlist SHA-256 is `4d0be6293636110d300576c2ec98e187148a42ec4a9d89cdbaefd9fe71e0effa`. That route misses setup timing, and this result does not pass `TEST-ACC-014` on the submission netlist.

The [reset proof summary](EVAL-053/chg031-reset-proof.txt) records `prove_reset.sh` on `7dd55ca`. The program and payload lemmas, reset convergence, and the composed proof all passed. The composed base case and induction finished in 137 s. This proof covers RTL state independence, not the mapped pad trace.

## Extracted 89-buffer route

`electrical.ARgGqC/run` passed setup and hold after fresh extraction. The clock report shows a period of 16.666599 ns at every corner, below the 60 MHz limit of 50/3 ns. Each corner has zero setup and hold violations and no `check_setup` diagnostics.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +10.010799 | +0.081854 | 0 | 8 | 345 |
| Typical | +6.646303 | +0.277586 | 0 | 5 | 345 |
| Slow | +0.880881 | +0.593756 | 3 | 4 | 345 |

Routing DRC, antenna, and critical disconnected-pin checks each reported zero violations. The three slow slew violations are on `_13408_`, driven by `_44631_/Y`. In the fast report, 334 fanout violations are on clock leaves and 11 are on other nets. The fanout limit is eight loads. No electrical limit was waived.

The local archive is `runs/adopted/chg031-89buffer/`. It contains the final views and corner reports. Check the layout and netlist against [the SHA-256 manifest](EVAL-053/chg031-89buffer-layout.sha256) from the archive's `final/` directory. The 89-buffer swap list has SHA-256 `6344f8382d2c11923158abfa3474a3b24150679defbde8b7dc61ff9c1217a9b7`. The archive name does not imply sign-off or adoption for submission. This trial did not run Magic DRC, the illegal-overlap check, or Netgen LVS.

The initial four-state runs used the exact archived logical netlist, SHA-256 `c8b3f25062ab1c2d6a47b362db260b81f60e5ac52a50f64eacb63466997033d5`. The pad runner used `g6-verified` for its unchanged fixture and program inputs, not for its netlist. The acceptance runner used `7dd55ca` for the release corpus and copied the pin-only harness from the project.

| Check | Directory under `$BUILD_DIR/chg031` | Result |
|---|---|---|
| `TEST-SYS-014`, four-state pad | `gates-pins.5j794G` | Inconclusive: 35 min wall-clock timeout (124), no result XML or pad assertion |
| `TEST-SYS-014`, four-state pad retry | `gates-pins.Ob42X7` | Pass on `electrical.ARgGqC` only: 1 pass, 0 failures, 0 skips |
| `TEST-ACC-014`, pin-only acceptance | `acceptance.XSsDAu` | Pass on `electrical.ARgGqC` only: 1 pass, 0 failures, 0 skips |

The pad retry uses the same inputs and seed `1796368754`. The runner now defaults to a 120 min wall-clock limit, configurable through `GATE_PINS_TIMEOUT`. The simulator, test, binding generation, and pass criteria did not change.

The retry passed at 8.722300 ms simulated time. The runner recorded exit status 0 and one passing `test_external_pin_interface` in `test/results.xml`. The copied netlist matches both the acceptance test input and the archived logical netlist. The local archive at `runs/adopted/chg031-89buffer/pad/` contains the XML, log, input hashes, and model binding report. This is a four-state functional pass, not a timed gate simulation or evidence for a later netlist.

The acceptance replay used seed `1796388754`. UART TX and RX, SPI, I2C, load and reload, and both reset cases passed at 10.639233 ms simulated time. The runner recorded exit status 0 and one passing test in `test/results.xml`. The test netlist hash matches the archived 89-buffer layout manifest. The harness SHA-256 is `602bb379a7c03c2a3221f717af253524e8d66c9af4c4f1d0e50caff036943ae9`. The local archive at `runs/adopted/chg031-89buffer/acceptance/` contains the XML, log, input hashes, and model binding report. This evidence does not apply to the relay route or a later netlist.

```sh
source scripts/env.sh
r="$BUILD_DIR/chg031/electrical.ARgGqC/run"
ref="$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
bash design/evals/EVAL-053/gate_pins.sh g6-verified "$r" "$ref"
bash design/evals/EVAL-053/acceptance.sh 7dd55ca "$r" "$ref"
```

## Residual capacitance and slew repair

The follow-up uses the 89-buffer pre-route checkpoint. It upsizes the eight remaining capacitance offenders and inserts a `buf_4` between `_44631_/Y` and `_44632_/A`. The first two attempts stopped before producing an ECO database or starting routing.

| Trial | Stop reason in `console.log` |
|---|---|
| `electrical.yZJjqt` | `Relay connectivity does not match the intended serial buffer` |
| `electrical.RmLVNg` | `OpenROAD did not create eco_slew_relay` |

With Lingga's go-ahead, a probe on a copy of the checkpoint reproduced the lookup failure and found its cause. OpenROAD treats `-buffer_name` as a base name and adds a unique suffix. The probe (`relay-probe.7Koeno`) showed exactly one new instance, `eco_slew_relay10865`. Its input is on `_13408_` with `_44631_/Y`, and its output is on `eco_slew_relay_out10865` with `_44632_/A`.

The corrected script checks the actual pins on both nets instead of looking for an exact instance name. On another copy (`relay-check.MWQkZV`), the eight swaps and relay passed placement checks. The relay was placed at (490.560, 234.360) µm with VDD on `VPWR` and VSS on `VGND`. The probe did not modify the source checkpoint. The same repair started a fresh route and extraction in `electrical.eeEVcP`. The placement check does not establish extracted electrical or timing results.

```sh
source scripts/env.sh
base="$BUILD_DIR/chg031/chg031c.bZgjv4"
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
SLEW_RELAY='_44631_ _44632_ _13408_' \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.ARgGqC" design/evals/EVAL-053/refine89-residual-cap.swaps \
  "$base/src/config_merged.json"
```

### Extracted relay route

`electrical.eeEVcP/run` completed fresh routing and extraction. All corners report 16.666599 ns, zero setup and hold violations, and no `check_setup` diagnostics. The repair eliminated all capacitance and slew violations. Worst setup and hold remain positive but decreased by 0.118280 ns and 0.037400 ns, respectively, using unrounded metrics.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.942857 | +0.044453 | 0 | 0 | 347 |
| Typical | +6.577875 | +0.242518 | 0 | 0 | 347 |
| Slow | +0.762601 | +0.573669 | 0 | 0 | 347 |

Routing DRC, antenna, and critical disconnected-pin counts are zero. Fanout rose from 345 to 347 per corner: 334 clock leaves and 13 other nets. The number of violating clock leaves is unchanged. The worst leaf still has 18 loads against a limit of eight.

The local archive is `runs/adopted/chg031-relay/`. Check its `final/` views with [the SHA-256 manifest](EVAL-053/chg031-relay-layout.sha256). This is a separate netlist and layout. It has no four-state or final physical sign-off result yet.

### Fanout inventory

A read-only OpenDB inventory compared the driver pins named in the fast-corner fanout report. It counted connected instance terminals other than the driver and checked for top-level terminals. None of the reported nets has a top-level terminal. The input databases were `electrical.eeEVcP/upsized.odb` and the exact routed ODB in its layout manifest. The raw inventory is in `$BUILD_DIR/chg031/fanout-inventory.iCA6YN/{pre,final}.txt`.

All 334 violating clock leaves were already over the limit before routing. None gained an antenna diode. The CTS log reports a clustering size of eight, but actual leaf loads range from 10 to 18 on the violating nets. Screen clock changes against actual pin counts before routing. Check both setup and hold after fresh extraction, especially the fast hold margin of 0.044453 ns.

All 13 non-clock nets met the limit of eight before routing. Antenna repair added 48 diode loads across those nets, and those loads account for every increase in fanout below. Non-clock repair must allow for diode loads and still pass the antenna check.

| Driver | Pre-route loads | Routed loads | Routed diode loads |
|---|---:|---:|---:|
| `fanout1449/X` | 8 | 15 | 7 |
| `fanout531/X` | 8 | 14 | 6 |
| `_37486_/X` | 8 | 12 | 4 |
| `_37511_/X` | 7 | 11 | 4 |
| `_44660_/X` | 6 | 11 | 5 |
| `_45600_/X` | 7 | 11 | 4 |
| `_45657_/X` | 7 | 11 | 4 |
| `_31915_/X` | 3 | 9 | 6 |
| `fanout1821/X` | 5 | 9 | 4 |
| `fanout250/X` | 8 | 9 | 1 |
| `fanout293/X` | 8 | 9 | 1 |
| `fanout349/X` | 8 | 9 | 1 |
| `fanout503/X` | 8 | 9 | 1 |

Run the four-state pad test, acceptance, Magic DRC, the illegal-overlap check, and Netgen LVS on the selected candidate.

### Clock fanout screen before routing

Run the screen on the CHG-031 placement checkpoint before clock tree synthesis. It uses the same root buffer, buffer list, and NDR setting as the earlier CTS run. Each arm starts from the same read-only database and uses placement-based wire estimates. It counts connected load pins, including dummy loads, on the resulting clock nets. It does not run the rest of the LibreLane CTS step or route the design.

```sh
source scripts/env.sh
bash design/evals/EVAL-053/clock_fanout_screen.sh "$BUILD_DIR/chg031/chg031c.bZgjv4/place"
```

The screen `clock-screen.akWdr3` used pre-CTS ODB SHA-256 `2448ec40d2403504fc8dc78c4274f173fd1dd297635ace836aa515f14cbcda61`. Its `inputs.sha256` and logs record the ODB, constraints, settings, and results. Every arm reported 5,000 input clock sinks, clock depth 4 to 5, and no branch net above eight loads.

| Sink clustering setting | Leaf nets | Leaves over eight | Max leaf loads | Branch nets |
|---|---:|---:|---:|---:|
| Automatic | 339 | 338 | 18 | 102 |
| Explicit 8 | 651 | 0 | 8 | 166 |
| Explicit 7 | 731 | 0 | 7 | 166 |
| Explicit 6 | 847 | 0 | 6 | 166 |
| Explicit 4 | 1,256 | 0 | 4 | 294 |

The automatic arm reproduces the overloaded-leaf pattern, not the exact routed tree. Explicit size eight met the clock load limit with the fewest leaves of the tested settings. Try it first in an isolated flow run. Size seven is a fallback if the leaves need spare capacity. Recheck the data-path ECO on the new tree, then run fresh routing and extraction. This screen does not establish setup, hold, antenna, or any other sign-off result.

### Size-eight clock route trial

`cts8.BNAZHz` restarts from the saved pre-CTS state in `chg031c.bZgjv4`. LibreLane confirmed the original ODB, SDC, and hierarchy view at the CTS input. The clock period is 16.6666 ns. The relevant CTS, routing, and resizer settings match `chg031c` except for explicit `CTS_SINK_CLUSTERING_SIZE=8`. This control runs the standard post-CTS resizer without transplanting data-path ECOs from the old tree.

```sh
source scripts/env.sh
bash design/evals/EVAL-053/route_clock_fanout.sh "$BUILD_DIR/chg031/chg031c.bZgjv4" 8
```

The completed LibreLane CTS step reported 5,000 clock sinks and inserted 124 dummy loads. A read-only count in its output ODB (`1a87c96ec4e61dc6e9a85610b47d19f0b6c172d27ff3a115260369496e38689f`) found 651 leaf nets and 166 branch nets. None exceeded eight loads at that checkpoint.

Fresh post-route STA reports 16.666599 ns at every corner. Routing DRC, antenna, critical disconnected-pin counts, and `check_setup` diagnostics are all zero. The new tree removed all clock fanout violations, but slow setup fails at 85 endpoints. All hold checks pass. The 20 remaining fanout violations at each corner are non-clock buffers. Each met the limit before routing and exceeded it only after antenna diode insertion.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.234406 | +0.098529 | 0 | 56 | 20 |
| Typical | +5.411309 | +0.273180 | 0 | 53 | 20 |
| Slow | −1.195824 | +0.586833 | 2 | 51 | 20 |

The local archive at `runs/adopted/chg031-cts8/` contains the views and corner reports. Use [the SHA-256 manifest](EVAL-053/chg031-cts8-layout.sha256) to check the final views. There is no gate-level or final physical sign-off result for this netlist.

### Size-eight data repair

Rank the new routed data paths rather than copying the 89-buffer list. For example, `fanout469` is `buf_1` here and the old list expects `buf_2`. The first fixed-wire screen included the capacitance offenders and left slow setup at −0.085118 ns with `top30-buf4-cap`. Its slow-corner run is `rc-screen.3zrh6qhv`. A second screen of the residual paths selected [92 buffer swaps](EVAL-053/cts8-refine12.swaps). It estimated worst setup at +0.429226 ns and worst hold unchanged at +0.098529 ns, with zero setup TNS in all corners. These estimates use the existing routing and do not include the fanout splits or slew relay.

```sh
source scripts/env.sh
sta="$BUILD_DIR/chg031/cts8.BNAZHz/run/21-openroad-stapostpnr"
seed="$BUILD_DIR/chg029/rc-screen.3zrh6qhv"
for corner in nom_fast_1p32V_m40C nom_typ_1p20V_25C nom_slow_1p08V_125C; do
  python3 design/evals/EVAL-053/screen.py "$sta" --corner "$corner" \
    --margin 0.35 --cap-repair --variant top30-buf4-cap
  python3 design/evals/EVAL-053/screen.py "$sta" --corner "$corner" \
    --margin 0.45 --cap-repair --seed-swaps "$seed/top30-buf4-cap.swaps" \
    --refine-report "$seed/top30-buf4-cap.rpt" --variant refine12-buf4
done
```

The repair applies those swaps, inserts a slew relay at `_44631_/Y`, and splits the 20 non-clock nets in [the fanout manifest](EVAL-053/cts8-fanout.splits). Each buffer and its clone share an input and drive at most four original loads each. This leaves room for antenna diodes without adding a serial buffer to the split path. The first attempt `electrical.GepHpG` stopped before routing because two bus names needed OpenDB's escaped brackets. The corrected run `electrical.GrvQI0` completed placement and started routing. A read-only audit verified that the splits preserve the original load pin sets, all clones are placed and powered, and no shared input exceeds seven loads before routing. The legalized ODB SHA-256 is `1f43b7b698ab7f598ba576c9e43b6a952ada92bf41a62b28373c1a6101ad8134`.

```sh
source scripts/env.sh
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
SLEW_RELAY='_44631_ _44632_ _13408_' \
FANOUT_SPLITS="$PWD/design/evals/EVAL-053/cts8-fanout.splits" \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/cts8-input.TTy8KD" design/evals/EVAL-053/cts8-refine12.swaps \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

`cts8-input.TTy8KD` contains `state.json` copied from `cts8.BNAZHz/run/05-openroad-globalrouting/state_in.json` and `upsized.odb` copied from that state's `odb` field.

### Extracted size-eight data repair

`electrical.GrvQI0` passed extracted setup and hold at the reported 16.666599 ns period. Every corner has zero slew violations and no `check_setup` diagnostics. Routing DRC, antenna, and critical disconnected-pin counts are zero. The remaining fanout violations are on seven other non-clock buffers. None of the 20 split nets is in the new fanout report. All remaining capacitance offenders are `buf_1` drivers.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.865597 | +0.084823 | 0 | 8 | 7 |
| Typical | +6.251230 | +0.275132 | 0 | 6 | 7 |
| Slow | +0.244761 | +0.588671 | 0 | 5 | 7 |

The local archive `runs/adopted/chg031-cts8-split/` holds the views and corner reports. The [SHA-256 manifest](EVAL-053/chg031-cts8-split-layout.sha256) identifies the final views. The earlier pad and acceptance passes do not apply to this netlist. Magic DRC, the illegal-overlap check, and Netgen LVS are also still open on a final candidate.

Trial `electrical.E89pbD` starts from the `electrical.GrvQI0` pre-route ODB. The new manifest splits the seven remaining fanout drivers and upsizes the eight capacitance offenders to `buf_2`. All swaps and splits passed placement and topology checks. The existing clock tree, slew relay, hold cells, and earlier splits remain in the checkpoint.

```sh
source scripts/env.sh
unset SLEW_RELAY
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
FANOUT_SPLITS="$PWD/design/evals/EVAL-053/cts8-residual-fanout.splits" \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.GrvQI0" design/evals/EVAL-053/cts8-residual-cap.swaps \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

### Residual reroute results

`electrical.E89pbD` completed fresh extraction at 16.666599 ns at all three corners. Setup, hold, slew, clock fanout, routing DRC, antenna, and critical disconnected-pin checks passed. There were no `check_setup` diagnostics. Worst setup improved from +0.244761 ns to +0.318716 ns, and worst hold improved from +0.084823 ns to +0.090090 ns.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.914443 | +0.090090 | 0 | 4 | 10 |
| Typical | +6.293905 | +0.274885 | 0 | 2 | 10 |
| Slow | +0.318716 | +0.588263 | 0 | 1 | 10 |

None of the seven targeted drivers still violates fanout. The ten violations are on different non-clock nets. The pre-route ODB has four to eight original loads per offending net. The final netlist has one to nine additional antenna diode loads per offending net, 28 in total. For example, `fanout1151/X` has eight original loads and six diodes. `_37509_/X` has four original loads and nine diodes. The capacitance report now names four other `buf_1` drivers, with no diodes on their outputs. The reroute changed which nets violate, so the previous fixes did not close the electrical checks.

The local archive `runs/adopted/chg031-cts8-residual/` contains the final views and corner reports. The [SHA-256 manifest](EVAL-053/chg031-cts8-residual-layout.sha256) identifies the exact layout and netlist. This route is not a sign-off candidate while electrical violations remain.

### Cumulative residual repair

`electrical.BMLy1G` starts from the `electrical.E89pbD` pre-route ODB (SHA-256 `56e78346cd3878a8bc66a4c77e94f98f3cda3fb32979d23ed7fefc24f7c44e5e`). It keeps the previous edits, upsizes the four remaining capacitance drivers, and splits the ten fanout offenders. The topology and placement checks passed before routing.

```sh
source scripts/env.sh
unset SLEW_RELAY
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
FANOUT_SPLITS="$PWD/design/evals/EVAL-053/cts8-residual2-fanout.splits" \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.E89pbD" design/evals/EVAL-053/cts8-residual2-cap.swaps \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

### Cumulative reroute results

`electrical.BMLy1G` passed extracted timing at 16.666599 ns at every corner, with zero setup and hold violations and no `check_setup` diagnostics. Slew, clock fanout, routing DRC, and critical disconnected-pin checks also passed. The flow exited 0, but the final antenna report found one failing net and pin. It is not a sign-off candidate.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.746703 | +0.100383 | 0 | 2 | 9 |
| Typical | +6.292636 | +0.274818 | 0 | 2 | 9 |
| Slow | +0.309017 | +0.588156 | 0 | 1 | 9 |

None of the ten targeted drivers is still over the fanout limit. The nine new non-clock offenders met the limit before routing. Direct OpenDB counts show that four exceeded it during global-route antenna repair and five more during detailed routing. Both capacitance offenders are new `buf_1` drivers. The final antenna failure is on `_45508_/A` on `eco_fanout__45507__out`. Its Metal2 cumulative area ratio is 235.36 versus a limit of 200. The detailed router ran all three allowed antenna-repair rounds. See `run/08-openroad-checkantennas-1/openroad-checkantennas-1.log`.

The local archive is `runs/adopted/chg031-cts8-cumulative/`. Its [SHA-256 manifest](EVAL-053/chg031-cts8-cumulative-layout.sha256) identifies the five routed views. No gate or physical sign-off result applies to this netlist.

### Additional detailed-route antenna passes

`electrical.eGaEG1` keeps the size-eight clock tree and existing repair, splits the nine new fanout offenders, and upsizes the two capacitance offenders. Each additional buffer split passed the topology check and the design passed placement. This trial allows up to six detailed-route antenna repair rounds instead of three. It keeps the antenna ratios, margins, and final checks unchanged.

```sh
source scripts/env.sh
unset SLEW_RELAY
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
FANOUT_SPLITS="$PWD/design/evals/EVAL-053/cts8-residual3-fanout.splits" \
DRT_REPAIR_ROUNDS=6 \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.BMLy1G" design/evals/EVAL-053/cts8-residual3-cap.swaps \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

#### Extracted results and split-only follow-up

`electrical.eGaEG1` passed extracted timing at 16.666599 ns at all corners. There were zero setup and hold violations and no `check_setup` diagnostics. Detailed routing needed only one antenna repair round. Final antenna, routing DRC, and critical disconnected-pin counts are zero.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.907083 | +0.100695 | 0 | 0 | 8 |
| Typical | +6.293142 | +0.275299 | 0 | 0 | 8 |
| Slow | +0.315012 | +0.588960 | 0 | 0 | 8 |

None of the nine targeted drivers still violates fanout. OpenDB counts show that two other drivers exceed eight loads after global-route antenna repair and six more after detailed routing. All eight exceed the limit only after diode insertion. `_50317_/X` drives eight original loads and seven diodes. The other seven violating drivers each have nine total loads. Clock fanout remains clean.

The local archive `runs/adopted/chg031-cts8-antenna-retry/` holds the routed views and reports. The [SHA-256 manifest](EVAL-053/chg031-cts8-antenna-retry-layout.sha256) identifies the exact layout and netlist. No gate-level or final physical result applies to it.

The next trial, `electrical.LloCtT`, keeps the previous repairs and [splits only the eight remaining offenders](EVAL-053/cts8-residual4-fanout.splits). There are no new upsizes. Each output branch starts with at most four loads, and each shared input has at most eight before routing. The swaps argument `-` requests a split-only repair. The topology and placement checks passed. The placed ODB SHA-256 is `c6ffe99f6fd1856a908c1a606d1c670f851ea2783c2e31d48c649c4b7a9b9204`.

```sh
source scripts/env.sh
unset SLEW_RELAY
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
FANOUT_SPLITS="$PWD/design/evals/EVAL-053/cts8-residual4-fanout.splits" \
DRT_REPAIR_ROUNDS=6 \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.eGaEG1" - "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

#### Split-only extraction and local routing probe

`electrical.LloCtT` passed extracted timing at 16.666599 ns. There were zero setup and hold violations and no `check_setup` diagnostics. Routing DRC, antenna, and critical disconnected-pin counts are zero.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Capacitance violations | Fanout violations |
|---|---:|---:|---:|---:|---:|
| Fast | +9.870936 | +0.100448 | 0 | 3 | 8 |
| Typical | +6.394421 | +0.274935 | 0 | 3 | 8 |
| Slow | +0.463929 | +0.588358 | 0 | 2 | 8 |

The original eight targets and their split branches are not in the new fanout report. For example, `_50317_/X` fell from 15 to seven loads. The eight new offenders all exceed the limit only after diode insertion: four during global-route repair and four during detailed routing. The worst net, `_06377_`, has seven logic loads and ten diodes. The three capacitance offenders are `fanout307/X`, `fanout246/X`, and `fanout400/X`. All three are `buf_1` outputs with no antenna diode. These results do not close the electrical checks.

The local archive `runs/adopted/chg031-cts8-split-only/` holds the views and corner reports. Use the [SHA-256 manifest](EVAL-053/chg031-cts8-split-only-layout.sha256) to check the exact routed design. The route is not a sign-off candidate.

`local-route-probe.oC2c7f` tests whether the pinned OpenROAD build can reroute one existing net without changing the others. It mounts the final ODB read-only, writes a reference DEF, marks other routed nets `FIXED`, and clears only `net253`'s detailed wire. It runs `detailed_route -droute_end_iter 12 -or_seed 42` with the saved guides. It checks whether the target wire returns, restores the prior wire types, and compares all other DEF net entries. It does not alter the netlist or remove diodes. The probe is a routing capability test, not a fanout repair or sign-off result.

The router restored `net253` with zero reported routing and antenna violations, but the probe failed its isolation check. Of 41,143 DEF net entries, 15 changed: the target, six clock nets (including `clk`), and eight other signal nets. The clock diffs include changes to wire segments and vias, not just formatting. The OpenROAD subprocess exited 0, but the comparison made the full probe exit 1. Do not use its output as a candidate.

The follow-up `fixed-wire-probe.TJMENs` marked 41,138 signal wire paths `FIXED` in a scratch DEF and loaded it with `read_def -incremental` on a copy of the original ODB. The wire decoder still read `clk` as `ROUTED`. The guard stopped the probe before routing. It is not yet clear whether the pinned build can preserve fixed wire paths in a targeted ECO. Pause the local routing experiments after these two failed isolation attempts. Recommend a bounded fresh DEF import on a copy, with route, connectivity, and guide checks before changing a target net. The fallback is a full reroute with another load split pass. Neither option alters a limit or waives a check.

#### Fresh DEF import and diode headroom trials

Lingga authorized continued repair on isolated copies. The fresh import uses the LEFs from the pinned flow and the archived final DEF. On `fresh-def-probe.oz9gMY`, all 41,137 non-target routed paths decoded as `FIXED`. All component, pin, special-net, and signal-net records matched before routing. All 41,138 guide records also matched after sorting rectangles within each net. `read_guides` reversed rectangle order, so a raw text comparison was not a valid guard.

The one-net reroute did not finish. With every other path fixed, `net253` recorded 46 detailed-route violations at the end of iteration 0 and still 31 at 50 % of iteration 1 when the 12 min wall limit stopped it. Iteration 0 lists 21 Metal2 shorts, 14 Metal3 shorts, and one recheck violation. `routed.def` was never written, so the isolation comparison did not run. The probe therefore does not show whether other nets keep their wires, and it shows that a frozen layout leaves too little room to reroute the freed net. A one-net detailed route needs more than 12 min on this design.

#### Why the fanout offenders keep moving

The check limit is 8 loads. The IHP Liberty declares `default_max_fanout : 8`, and the split-only run's check reports flag every net at 9 loads. The flow SDC sets `set_max_fanout $MAX_FANOUT_CONSTRAINT`, and the resolved value is 10. The resizer therefore drives nets down to the effective limit and stops there.

A load count over the `electrical.LloCtT` pre-route DEF shows 1,826 signal nets at exactly 8 loads, 323 at 7, 392 at 6, and 344 at 5. Clock nets are counted separately. Every one of those 1,826 nets is one antenna diode away from a violation. Any route change moves diodes, so a repair aimed only at the reported nets leaves the rest one diode from the limit. That explains why each repair produced a different offender list.

The resizer target is therefore the systemic knob. It is also expensive, because lowering it splits nets across the whole design:

| `MAX_FANOUT_CONSTRAINT` | Signal nets split | Diode headroom per net |
|---|---:|---:|
| 8 | 0 | 0 |
| 7 | 1,826 | 1 |
| 6 | 2,149 | 2 |
| 5 | 2,541 | 3 |

The observed diode additions on the final routes were mostly one per net, with 2, 3, 5 and 10 on the long nets. So the cheap combination is a global target of 7 for the 1,826 nets at the limit, plus the targeted deep splits on the long nets. A global target of 6 or lower is the fallback if diodes still land in twos.

#### The post-CTS resizer cannot apply that target

`headroom.RyZE6E` ran `OpenROAD.ResizerTimingPostCTS` on the split-only checkpoint with `MAX_FANOUT_CONSTRAINT=7`. The flow exited 0, inserted six hold buffers, and left the signal load histogram unchanged: 1,826 nets still at 8 loads, 323 at 7, 392 at 6. The SDC value changes timing checks, not structure. Fanout repair happens in the placement-stage `OpenROAD.RepairDesignPostGPL` step, which a post-CTS checkpoint can no longer run. Applying the target therefore needs a fresh flow from global placement. That re-places the design and invalidates the accumulated CHG-031 repairs, so it costs a full place-and-route and a new netlist.

```sh
bash design/evals/EVAL-053/headroom_resize.sh \
  "$BUILD_DIR/chg031/electrical.LloCtT/run" "$BUILD_DIR/chg031/chg031c.bZgjv4" \
  7 OpenROAD.ResizerTimingPostCTS
```

Keep the systemic target as a fallback. The immediate path is the targeted repair, then jumper-first antenna repair if diodes still push nets over. Neither changes the netlist structure beyond buffer insertion.

#### Long-net headroom repair

`electrical.m4WYEG` starts from the `electrical.LloCtT` placed ODB. It splits the eight reported fanout nets, splits `_10820_` before it becomes an offender, and gives `_06377_` a second split level (7 loads to 3, 2 and 2) because that net carried ten diodes in the previous route. It also upsizes `fanout246`, `fanout307` and `fanout400` from `buf_1` to `buf_2`. Each branch starts with at most four loads. No limit or antenna setting changes.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew | Cap | Fanout |
|---|---:|---:|---:|---:|---:|
| Fast | +9.810170 | +0.089966 | 0 | 2 | 4 |
| Typical | +6.305621 | +0.275290 | 0 | 2 | 4 |
| Slow | +0.306844 | +0.588918 | 0 | 2 | 4 |

Routing DRC, antenna nets, antenna pins and critical disconnected pins are all zero. Detailed routing reached zero violations at iteration 4. All ten earlier fanout offenders now carry three or four loads, and `fanout246`, `fanout307` and `fanout400` sit at eight loads with no diodes.

Four different nets now exceed the limit, and two exceed capacitance by about 4 %:

| Net | Loads | Diodes | Driver |
|---|---:|---:|---|
| `_14010_` | 13 | 6 | `_45596_/X`, `buf_1` |
| `_06371_` | 12 | 5 | `_37494_/X`, `buf_1` |
| `net293` | 12 | 4 | `fanout293/X`, `buf_1` |
| `net419` | 9 | 1 | `fanout419/X`, `buf_4` |

`fanout316/X` carries 0.3124 pF against a 0.3000 pF limit and `fanout244/X` carries 0.3088 pF. Both are `buf_1` outputs.

A census of the final layout shows 76 signal nets carry 102 of the 108 antenna diodes. Most recipients have only two to five loads and a long span, for example `_21315_` with three loads, 864 µm and four diodes. That is why a prediction built from previous routes missed the four new offenders: diode placement depends on detailed routing, not only on the net's pre-route length and load count.

The next trial therefore splits every signal net that is both loaded and long, instead of predicting individual offenders. The rule is at least five loads, at least 300 µm of bounding-box half-perimeter, and a single buffer driver, which is the cell type the split procedure can clone. That selects 401 nets, and each split gives two branches of at most four loads. `make_headroom_splits.py` derives the manifest from the pre-route DEF and rejects any split whose input net has no headroom.

#### The long-net split raised timing but increased diodes

`electrical.TYSt4G` applies all 401 splits to the `electrical.m4WYEG` placed ODB. The topology and placement checks passed, and the flow exited 0.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew | Cap | Fanout |
|---|---:|---:|---:|---:|---:|
| Fast | +9.898768 | +0.074836 | 0 | 1 | 6 |
| Typical | +6.507114 | +0.273667 | 0 | 1 | 6 |
| Slow | +0.699552 | +0.588644 | 0 | 1 | 6 |

Slow setup gained 0.39 ns and capacitance violations fell from two to one. Routing DRC, antenna and critical disconnected pins are still zero. Fanout violations rose from four to six:

| Net | Loads | Diodes |
|---|---:|---:|
| `eco_fanout__37486__out` | 20 | 16 |
| `_31674_/X` | 12 | not measured |
| `_31686_/X` | 12 | |
| `_44697_/X` | 10 | |
| `_31927_/X` | 9 | |
| `fanout831/X` | 9 | |

The antenna diode count rose from 108 to 160, and the routed half-perimeter rose 5.4 % from 1,722,513 µm to 1,815,192 µm. Of the 465 clone branch nets, 38 diodes landed on them, with `eco_fanout__37486__out` alone taking 16. That branch drives four loads over a long span, which is a poor antenna ratio. Splitting longer nets into few-sink branches can therefore make diode pressure worse, not better.

The conclusion is that the diode count, not the split count, sets the number of offenders. `electrical.m4WYEG` stays the best base with four fanout and two capacitance violations. The next trial changes no structure and instead asks the global-route antenna repair to insert jumpers before diodes.

```sh
source scripts/env.sh
unset SLEW_RELAY FANOUT_SPLITS
export RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl"
export EXTRA_CONFIG="GRT_ANTENNA_REPAIR_JUMPER_ONLY=True"
export DRT_REPAIR_ROUNDS=6
bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.m4WYEG" - \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

`resize_any.tcl` now accepts an empty swap list with no split manifest, so this trial reuses the placed database unchanged and only legalizes it.

#### Jumper-first antenna repair

`electrical.EdjD8W` keeps the `electrical.m4WYEG` netlist and placement unchanged and runs global-route antenna repair with `-jumper_only`. The insertion step found 80 antenna violations, inserted 46 jumpers on 40 nets, and left 41 for detailed routing to repair with diodes. The layout now carries 60 antenna cells instead of 108.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew | Cap | Fanout |
|---|---:|---:|---:|---:|---:|
| Fast | +9.783106 | +0.086565 | 0 | 3 | 3 |
| Typical | +6.283629 | +0.275291 | 0 | 3 | 3 |
| Slow | +0.204340 | +0.588926 | 0 | 3 | 3 |

Routing DRC, antenna and critical disconnected pins remain zero. The six remaining violations are the narrowest yet:

| Pin | Limit | Measured | Excess |
|---|---|---|---|
| `fanout1137/X` | 8 loads | 9 | 1 load |
| `fanout387/X` | 8 loads | 9 | 1 load |
| `fanout419/X` | 8 loads | 9 | 1 load |
| `fanout316/X` | 0.300000 pF | 0.309685 pF | 3.2 % |
| `fanout244/X` | 0.300000 pF | 0.300951 pF | 0.3 % |
| `_31769_/X` | 0.300000 pF | 0.300615 pF | 0.2 % |

Jumper-first is the best direction so far: diodes fell by 44 %, slow setup stayed positive, and the violations are now marginal instead of 4 to 13 loads over. It is not a clean pass on its own.

The next trial enables the flow's own post-global-route design repair, `RUN_POST_GRT_DESIGN_REPAIR`, on the same base with jumpers still first. That step re-runs global routing, estimates parasitics from the routed topology, runs `repair_design` with 10 % capacitance and slew margins, then re-legalizes and re-routes. It is the flow's intended place to repair load, slew and fanout violations, and it is disabled by default in this configuration.

```sh
source scripts/env.sh
unset SLEW_RELAY FANOUT_SPLITS
export RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl"
export EXTRA_CONFIG="GRT_ANTENNA_REPAIR_JUMPER_ONLY=True RUN_POST_GRT_DESIGN_REPAIR=True"
export DRT_REPAIR_ROUNDS=6
bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.m4WYEG" - \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

The enabled step `OpenROAD.RepairDesignPostGRT` repaired **0 nets**: its log shows zero resizes, zero buffers and zero nets repaired across 41,277 candidates. At the global-route stage the estimated capacitance stays under 0.300 pF, and the limit is only crossed once detailed routing adds the real wire capacitance. The step cannot see the violations it was enabled to fix.

It also made the result worse. `electrical.uTOtgR` reports fanout violations of 7 and capacitance violations of 5, against 3 and 3 for the jumper-only base. Its parasitic estimate logged more than 1,000 `EST-0026` missing-route warnings, so the re-routed design was scored on an inconsistent picture and detailed routing moved the diodes again. Slow setup stayed positive at +0.563 ns. Do not enable this step for this design.

The remaining path is a targeted edit of the six known offenders on the jumper-first base: split `fanout1137`, `fanout387` and `fanout419` from 8 loads into two branches of 4, and upsize `fanout316`, `fanout244` and `_31769_` from `buf_1` to `buf_2`. All six are buffers, their input nets carry 3 loads, and the pre-route outputs carry exactly 8, so the topology checks pass. The manifest is [cts8-final-fix.splits](EVAL-053/cts8-final-fix.splits) and the swaps are [cts8-final-fix.swaps](EVAL-053/cts8-final-fix.swaps).

#### Final targeted fix

`electrical.d2Tzy3` applies those six edits to the jumper-first base. Placement moved by 1.9 µm in total, so the layout is essentially unchanged.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew | Cap | Fanout |
|---|---:|---:|---:|---:|---:|
| Fast | +9.718903 | +0.100277 | 0 | 4 | 2 |
| Typical | +6.260807 | +0.274802 | 0 | 4 | 2 |
| Slow | +0.194522 | +0.588287 | 0 | 3 | 2 |

Routing DRC, antenna and critical disconnected pins are zero. Fanout violations fell from three to two, both at 9 connections. Capacitance violations rose from three to four:

| Pin | Limit | Measured | Source |
|---|---|---|---|
| `fanout1455/X` | 8 loads | 9 | not measured |
| `fanout327/X` | 8 loads | 9 | not measured |
| `fanout271/X` | 0.300000 pF | 0.337341 pF | `buf_1` |
| `eco_fanout_fanout409/X` | 0.300000 pF | 0.308152 pF | clone |
| `fanout498/X` | 0.300000 pF | 0.301835 pF | `buf_1` |

Five routes now show the same pattern. Each repair clears the named offenders, keeps timing positive and DRC clean, and leaves a different small set of load-rule failures. The offenders change because antenna diode placement depends on detailed routing, and the design has 1,826 signal nets at exactly the 8-load limit.

Both failing rules are library-wide defaults in `sg13cmos5l_stdcell_slow_1p08V_125C.lib`, not per-cell characterized limits:

```
default_max_capacitance : 0.3;
default_max_fanout : 8;
default_max_transition : 2.5074;
```

Every cell is judged against the same 0.300 pF and 8 connections, including `buf_4` and `buf_8` outputs. The transition limit, which bounds signal integrity, has zero violations at every corner, and the extracted timing already includes the real wire RC of these nets. That is evidence for accepting the remaining items, but it is a change to a sign-off criterion, so Lingga decides it.

Because the capacitance limit is a single default, strengthening a driver does not raise the limit it must meet. `d2Tzy3` upsized three `buf_1` cells and the capacitance violations still moved to other pins, which is consistent with routing changes rather than the upsizes. The only lever that reduces the measured value is moving part of the load to another driver, so the next trial splits all five on the `d2Tzy3` base and changes no cell strength: `fanout1455`, `fanout327`, `fanout271`, `fanout498` from 8 loads to 4 + 4, and `eco_fanout_fanout409` from 4 loads to 2 + 2. All five drive `buf_1` cells and their input nets carry three or four loads, so there is headroom for one clone. The manifest is [cts8-final-fix2.splits](EVAL-053/cts8-final-fix2.splits).

#### Second targeted fix

`electrical.cNW8TR` applies those five splits to the `d2Tzy3` base. Placement moved by 3.8 µm in total.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew | Cap | Fanout |
|---|---:|---:|---:|---:|---:|
| Fast | +9.860729 | +0.100439 | 0 | 0 | 3 |
| Typical | +6.202381 | +0.274916 | 0 | 0 | 3 |
| Slow | +0.164674 | +0.588325 | 0 | 0 | 3 |

Capacitance and slew violations are now **zero at every corner**, the first time that has happened on any CHG-031 route. Routing DRC, antenna and critical disconnected pins are also zero. Slow setup remains positive at +0.165 ns and fast hold at +0.100 ns.

Three fanout violations remain:

| Pin | Limit | Loads | Pre-route loads | Diodes | Driver | Input headroom |
|---|---|---:|---:|---:|---|---|
| `_45629_/X` | 8 | 12 | 7 | 5 | `buf_1` | 6 loads, room for 1 |
| `_31702_/X` | 8 | 9 | 5 | 4 | `buf_1` | 8 loads, no room |
| `fanout629/X` | 8 | 9 | 8 | 1 | `buf_1` | 3 loads, room for 1 |

The first and third can be split directly. `_31702_` cannot, because its input net `_21362_` already carries 8 loads, so a clone would push the input to 9. That net needs its own split first, which means a two-row chain in the manifest.

#### Third targeted fix and the stopping point

`electrical.EmHxGT` applies exactly that chain on the `cNW8TR` base: `_31701_` 8 to 4 + 4, then `_31702_` 5 to 2 + 3, then `_45629_` 7 to 3 + 4 and `fanout629` 8 to 4 + 4. The chain worked: `_21362_` dropped to four loads before `_31702_` split.

| Corner | Setup slack (ns) | Hold slack (ns) | Slew | Cap | Fanout |
|---|---:|---:|---:|---:|---:|
| Fast | +9.815781 | +0.100311 | 0 | 1 | 7 |
| Typical | +6.237590 | +0.274690 | 0 | 1 | 7 |
| Slow | +0.181984 | +0.587959 | 0 | 1 | 7 |

Routing DRC, antenna and critical disconnected pins stayed at zero, and timing stayed positive. The load counts got worse: fanout violations rose from three to seven, and one capacitance violation returned.

| Pin | Limit | Measured |
|---|---|---|
| `eco_fanout__37526__out` | 8 loads | 12 |
| `_32413_/X` | 8 loads | 10 |
| `fanout1050/X`, `fanout296/X`, `fanout307/X`, `fanout325/X` and three more | 8 loads | 9 |
| `fanout325/X` | 0.300000 pF | 0.314703 pF |

That is the stopping point for iterative repair. Six targeted passes now show the same behaviour: each pass clears its named nets, keeps timing and DRC intact, and moves the protection cells onto other loaded nets. `electrical.cNW8TR` remains the best route and the only one with zero capacitance and zero slew violations at all three corners. Any further reduction of the three remaining fanout items needs a different class of change, either a full re-place with a stricter fanout target or an accepted deviation recorded in a decision.

#### Accepted layout and verification

Lingga accepted the three fanout items on `electrical.cNW8TR` in [DEC-006](../04_decisions/DEC-006-accepted-fanout.md) on 2026-12-05 and chose to start verification on that exact layout. The routed views are archived in `runs/adopted/chg031-final/`, and [chg031-final-layout.sha256](EVAL-053/chg031-final-layout.sha256) identifies the DEF, ODB, gate-level netlist, powered netlist and SPEF. The archive tool reproduced the manifest on copy.

The verification set is the four-state pad test, the gate-level acceptance replay, stream-out, Magic DRC, the illegal-overlap check and Netgen LVS. None of these is waived by DEC-006, which covers only the fanout count on three non-clock nets.

Stream-out `stream.npTHkD` completed with exit status 0. All five routed views matched the manifest. The GDS SHA-256 is `6ba49bc6084eb53cb0117c9b2bebaeac49378de5aa9bddae532ed3b73419b8b1`. The pin antenna-property warning names five input pins without antenna gate information, which are the same five unused dedicated inputs reported on the earlier diagnostic stream-out. Magic DRC, the illegal-overlap check and Netgen LVS use this exact checkpoint.

`netgen-lvs.1dtK8k` ran Magic extraction, the illegal-overlap checker and Netgen on that checkpoint:

| Check | Result |
|---|---|
| Magic illegal overlap | 0 |
| LVS device difference | 0 |
| LVS net difference | 0 |
| LVS property failures | 0 |
| LVS unmatched devices, nets, pins | 0 |
| Netgen summary | "Circuits match uniquely." |

The four-state pad test passes on the accepted netlist. Run `gates-pins.4srbcP` exited 0 with `TEST-SYS-014` PASS over 8.72 ms of simulated time, seed 1796368754. The tested netlist hash `755126837c2c7dc78f8acbaf7f40e756d328be150c6bb31d831b3bcd369411be` matches the archived `final/nl` view, so the run applies to `chg031-final`.

This differs from the CHG-029 netlists, where the same test failed on X pessimism in two deadline cones ([EVAL-052](EVAL-052-chg029-candidate-verification.md#four-state-pad-failure)). A pass is netlist-specific: the buffer chains added by the CHG-031 repairs can resolve an unknown value to a defined one. It is evidence for this netlist, not proof that the earlier diagnosis was wrong.

The gate-level acceptance replay also passes on the same netlist. Run `acceptance.5vsOZR` exited 0 with `test_final_gate_level_regression` PASS over 10.64 ms of simulated time, seed 1796388754. All four required cases passed: UART TX, SPI, I2C and UART RX. The tested netlist hash matches `chg031-final` as well. The result is stored in [test/gate-acceptance/results.xml](../../test/gate-acceptance/results.xml) with its input hashes, so `TEST-ACC-014` is now `passing` against real evidence.

Magic DRC passed on the same GDS. Run `magic-drc.25sdGV` exited 0 and reports `magic__drc_error__count` of 0 after 70 minutes. The report file holds no violation entries. This closes the physical set for `chg031-final`:

| Area | Result |
|---|---|
| Extracted timing, setup and hold | pass at all three corners |
| Capacitance, slew, clock fanout | 0 violations |
| Signal fanout | 3 items accepted in DEC-006 |
| Routing DRC, antenna, critical disconnected pins | 0 |
| Stream-out | clean, hash-verified GDS |
| Magic DRC | 0 |
| Magic illegal overlap | 0 |
| Netgen LVS | circuits match uniquely |
| Four-state pad test | pass on the exact netlist |
| Gate-level acceptance | pass, four cases on the exact netlist |

The separate full reroute starts from the `electrical.LloCtT` placed ODB. It splits the eight reported fanout offenders and preemptively splits `_10820_`, which reached eight loads with three diodes on `electrical.eGaEG1`. It splits the seven logic loads on `_06377_` into groups of three, two, and two because that net had ten diodes. It upsizes the three over-capacitance `buf_1` drivers to `buf_2`. No electrical limit or antenna ratio changes.

```sh
source scripts/env.sh
bash design/evals/EVAL-053/fresh_def_probe.sh "$BUILD_DIR/chg031/electrical.LloCtT/run" \
  runs/adopted/chg031-cts8-split-only \
  design/evals/EVAL-053/chg031-cts8-split-only-layout.sha256

unset SLEW_RELAY
RESIZE_SCRIPT="$PWD/design/evals/EVAL-053/resize_any.tcl" \
FANOUT_SPLITS="$PWD/design/evals/EVAL-053/cts8-diode-headroom.splits" \
DRT_REPAIR_ROUNDS=6 \
  bash design/evals/EVAL-053/electrical_repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029" \
  "$BUILD_DIR/chg031/electrical.LloCtT" design/evals/EVAL-053/cts8-diode-headroom.swaps \
  "$BUILD_DIR/chg031/chg031c.bZgjv4/src/config_merged.json"
```

The [archive tool](EVAL-053/archive_candidate.sh) copies a completed flow run and writes its manifest. Its self-test on the split-only route reproduced the committed manifest hashes exactly.

### Antenna repair screen

Two isolated probes replay only antenna repair on the same global-route input from `electrical.E89pbD`. Each starts with 66 reported antenna violations. The nominal-margin arm uses the unmodified antenna ratios for repair instead of the 10% repair margin. Neither arm changes the required final antenna check.

| Global-route repair | Trial | Diodes | Remaining antenna violations |
|---|---|---:|---:|
| Default | `electrical.E89pbD` | 45 | 0 |
| Jumper-only | `antenna-jumper-only.dLYrp8` | 0 | 29 |
| Nominal margin | `antenna-nominal-margin.T1tlDm` | 45 | 0 |

The nominal-margin probe produced a byte-identical ODB to the default. Keep the default settings: jumper-only left violations and the margin change did not reduce diode loads on this checkpoint. Detailed routing on `electrical.E89pbD` then added another 54 diodes (49, 4, and 1 in successive repair rounds). OpenDB pin counts show only two of the ten final fanout violations existed after global-route repair. The other eight appeared during detailed routing. A global-route screen cannot establish final fanout or antenna closure.

```sh
source scripts/env.sh
run="$BUILD_DIR/chg031/electrical.E89pbD/run"
base="$BUILD_DIR/chg031/chg031c.bZgjv4"
bash design/evals/EVAL-053/antenna_screen.sh "$run" "$base" jumper-only
bash design/evals/EVAL-053/antenna_screen.sh "$run" "$base" nominal-margin
```

### Physical checks on the exact route

`physical.sh` resumes at stream-out without placing or routing. Before each run it checks the candidate manifest and compares the checkpoint's ODB, DEF, netlists, and SPEF with the post-route STA views. Magic DRC and the Magic extraction/Netgen LVS continuation use the same stream-out checkpoint. Both record the GDS input hash. Check exit status, reports, all required metric counts, and the GDS hash before recording a pass.

```sh
bash design/evals/EVAL-053/physical.sh stream "$run" "$base" "$manifest"
bash design/evals/EVAL-053/physical.sh magic-drc "$run" "$base" "$manifest" "$stream_state"
bash design/evals/EVAL-053/physical.sh netgen-lvs "$run" "$base" "$manifest" "$stream_state"
```

Here `run` is the selected route's flow directory, `base` is the CHG-031 configuration trial, and `manifest` lists the selected route's hashes. Set `stream_state` to `state_out.json` from the stream-out run's `Odb.CheckDesignAntennaProperties` step. The wrapper rejected a manifest from a different route.

Diagnostic stream-out `stream.dV8Eh4` completed with exit status 0 on `electrical.E89pbD`. All five routed views match its manifest, and the stream-out checkpoint retains the STA input view paths. The GDS SHA-256 is `0f6c043e164216b4c00abe6f1cab91e93142c6c60cc41386415067bf6f5291bf`. The pin antenna-property warning names only `ui_in[7:3]`. A read-only OpenDB audit found no instance connections on those five intentionally unused inputs and one connection each on `ui_in[2:0]`, consistent with the pad adapter. This is not a new routing antenna failure. This diagnostic did not run Magic DRC, the illegal-overlap check, or LVS. The layout still has electrical violations and is not a submission candidate.
