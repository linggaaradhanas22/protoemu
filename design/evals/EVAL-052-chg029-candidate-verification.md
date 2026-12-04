# EVAL-052 — Verify the timing-passing CHG-029 layout
- Status: running
- Traces to: SPEC-PHY-001, SPEC-RST-001, BLK-CORE, BLK-PROGRAM
- Compares: EVAL-051's exact routed candidate against physical sign-off and regression checks
- Model: LibreLane 3.1.0.dev4, IHP 8×4, Magic, Netgen, cocotb, Icarus Verilog

Continue from the saved 16.6666 ns STA checkpoint. Do not place or route again. Run Magic DRC, Netgen LVS, and the flow's electrical checkers. Keep the verification results separate from the released RTL and template settings. Run the full RTL suite against `c4779f4` and run pin-level tests on the exact routed netlist. The RTL suite uses the footprint assertion from `cb6324c` and the exact candidate's STA metrics in a separate sandbox.

The original routed database, logical netlist, and SPEF are identified by [their SHA-256 checksums](EVAL-052/candidate.sha256). Paths in that file are relative to `fetch-resize.Pl3oz4/run/final/`.

```sh
source scripts/env.sh
base="$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
period="$BUILD_DIR/chg029/fetch-resize.Pl3oz4/period.XWwfZK"
bash design/evals/EVAL-052/verify.sh physical "$base" "$period"
bash design/evals/EVAL-052/verify.sh rtl "$base" "$period"
bash design/evals/EVAL-052/verify.sh gates "$base" "$period"
```

## Electrical review

All seven max-slew violations are slow-corner mux select inputs on `net397`, driven by one `sg13cmos5l_buf_1` instance, `fanout397`. The worst transition is 2.601868 ns against a 2.507400 ns limit. This same buffer has the largest capacitance overage: 0.403592 pF against 0.300000 pF at the fast corner. All capacitance violations are on `sg13cmos5l_buf_1` outputs: 51 fast, 44 typical, and 42 slow. There are 344 max-fanout violations per corner, down from 348 on standard CHG-029. See the [pin and net report](EVAL-052/electrical.txt).

```sh
python3 design/evals/EVAL-052/electrical.py "$period/01-openroad-stapostpnr" \
  "$BUILD_DIR/chg029/fetch-resize.Pl3oz4/run"/final/nl/*.nl.v
```

## Gate-level simulation method

The installed IHP Verilog models drive flop primitives with delayed inputs that Icarus does not drive when it ignores timing checks. The unmodified model run returned unknown pin values after reset. The retry drives those inputs directly in a temporary, zero-delay model copy. It does not change the netlist, PDK installation, or STA. The gate-level run selects pin-only tests; the full RTL run covers tests that need hierarchical probes or RTL-only fixtures.
