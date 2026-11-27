# EVAL-034 — Model next-cycle core wait predicates
- Status: done
- Traces to: BLK-CORE, BLK-TIMER, BLK-DRIVE, SPEC-PHY-001
- Compares: Current-cycle predicates in CHG-020 `7a44efc` versus a one-edge lookahead
- Model: Standalone Python checker in this evaluation's commit. No RTL or physical timing changes.

## Register cut

EVAL-033 traced all 1,000 failing paths in the capped report through the core wait-target comparisons. The proposed cut registers `pending_future` and `guard_hit` for each context. The scheduler still checks current drive credit, capture and FIFO readiness, and safe controls. The initial instruction checks (`target_future` and `WAIT_TO` expiry) stay unchanged.

At edge N, compute predicates for the counter's value after the edge. For a held wait, compare the stored target with that value. For a newly installed `DRIVE` or `GUARD`, compare the incoming target instead. Apply the same write priority as `wait_target`. A first deadline one cycle away must already compare equal after installation. `CAPTURE`, `GET`, and `PUT` do not use these predicates. Reset, flush, fault cleanup, and launch clear the wait kinds, so stale bits cannot affect a new wait. Keep `guard_open` sticky even when the issue boundary is closed.

A successfully installed `DRIVE` or `GUARD` has current modular distance between 1 and `2^23 − 1`. After one timer step the distance lies between 0 and `2^23 − 2`. For these new waits, an equality check with the next timer value supplies both predicates: `hit` is equality and `future` is its inverse. Held waits still need a full modular comparison. For example, a held distance of `2^23` becomes future on the next step. Do not use the incoming shortcut for a held wait or an unqualified write.

## Reproduce and results

```sh
python3 design/evals/EVAL-034/check_wait_lookahead.py
```

| Counter width | Held-target checks | Legal new-target checks | Coverage |
|---|---:|---:|---|
| 4 bits | 256 | 112 | All timer and target pairs |
| 8 bits | 65,536 | 32,512 | All timer and target pairs |
| 24 bits | 16,440 | 6,165 | Wrap and half-range offsets at seven fixed and 2,048 seeded epochs |

All comparisons passed. Eight paired scheduler traces also matched their expected outcomes on all 22 edges. See the [raw results](EVAL-034/model-results.txt).

- A full queue retires two slots at `0xFFFFFF` and admits a retry on that edge. The replacement updates the modeled pads at `0x000000`.
- A new guard can retire on its first eligible edge. A guard hit during a busy edge stays recorded until issue resumes.
- A newly ready FIFO can win arbitration on the guard-hit edge without losing that guard hit.
- A newly installed drive wait expires at its deadline even when a slot frees that edge. It issues no request. The existing due update still occurs on the fault-detection edge. The next edge releases the pads and suppresses a due update.
- `STOP`, deselect, and reset suppress a due update and a waiting context on the modeled safe edge. Launch then starts with no waits or queued updates.

The model compares two variants of the same reduced scheduler. It abstracts instruction execution, takes synchronized host safe inputs as given, and models pad update masks and enables rather than pad data or electrical behavior. It does not prove RTL equivalence or measure timing.

## Recommendation

If Lingga approves [CHG-021](../changes/CHG-021-core-wait-lookahead.md), prototype this cut on a separate branch based on CHG-020. Check exact edges with directed tests and the frozen pin comparison. Then use routed STA to check the timer increment or target generation into the new registers, the late wait-write select, and the register outputs through issue. Compare against both CHG-019 and CHG-020. Do not infer closure from the model. Keep TASK-092 deferred.
