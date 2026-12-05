# DEC-006 — Accept three fanout items on the CHG-031 route
- Status: agreed
- Traces to: REQ-RULE-008
- Chooses: Ship `electrical.cNW8TR` with three non-clock fanout items accepted in the sign-off record
- Evidence: EVAL-053

## What is accepted

`electrical.cNW8TR` passes every electrical check except the fanout count on three non-clock nets:

| Pin | Limit | Loads | Pre-route loads | Antenna diodes |
|---|---|---:|---:|---:|
| `_45629_/X` | 8 | 12 | 7 | 5 |
| `_31702_/X` | 8 | 9 | 5 | 4 |
| `fanout629/X` | 8 | 9 | 8 | 1 |

Capacitance violations are zero at all three corners. Slew violations are zero at all three corners. Routing DRC, routing antenna, and critical disconnected pins are zero. Extracted 60 MHz setup and hold pass at every corner, with worst setup +0.165 ns and worst hold +0.100 ns.

Nothing else is waived. Magic DRC, illegal overlap, LVS, gate-level tests, and the Tiny Tapeout precheck are still required and are not covered by this decision.

## Why accept

Both failing limits are library-wide defaults in `sg13cmos5l_stdcell_slow_1p08V_125C.lib`, not per-cell characterized values:

```
default_max_capacitance : 0.3;
default_max_fanout : 8;
default_max_transition : 2.5074;
```

Every cell is judged against 8 connections and 0.300 pF, including `buf_4` and `buf_8` outputs, so the rule does not scale with drive strength. The transition limit, which is the library's own bound on edge rate, passes at every corner. The extracted timing uses the real wire resistance and capacitance of these three nets and still passes with positive margin, so their delay is bounded by the same library tables that sign off the rest of the design.

Iterative repair is exhausted. Six targeted passes each cleared their named nets, kept timing and DRC intact, and moved the protection cells onto other loaded nets ([EVAL-053](../evals/EVAL-053-capture-deadline-reset.md#third-targeted-fix-and-the-stopping-point)). The design has 1,826 signal nets at exactly the 8-load limit, and antenna diode placement depends on detailed routing, so there is always another net ready to cross. The last pass raised fanout violations from three to seven.

## Residual risk

A 12-load `buf_1` output may operate outside the load range used to characterize its delay table, so the extracted delay for that net may be optimistic. The risk is limited to timing on those three nets, not to function, and the design holds a timing margin at every corner. If silicon bring-up shows a problem, the fallback is the full re-place with a stricter fanout target that this decision avoids.

## Follow-up

If the schedule allows a rebuild from placement with `MAX_FANOUT_CONSTRAINT=6`, replace this decision. A new decision should supersede it rather than edit it.

Lingga approved this option on 2026-12-05 in response to the `EVAL-053` summary, and chose to start verification on this layout.
