# EVAL-032 — Trace the drive deadline comparison into issue
- Status: done
- Traces to: SPEC-PHY-001, BLK-DRIVE, BLK-CORE, BLK-CAPTURE, BLK-TIMER
- Compares: CHG-019 routed slow-corner paths and a one-edge lookahead model
- Model: LibreLane routed candidate `52fd92d`; standalone Python queue recurrence

## Routed evidence

The shared prefix of the worst paths is slot 0's `due_at == cycle` comparison, not a comparison inside the capture block. In the routed netlist, gate `_35839_` takes timer bit 4 (aliased as `capture.cycle[4]`) and `drive.due_at[0][4]`. Gate `_35881_` takes the same pair's bit 0. Their reduction paths converge at `_35888_/X`. The slot 0 equality feeds same-edge slot availability and `drive_credit`. The core uses that credit to choose a runnable context, which can select a different register, payload operation, or timed request. That dependency explains why the comparison is on paths to the host FIFO, core register file, and both I/O blocks.

| Destination | Reported violating paths through `_35888_/X` |
|---|---:|
| Host | 278 |
| Core | 360 |
| Drive | 149 |
| Capture | 97 |
| Total | 884 |

These are paths in the report capped at 1,000, not unique endpoints or a prediction of how many violations the change would eliminate. The worst setup remains −3.072 ns. The long path includes logic after the equality result and extensive buffering, so replacing the comparison does not establish closure.

```sh
run="$HOME/protoemu-chg019.CyAASO/runs/chg019"
python3 design/evals/EVAL-032/trace_detail.py \
  "$run/55-openroad-stapostpnr/nom_slow_1p08V_125C/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-032/check_due_lookahead.py
```

## Proposed cut

Test one registered deadline-match bit per drive slot on an isolated branch. Before edge N, compare both the held deadline and the incoming deadline with the counter's next value, in parallel. At edge N, use the incoming match if that slot takes a request; otherwise use the held match. The bit must represent the **post-edge** slot for the next cycle. Qualify it with live state and flush so the existing pad update and same-edge credit occur on the same edges as before.

The one-slot model passed 65,536 exhaustive 4-bit cases and 8,192 selected 24-bit cases, including wrap and next-cycle admission. It checks the recurrence, not the four-slot RTL, contention behavior, or physical timing. An RTL trial must test replacement on the retirement edge, multiple simultaneous due slots, minimum lead time, flush, fault, and wrap. Examine whether the incoming-deadline comparator or the late allocation select becomes a new critical path. See [CHG-020](../changes/CHG-020-drive-due-lookahead.md).
