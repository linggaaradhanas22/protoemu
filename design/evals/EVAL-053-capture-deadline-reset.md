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
