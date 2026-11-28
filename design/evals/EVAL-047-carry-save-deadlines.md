# EVAL-047 — Carry-save deadline and timeout sums
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-029 `c4779f4` versus CHG-023 `c32e04f`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-023's worst routed path crosses opcode decode and timing arithmetic before enabling a wait-payload write. Replace two serial additions into `target` with a carry-save stage and a final adder. Form `expiry` from the same carry-save terms instead of waiting for the final target sum. Keep the separate `offset + imm` range check. The arithmetic is still modulo 2²⁴; the issue, retry, and fault conditions stay on the same edges. EVAL-019 tried related arithmetic in a placement-only probe with a stubbed host. This trial measures the full routed design.

```sh
(cd ../protoemu-chg029 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh c32e04f c4779f4
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg029 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration,test_system_ps2
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg029
bash design/evals/EVAL-031/harden.sh c4779f4 chg029 --sta-only
```

Lint passed. The core miter against CHG-023 passed its base case and induction in 9 s. It compares persistent core state, control, and qualified transfer data, not full-chip equivalence.

All four focused simulations passed, including TEST-SYS-012. All 11 contention scenarios matched the frozen pin traces. The candidate worktree records the results in `test/sim_build/chg019-compare-c4779f43eb38/results.xml` (seed `1795871491`). Boolector passed the composed reset proof in 96 s. The status is in `test/sim_build/formal/chg019.Rs6xf0/proof/status`.

The first hardening attempt stopped before routing because Docker Desktop's Linux engine was unavailable. It produced no timing result. After `docker info` reached the server from WSL, the same candidate was restarted with the command above. Extracted timing is pending.
