# EVAL-027 — Full-chip routed timing at 60 MHz
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-HOST
- Compares: 60 MHz routed result against the 60 MHz requirement
- Model: LibreLane hardening of commit `d16b941` with `CLOCK_PERIOD` 16.667 ns

## Question

Does the complete chip, after placement, clock-tree synthesis, routing and
timing repair, meet setup and hold at 60 MHz at every required corner?

## Method

`bash scripts/harden.sh` on the Tiny Tapeout 8×4 template with the
`ihp-sg13cmos5l` PDK. The run used the default LibreLane corner set:
`nom_fast_1p32V_m40C`, `nom_typ_1p20V_25C`, `nom_slow_1p08V_125C`.
Reports are in [`reports/harden/20261124_0650`](../../reports/harden/20261124_0650).

## Results

| Corner | Setup WNS (ns) | Setup violations | Hold WNS (ns) | Hold violations |
|---|---:|---:|---:|---:|
| nom_fast_1p32V_m40C | +6.119 | 0 | −0.0097 | 1 |
| nom_typ_1p20V_25C | +2.396 | 0 | +0.112 | 0 |
| nom_slow_1p08V_125C | −4.054 | 1177 | +0.325 | 0 |

- Die 1724.16 × 710.64 µm on the 8×4 template; 42,458 standard cells; 56.8 % utilization.
- `clk` drives 4992 terminals. The flow reported that it could not repair all
  setup violations, and it could not repair all hold checks within margin.
- DRC, LVS and antenna checks passed. Max-capacitance violations were reported
  in all three corners.
- Hold fails by 9.7 ps at the fast corner; setup fails by 4.054 ns at the slow corner.

## Conclusion

The design does **not** meet SPEC-PHY-001 at 60 MHz. The shortfall is large at
the slow corner: −4.054 ns, or about 24 % of the 16.667 ns period.

## Diagnosis

Every one of the 1,000 setup paths in the report (the report limit; 1,177
endpoints fail in total) starts at `rst_n`. The worst path begins with the
SDC's 3.333 ns input delay, then runs about 17.4 ns through reset-enable logic
and reaches a flop data pin at about 20.7 ns against a 16.667 ns period.

The cause is the reset style: every block writes `if (!rst_n)` inside a
`always @(posedge clk)` block, and several fold `rst_n` into a `clear` wire
that also includes flush and fault. Synthesis therefore treats reset as
synchronous data and builds a reset-enable mux on every flop, so `rst_n`
fans out through combinational logic to about 5,000 data inputs.

Changing the flops to asynchronous reset (`always @(posedge clk or negedge
rst_n)`), while keeping flush, fault and start as synchronous enables, moves
`rst_n` to the flop reset pins and removes it from the data path. That is an
RTL change and would reopen the frozen revision for TEST-SYS-012.

Zeroing the `rst_n` input delay alone would not fix it: the logic alone is
about 17.4 ns.

A 50 MHz constraint would still be short by roughly 0.7 ns at the slow corner if
nothing else changes. A 40 MHz constraint would leave about +4.3 ns. These
estimates assume the same netlist and repair; a different clock constraint
changes placement and resizing, so they are not predictions of a rerun.

The failure is not limited to the previously measured core path. It appears
across the full chip, which adds the loader, four FIFOs and a 4992-terminal
clock load to the core probe of EVAL-026. The hold failure at the fast corner
is one endpoint at −0.0097 ns.

## Limits

- Only the default corner set was run. The shuttle flow may add corners.
- The run includes ideal clocks and does not model package or board effects.
- No layout-level optimization was attempted beyond the flow defaults.
- Gate-level simulation of this netlist has not run.

## Reproduce

```sh
git checkout d16b941
bash scripts/harden.sh
python3 -c "import json; d=json.load(open('$HOME/protoemu-build/runs/wokwi/final/metrics.json')); print({k: v for k, v in d.items() if 'timing__' in k and ('ws' in k or 'vio' in k)})"
```
