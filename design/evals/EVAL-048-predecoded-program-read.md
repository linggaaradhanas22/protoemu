# EVAL-048 — Predecode the program-store read address
- Status: running
- Traces to: BLK-PROGRAM, BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-030 `6c02296` RTL versus CHG-029 `c4779f4`
- Model: Icarus Verilog simulation, Boolector, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-029's worst path starts at `host.enabled`, crosses arbitration, and reaches the program-read mux through PC bit 0. Test a two-stage read with a shared one-hot decode for the low four PC bits and another for the high three bits. Keep the write port and registered fetch response unchanged, including the last instruction held on idle or fault. Compare fetch and execute slack, area, and electrical limits.

```sh
(cd ../protoemu-chg030 && bash scripts/lint.sh && bash scripts/formal_reset.sh store)
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg030 \
  COCOTB_TEST_MODULES=test_blocks,test_issue_core,test_contention,test_integration,test_system_ps2
CONVERGENCE_TIMEOUT=180 bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg030
bash design/evals/EVAL-031/harden.sh 6c02296 chg030 --sta-only
```

Lint and the standalone store freshness proof passed. Boolector proved freshness in 6 s. The candidate worktree is at `b68c1a7`, which adds only the previously checked store proof harness correction to `6c02296`.

All six focused simulations passed, including program-store visibility at all 128 addresses and the PS/2 receiver (TEST-SYS-012). All 11 contention scenarios matched the frozen pins. The candidate worktree records the simulation results in `test/sim_build/chg019-compare-b68c1a7ffa7e/results.xml` (seed `1795873740`).

The first convergence job hit its 30 s limit while Yosys was building the AIG, before ABC ran. The retry changed only that limit to 180 s. ABC passed the convergence check in 87 s, and Boolector passed the composed reset proof in 136 s elapsed. Both results are under `test/sim_build/formal/chg019.QOtR8R/` in the candidate worktree. These checks establish reset independence, not equivalence to frozen RTL. Extracted timing is pending.
