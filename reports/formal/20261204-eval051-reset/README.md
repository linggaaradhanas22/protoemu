# EVAL-051 RTL reset rerun

The source tree matches `c4779f43eb3854a76d77d2bbda67e3b7e4fcec2a`. `formal/` and `scripts/` came from `a96207d`. The run used `bash scripts/formal_reset.sh compose` in `runs/adopted/eval-051/formal-rerun/`. Only the sandbox's compose timeout changed, from 120 s to 600 s.

The `program`, `payload`, and `convergence` prerequisites passed. Boolector passed the composed base case and induction in 94 s. See the [summary](proof-summary.txt) and [status](status). The frontend emitted warnings before model preparation. Yosys `check -assert` reported zero problems on the prepared model used for the proof.

The paired RTL simulation also passed with Icarus 12.0 (seed `1796389851`). See `runs/adopted/eval-051/rtl-rerun/test/results.xml`. That run also passed PS/2 and the core unit test. A separate drive-queue assertion in that run failed and required a test stimulus correction. The reset proof and simulation do not establish a four-state pass on the routed netlist.
