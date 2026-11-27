# Frozen RTL reset rerun

Source: `1e52016`, with RTL unchanged from `1ad975f`. On 2026-11-28, `bash design/evals/EVAL-031/prove_reset.sh .` passed the program, payload, convergence, and composed checks. The composed proof passed the base case and induction in 186 s elapsed (190 s process time). The only proof configuration change was the increase from a 120 s to a 600 s timeout. The raw status came from `test/sim_build/formal/chg019.R4KvMO/proof/status`.

The same RTL also passed `test_reset_state_independence` with seed `1795810695`, with no failures or skips. The simulation result is in `test/sim_build/baseline-reset-rerun/results.xml`.

This evidence applies only to the frozen RTL. Repeat both checks before adopting a different revision.
