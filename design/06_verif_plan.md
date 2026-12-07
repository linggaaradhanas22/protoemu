# 06 — Verification plan

How each level of the V is checked. TEST items live in this file.

## Levels

| V-level (left) | Test level (right) | Test ID | Typical tools |
|---|---|---|---|
| REQ | acceptance | `TEST-ACC-NNN` | Check the submission artifacts and demonstrate required behavior. Save review records, simulation results, or precheck reports. |
| SPEC | system | `TEST-SYS-NNN` | Run the full chip with a host and independent protocol models. Record decoded data and timing. Use static timing reports and formal proofs where specified. |
| ARCH / DEC | integration | `TEST-INT-NNN` | Use cocotb to check interactions between blocks during program load and execution. Compare observable behavior with the reference model. |
| BLK | unit | `TEST-UNIT-NNN` | Use cocotb and SymbiYosys to check block behavior, boundary cases, and invariants. |

## Methods we plan to use
- **Reference model comparison**: the chosen architecture's Python model and the RTL run the
  same program; pin activity must match cycle by cycle (see `models/README.md`).
- **Random programs**: random legal instruction streams compared against the reference model.
- **Protocol checks**: real UART/SPI/I2C/... programs against protocol models (bus-functional
  models in cocotb).
- **Formal** (SymbiYosys): FIFOs, counters, no unwanted `uio_oe`, deterministic timing.
- **Gate-level simulation**: the same tests on the hardened netlist (`scripts/gl_sim.sh`).
- **Coverage**: every instruction × condition × stall case; every pin-mapping corner.

## How to write a TEST
- `- Level:` unit / integration / system / acceptance.
- `- Verifies:` the SPEC, BLK, REQ, ARCH or DEC it checks.
- `- Run:` the cocotb test function name(s) for simulation (the checker matches these with
  `test/results.xml`). For a review or external tool, record the procedure and evidence in the item text.
- Status: `planned` → `written` → `passing` / `failing`. Only set `passing` after running it.
- Text: what is stimulated, what is checked, pass criterion.

Example:

```markdown
### TEST-SYS-000 — UART TX baud accuracy
- Status: planned
- Level: system
- Verifies: SPEC-UART-001
- Run: test_uart_tx_baud
Load the UART TX example program, send 0x55 at each listed baud rate, measure every TX edge.
Pass: all bit periods within ±1.0 %.
```

---

## Acceptance tests

### TEST-ACC-001 — IHP process and template
- Status: passing
- Level: acceptance
- Verifies: REQ-RULE-001
Check the template origin in the submission's history or provenance record.
Check the hardening report for the process used to produce the submitted GDS.
Pass if the submission starts from the Tiny Tapeout IHP Verilog template's `main` branch and uses `sg13cmos5l`.

[Evidence](../reports/submission/20261207_chg031/README.md): the initial commit `e740481` contains `src/project.v`, `test/Makefile` and `info.yaml` byte-identical to `TinyTapeout/ttihp-verilog-template` `main` at `3b87b05`. Every recorded build uses LibreLane with PDK `ihp-sg13cmos5l` at revision `89d42ee6`, and `info.yaml` declares `ihp-sg13cmos5l` through the workflows and clock target.

The workflow pin in [TASK-135](../reports/harden/20261207_chg031_ci/README.md) keeps the IHP PDK and the pinned LibreLane image for the delivered GDS.

### TEST-ACC-002 — Tiny Tapeout tile budget
- Status: passing
- Level: acceptance
- Verifies: REQ-RULE-002
Check `project.tiles` in `info.yaml` and compare the final GDS boundary with the flow's assigned slot.
Pass if the setting is `8x4` and the final layout, including any SRAM macros, fits that slot.
If the design uses SRAM macros, also check that the layout with the macros passes precheck.

[TASK-130 evidence](../reports/precheck/20261205_chg031/README.md): `info.yaml` sets `8x4`, and Tiny Tapeout's boundary check matched the exact `chg031-final` GDS to the IHP slot DEF. The boundary is 1,724.16 × 710.64 µm; there are no SRAM macros. Recheck if the GDS changes.

### TEST-ACC-003 — Tiny Tapeout port interface
- Status: passing
- Level: acceptance
- Verifies: REQ-RULE-003
Compare the top-level RTL ports and documented pinout with the Tiny Tapeout template.
Pass if the project uses only the 8 dedicated inputs, 8 dedicated outputs, 8 bidirectional pads, `clk`, and `rst_n`.
At the RTL boundary, check the directions and widths of `ui_in`, `uo_out`, `uio_in`, `uio_out`, and `uio_oe`.
Check that `ena` is the standard wrapper input and that the project uses no analog pads.

TASK-130 compared candidate RTL `7dd55ca` and `main` `794337c` against the original template wrapper (`e740481`). Port names, widths, and directions match. Checked all 24 digital pin labels against `info.yaml`, the datasheet, and the pad adapter. No analog pins are declared or exposed.

### TEST-ACC-004 — Demo board I/O and Pmod parts
- Status: planned
- Level: acceptance
- Verifies: REQ-RULE-007
Compare each documented connection with the demo board schematic and the electrical limits of the connected parts.
Check the allowed voltages, logic levels, and drive direction for each connection.
Pass if each connection works with the board's 3.3 V I/O and the docs list all external parts and their Pmod connections.

### TEST-ACC-005 — GDS build and precheck
- Status: passing
- Level: acceptance
- Verifies: REQ-RULE-008
Run the Tiny Tapeout hardening flow from the submission commit. Run precheck on the resulting GDS.
Pass if the build produces the GDS without errors and all required precheck checks pass for that artifact.
Record the commit, flow version, and precheck report.

[TASK-135 evidence](../reports/harden/20261207_chg031_ci/README.md): the scripted flow built GDS `6584079d8b1e6c6412fcd4b2bafe45bd36bc7bd7a5d6b15a8acc9024b27cac65` from source commit `9faf831`, whose `src/` and `info.yaml` are identical to `136d108`. All 10 prechecks passed on that exact file with zero DRC markers. Recorded: LibreLane `3.1.0.dev4`, tt-support-tools `53ac72e`, IHP PDK `89d42ee6`, and the [precheck report](../reports/harden/20261207_chg031_ci/ci-precheck-results.xml). This was a local run of the workflow's build script, not a GitHub Actions run.

[Local precheck](../reports/precheck/20261205_chg031/README.md) also passed on the earlier archived `chg031-final` GDS.

### TEST-ACC-006 — Public source release
- Status: passing
- Level: acceptance
- Verifies: REQ-RULE-009
Clone the submission commit without repository credentials. Check the files against the design file list and license notices.
Pass if anyone can retrieve all design files from the public repository under the documented open-source terms at submission.

TASK-137 verified anonymously: `git clone --depth 1 https://github.com/linggaaradhanas22/protoemu.git` succeeded without credentials at `f732d76`. The clone contains the RTL, cocotb tests, design records, write-up, datasheet source, `LICENSE`, and the precheck report. The repository is public and the [license](../LICENSE) is the template's Apache-2.0 text.

### TEST-ACC-007 — Submission deadline
- Status: planned
- Level: acceptance
- Verifies: REQ-RULE-010
Check the organizer's submission confirmation for the complete entry.
Pass if the recorded submission time meets the organizer's cutoff for January 18, 2027.

### TEST-ACC-008 — Concurrent UART and SPI
- Status: passing
- Level: acceptance
- Verifies: REQ-PROTO-004
- Run: test_concurrent_uart_spi
On one loaded configuration at 60 MHz, receive consecutive UART frames at 115200 baud while the chip runs two-byte mode-0 SPI exchanges at 1 MHz. Use independent UART and SPI fixtures on distinct pins. Place at least two complete SPI exchanges within the UART stream, each overlapping a UART data-bit transition.
Pass if the UART receives the full byte sequence exactly once and in order, both SPI directions exchange the expected bytes, and the SPI timing and UART stimulus remain within their baseline limits. Do not pause a protocol or reload the chip to switch between them.

TASK-138 evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_concurrent_uart_spi` passed in 570.7 µs of simulated time. One image ran UART receive on pad 6 at 115200 baud and two 16-bit SPI mode-0 exchanges on pads 0–3 at 1 MHz, with no reload between them. The UART checker accepted all three bytes exactly once in order, the SPI checker matched both directions, and the minimum SPI half-period margin was 1 clock. Both SPI exchanges overlapped UART data-bit transitions.

### TEST-ACC-009 — Controller and target roles
- Status: planned
- Level: acceptance
- Verifies: REQ-PROTO-005
- Run: test_spi_i2c_target_roles
Use the SPI and I2C baseline controller tests as evidence for the outgoing roles. In separate runs, use independent external controllers to exercise the chip as a target.
- SPI: Exchange two distinct bytes in each direction under one chip-select assertion. Use modes 0 through 3 at 100 kHz and 1 MHz. Check that the chip releases MISO when it is not selected.
- I2C: Use 100 and 400 kHz. Write and read multiple bytes at the chip's 7-bit address, including a repeated-START read. Check that the chip ACKs its address, ignores an unmatched address, and releases SDA after the controller NACKs the final read byte.

Pass if the baseline controller tests pass and the target cases match the expected data, timing, and bus ownership. UART transmit and receive are already covered by their system tests and do not have separate controller and target roles.

### TEST-ACC-010 — Submission repository contents
- Status: planned
- Level: acceptance
- Verifies: REQ-DEL-001
Check out the candidate submission commit. Resolve any versioned artifacts using the repository's documented retrieval steps.
Pass if the checkout contains the RTL and test sources, and the repository supplies the final Tiny Tapeout GDS and passing precheck report. Verify that the report refers to the delivered GDS using the artifact hash or recorded build ID. Reuse the build and precheck evidence from `TEST-ACC-005` when it matches the candidate.

The checkout contains the RTL and test sources. The GDS is 32 MB, so it is delivered as the workflow's `tt_submission` artifact rather than committed. The workflow has not run yet, so this check stays planned.

### TEST-ACC-011 — Architecture and programming documentation
- Status: passing
- Level: acceptance
- Verifies: REQ-DEL-002
Compare the documentation with the release RTL and toolchain. Check the architecture overview, visible resources, instruction set or equivalent programming model, pin behavior, and loader interface.
Pass if a reviewer can follow the documented steps to build, load, and run a baseline example with the expected result without undocumented commands or settings.

TASK-136 audit:

- `sw/build.py` produced all eight example images with no undocumented step, and `sw/asm.py` produced the documented UART image with 15 words.
- The `sw/README.md` opcode table matches the `issue_core.v` localparams for all 28 opcodes.
- The pin table in the datasheet matches `info.yaml` (checked in `TEST-ACC-003`).
- The [BLK-HOST](../design/05_microarch/BLK-HOST.md) record documents the command, reply and recovery contract used by the loader.
- The quick start in the [README](../README.md) and the [datasheet](../docs/info.md) runs the pin-only smoke test, which passed on RTL.

The documented board path is not verified; `TEST-ACC-004` covers the wiring and electrical checks.

### TEST-ACC-012 — Design and verification write-up
- Status: passing
- Level: acceptance
- Verifies: REQ-DEL-003
Review `WRITEUP.md` against the architecture decisions, verification plan, and reports. Check that it explains the design choices, how the checks were run, their results and limitations, and any new techniques or flows used.
Pass if the write-up covers those topics and each claimed verification result points to evidence for the stated revision.

TASK-136 reviewed the built PDF against the records and corrected two stale claims:

- The title block named the wrong process. It said `IHP SG13G2`; the project is built on `ihp-sg13cmos5l`.
- The limits paragraph said Tiny Tapeout precheck was still open, and the reproduction section described only the base flow. Both now state the passing precheck and the script that rebuilds the repaired GDS.

Checked against the records: the DEC-001 scores, the EVAL-051 and EVAL-053 statements, Table 2's 1.225 mm² footprint, 1.208 mm² core, 0.690 mm² standard-cell area, +0.165 ns setup, +0.100 ns hold, the three DEC-006 fanout items, and the four-case gate-level replay. All match. The rebuilt PDF has 6 pages, no LaTeX errors and no overfull boxes. The AI-use section is `TEST-ACC-013`.

### TEST-ACC-013 — AI use disclosure
- Status: planned
- Level: acceptance
- Verifies: REQ-DEL-004
Compare the AI use section in `WRITEUP.md` with the project journal. Ask Lingga to check the account of the work and decisions.
Pass if the section identifies the AI tools used, describes what they produced or checked, and distinguishes AI work from human decisions and review.

### TEST-ACC-014 — Final gate-level regression
- Status: passing
- Level: acceptance
- Verifies: REQ-DEL-005
- Run: test_final_gate_level_regression
Run `bash design/evals/EVAL-053/acceptance.sh` with the final gate-level netlist from the submitted hardening run. Exercise host load and reload and the UART, SPI, and I2C baseline functional cases. Run the reset simulation without the formal proof. Use the same external fixtures and pass criteria as for the corresponding RTL simulations.
Pass if every required case runs and passes on the final netlist, with no skipped required case. Save the netlist identifier, command, log, and results. This check does not replace the routed static timing review in `TEST-SYS-001`.

`test/test_gate_acceptance.py` drives only external pins, so it runs on a netlist without hierarchical probes. It builds the released images with `sw/build.py` and loads each one through the real loader at 1 MHz. It checks a power-up reset, a reset with a pad held at `DONE`, and a reload between images. The module is outside the default RTL module list.

The G6 replay failed during SPI on an unknown pad value. The earlier `chg031c` and [89-buffer](evals/EVAL-053-capture-deadline-reset.md#extracted-89-buffer-route) replays are diagnostic only.

The [accepted CHG-031 route](evals/EVAL-053-capture-deadline-reset.md#accepted-layout-and-verification) passed UART TX, SPI, I2C and UART RX. The [stored result](../test/gate-acceptance/results.xml) and [input hashes](../test/gate-acceptance/inputs.sha256) apply to `chg031-final`: the logical netlist SHA-256 matches the [layout manifest](evals/EVAL-053/chg031-final-layout.sha256). This pass applies only to the exact archived netlist. If the submission uses a different netlist, rerun the test before carrying this pass forward.

### TEST-ACC-015 — Traceability audit
- Status: passing
- Level: acceptance
- Verifies: REQ-GOAL-002
Regenerate `design/trace.md` for the candidate submission. Compare the RTL files and runnable tests with the `BLK` and `TEST` records. Review the traceability explanation in `WRITEUP.md`.
Pass if every RTL block and each project test has a valid path to an agreed requirement, the checker finds no errors or suspect items, and the write-up shows a real trace from requirement to result.

TASK-136 audit on `main` at `470d049`:

- Every file in `src/` names its `BLK` ID in its header, and every block has at least one unit test.
- All 32 cocotb test functions carry a `TEST-*` ID in the docstring, and each ID matches the `Run:` field of its record. Three `Run:` names are unimplemented: the `TEST-SYS-000` format example, plus `TEST-ACC-008` and `TEST-ACC-009`, which are still planned.
- `check_trace.py` reports zero errors and no `suspect` items. Its two warnings are the recorded history of TASK-021 and TASK-023 pointing at the replaced DEC-002.
- The [write-up](../writeup/protoemu-writeup.tex) describes the V-model, links the records and shows how checks map to results.

The audit is only as strong as the open tests. `TEST-ACC-008`, `TEST-ACC-009` and the board checks are still planned.

### TEST-ACC-016 — RTL freeze date
- Status: planned
- Level: acceptance
- Verifies: REQ-GOAL-005
Check the dated freeze record for the final RTL revision and compare that revision's RTL with the submitted RTL. Use the freeze record date, not the date of an earlier test snapshot used for `SPEC-PROG-002`.
Pass if Lingga recorded the final RTL freeze no later than January 10, 2027, and the submission uses that RTL unchanged.

## Conditional acceptance checks for Could items

These checks apply only to features selected for submission. The G7 checker requires every registered acceptance test to pass, so add a numbered test when Lingga selects a feature and approves its scope. A deferred feature is not verified.

| Requirement | Acceptance check if selected |
|---|---|
| `REQ-PROTO-006` | Complete the agreed low-speed USB transaction with an independent peer. Match the expected packets and timing. Document which parts of line coding, CRC, and clock recovery run on-chip. |
| `REQ-PROTO-007` | Exchange the agreed 10BASE-T test frames with a reference peer through the documented Pmod. Check payload, frame integrity, and timing. |
| `REQ-PROTO-008` | Run the agreed transaction for each selected protocol from JTAG, SWD, PS/2, and CAN. Check both decoded data and pin timing against an independent peer or monitor. Record any options not selected. |
| `REQ-DEL-006` | Open the submitted demo video and check that it shows what runs on the chip or in simulation and labels the setup correctly. |
| `REQ-GOAL-003` | Build the release design for the selected FPGA and run the documented demo with real peripherals. Check expected input and output on the board. |
| `REQ-GOAL-004` | Use the documented host interface to inspect named state and issue one step in a known program. Check that the step advances the documented unit of execution and that the chip is paused again afterward. |

## System tests

Records are listed in test ID order. The IDs do not prescribe a run order.

### TEST-SYS-001 — Routed timing at the board clock
- Status: passing
- Level: system
- Verifies: SPEC-PHY-001
- Run: test_routed_timing
Check that `project.clock_hz` is `60000000` and the timing constraint for `clk` is no longer than 50/3 ns.
Review the final setup and hold reports at each corner required by the shuttle flow.
Pass if all required corners have nonnegative setup and hold slack and no synchronous path lacks an intended timing constraint.

The adopted EVAL-051 layout passed `test_routed_timing`. The effective `clk` period was 16.666599 ns at all three corners. Worst setup was +0.138058 ns and worst hold was +0.102037 ns. No timing violations or `check_setup` diagnostics were reported. See the [canonical report](../reports/harden/20261204_eval051/README.md) for the layout hashes, clock reports and command.

Baseline history: [EVAL-027](evals/EVAL-027-routed-timing.md) failed at −4.054 ns setup (1177 endpoints) and −0.0097 ns hold. [EVAL-028](evals/EVAL-028-async-reset-timing.md) fixed hold but failed setup at −4.786 ns (1167 endpoints). These results do not apply to the adopted layout.

TASK-100 corrected the footprint assertion to check the IHP 8×4 die dimensions. The same frozen report clears that check and still fails on −4.786 ns slow-corner setup. The timing requirements and assertions are unchanged.

TASK-131 switched the current timing regression to the [CHG-031 timing evidence](../reports/harden/20261205_chg031/README.md). The unchanged assertions passed on `main` with the hash-verified `chg031-final` evidence: +0.164674 ns worst setup and +0.100439 ns worst hold, with no `check_setup` diagnostics. G6 retains its original EVAL-051 evidence.

### TEST-SYS-002 — Reset from different prior states
- Status: passing
- Level: system
- Verifies: SPEC-RST-001
- Run: test_reset_state_independence
- Proof: reports/formal/20261204-eval051-reset/status
Run cold-start and warm-start cases at 60 MHz. Use two different legal programs to reach distinct states before warm reset.
Hold `rst_n` low for four rising edges. Apply the same pin inputs and host transactions to each case after release.
Pass if the output enables, driven pin values, and host responses are known and identical for the checked sequence.
For the formal check, start two copies from independent arbitrary states with the same inputs.
Check that their observable behavior matches after reset for every common legal input sequence.

RTL simulation passed at 60 MHz with 1 MHz host SPI. The cold instance and two warm states (held pads with a reply pending, and an active program with a queued drive, armed capture and partial request) matched on every checked clock from reset edge four through reload, execution and `STOP`. Run the simulation with `bash scripts/sim.sh COCOTB_TEST_FILTER=test_reset_state_independence`.

`bash scripts/formal_reset.sh convergence` proved that all output pins are zero immediately after the fourth reset clock. `bash scripts/formal_reset.sh bounded` passed all 12 steps, including the first four reset clocks. The initial `unbounded` and `guided` attempts timed out without a counterexample.

The `program`, `store`, and `payload` tasks passed by induction. The loader proves that the published word count fits within the prefix it has rewritten since reset. The store uses that guarantee to prove that every valid instruction response returns the last post-reset write to its address. Both payload contexts prove that readable entries were written since reset or clear, including ingress entries exposed by a staged commit.

`bash scripts/formal_reset.sh compose` passed the base case and temporal induction with Boolector. The proof uses the independently proven loader and FIFO invariants and compares live state at the block boundaries. Both complete RTL copies start in independently arbitrary states and share only external inputs and reset timing. The proof establishes equality of `uo_out`, `uio_out`, and `uio_oe` from the fourth reset clock onward for any common digital input sequence, with no bound on its length. It does not cover analog effects or routed timing.

TASK-094 reran the unchanged RTL: the reset simulation and the composed proof's base case passed, but induction hit the 120-second limit without a counterexample.

TASK-100 reran the unchanged proof with a 600 s limit on frozen RTL `1ad975f`. Boolector passed the base case and induction in 186 s. The paired reset simulation also passed. See the [run record](../reports/formal/20261128-frozen-reset/README.md). Rerun both checks on any adopted RTL.

TASK-118 reran the proof and paired simulation on the adopted `c4779f4` RTL. All prerequisites passed. Boolector passed the composed base case and induction in 94 s. See the [adoption rerun](../reports/formal/20261204-eval051-reset/README.md).

TASK-131 reran the paired reset simulation successfully on `main`. Its RTL and formal harness match `7dd55ca`, which [passed the CHG-031 composed proof](evals/EVAL-053/chg031-reset-proof.txt).

### TEST-SYS-003 — Reload without retained state
- Status: passing
- Level: system
- Verifies: SPEC-RST-002
- Run: test_reload_without_retained_state
Load and run program A at 60 MHz. Check its expected pin output to confirm that A ran.
Start a fresh DUT to model power loss. Apply reset, then load and run program B through the documented host interface.
Pass if B loads without saved chip state and produces its expected pin output, which differs from A's.
Toggling `ena` alone does not model this test's power loss.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_reload_without_retained_state`. At 60 MHz with 1 MHz host SPI, program A drove pad 0 high and left an unread reply. Program B loaded on a separate instance that had never been clocked or reset. It sampled pad 3, drove and released open-drain pad 6, drove pad 5 high, and returned its own sample exactly once. Both pin traces matched the reference model clock by clock.

### TEST-SYS-004 — UART TX framing and bit periods
- Status: passing
- Level: system
- Verifies: SPEC-UART-001
- Run: test_uart_tx_framing
Load the UART TX example and send consecutive `0x55` bytes at each listed rate. Measure the bit periods between transitions, including the stop-to-start transition.
Send `0x80` and `0x01` to check bit order. Pass if an independent UART monitor decodes the expected bytes and all measured periods meet the tolerance.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_uart_tx_framing` passed at all five rates. Each run loaded the image and payload over 1 MHz SPI and transmitted `55 55 55 80 01` on pad 5. The UART monitor decoded all five frames, including start, stop and LSB-first order. The TX value and enable matched the G4 model on every checked clock. The pad held idle high in `DONE` and released on `STOP`.

| Baud | Bit period (60 MHz clocks) | Absolute error |
|---:|---:|---:|
| 9600 | 6250 | 0% |
| 19200 | 3125 | 0% |
| 38400 | 1562 | 0.032% |
| 57600 | 1042 | 0.032% |
| 115200 | 521 | 0.032% |

The monitor measured 30 single-bit intervals per rate, including stop-to-start transitions. These results are for RTL simulation, not board or routed timing.

### TEST-SYS-005 — UART RX baud mismatch and start phase
- Status: passing
- Level: system
- Verifies: SPEC-UART-002
- Run: test_uart_rx_tolerance, test_uart_rx_readn_stream
At each listed rate, use an independent UART source to send `0x00`, `0xFF`, `0x55`, `0xAA`, `0x80`, and `0x01` without extra idle bits.
Sweep peer baud error from −2% to +2% in 0.5 percentage point steps. Sweep the initial start edge in steps of one sixteenth of a `clk` period, including just before and after a clock edge.
Pass if the receive output contains exactly the expected sequence for every case.
At 115,200 baud, send a continuous 64-byte stream while the host drains with four-word `READN` at 1 MHz SCK (DEC-005). Pass if every byte arrives once and in order with no receive stall.

RTL evidence: `test_uart_rx_tolerance` passed all 810 cases in Verilator: five baud rates, nine baud errors from −2% to +2%, and 18 start phases (16 evenly spaced phases plus 1 ps before and after the sampling edge). Each case returned all six bytes in order with no extra word. `test_uart_rx_readn_stream` passed in Icarus: all 64 consecutive bytes arrived exactly once at 115,200 baud while the host issued reads of up to four words at 1 MHz SCK. The egress FIFO never filled. The RX pad remained an input throughout both tests.

### TEST-SYS-006 — SPI mode and rate matrix
- Status: passing
- Level: system
- Verifies: SPEC-SPI-001
- Run: test_spi_mode_matrix
Run each of the four modes at both rates with an independent target model. Send two bytes in each direction under one chip-select assertion. Use different asymmetric data in the two directions.
Pass if both directions receive the expected bytes and the pin trace meets the idle polarity, sample edge, clock timing, and chip-select criteria.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_spi_mode_matrix` passed all eight cases. Each case sent `0x96 0x4B` on MOSI and received `0x3A 0xD2` on MISO in one chip-select assertion, with 32 SCLK edges and exactly 16 sampling edges. The independent SPI target checked MOSI on the sampling edges and returned the expected reply bits. The monitor confirmed idle polarity before chip select and after the last edge, chip select enclosing the clock, and no data-edge sampling. Every active half-period was exactly nominal, so each had the full one-clock allowance available; the minimum reported margin was 1 clock. Pad transitions and capture times matched the G4 reference at both rates.

| Mode | SCLK idle | Sampling edge | 100 kHz | 1 MHz |
|---|---|---|---|---|
| 0 | Low | First (rising) | Pass | Pass |
| 1 | Low | Second (falling) | Pass | Pass |
| 2 | High | First (falling) | Pass | Pass |
| 3 | High | Second (rising) | Pass | Pass |

The same monitor rejects a deliberately wrong mode or a half-period changed by two clocks, so the pass is not vacuous. These results are for RTL simulation, not board or routed timing.

### TEST-SYS-007 — I2C timing and open-drain drive
- Status: passing
- Level: system
- Verifies: SPEC-I2C-001
- Run: test_i2c_bus_timing
Connect an I2C target model and resolve SDA and SCL with ideal pull-ups. Run unstretched traffic in both modes.
Include consecutive transactions and a repeated START. Measure every applicable interval in the timing table at the resolved signals.
Pass if all measured intervals meet the limits and the chip never drives either line high.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_i2c_bus_timing` passed four cases: Standard and Fast mode, each as a STOP followed by a new START and as a repeated START. The independent target acknowledged every byte and returned `0x3A 0xD2`; the controller reported success. The monitor checked each row of the table at the resolved bus signals, including the 95–100 kHz and 380–400 kHz bit-rate windows, low and high minima, setup and hold times, and bus-free time after STOP. No DUT write drove either line high; the chip only pulled low or released.

| Mode and shape | SCL rate | Shortest SCL low | Shortest SCL high | Tightest table margin |
|---|---:|---:|---:|---:|
| Standard, STOP then START | 97.9 kHz | 310 clocks (5.17 µs) | 303 clocks (5.05 µs) | 13 clocks |
| Standard, repeated START | 97.9 kHz | 310 clocks (5.17 µs) | 303 clocks (5.05 µs) | 13 clocks |
| Fast, STOP then START | 392.2 kHz | 94 clocks (1.57 µs) | 59 clocks (0.98 µs) | 3 clocks |
| Fast, repeated START | 392.2 kHz | 94 clocks (1.57 µs) | 59 clocks (0.98 µs) | 3 clocks |

The same monitor rejects Fast-mode traffic under Standard-mode limits and rejects a trace that claims stretching without any. Pad transitions and capture samples matched the G4 reference. Pull-up rise time is ideal in simulation; board rise and fall times remain part of the electrical checks.

### TEST-SYS-008 — I2C read/write and ACK handling
- Status: passing
- Level: system
- Verifies: SPEC-I2C-002
- Run: test_i2c_transfers
At both rates, run a multibyte write, a multibyte read, and a write followed by a repeated-START read. Inject an address NACK and a nonfinal write-byte NACK in separate trials.
Pass if successful transfers match the expected data and START/STOP sequence. Check that the controller ACKs each nonfinal read byte and NACKs the last one.
In each injected NACK trial, require STOP and a reported failure before the controller sends any further byte.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_i2c_transfers` passed all eight cases at 100 kHz and 400 kHz. The target acknowledged the address and data, received `0x96 0x4B`, and returned `0x3A 0xD2`; the controller reported success and pushed both results. The write-then-read case used a repeated START with no intervening STOP, and the separate case used STOP then a new START. In both, the controller acknowledged each nonfinal read byte and NACKed the last one before STOP.

| Trial | Standard 100 kHz | Fast 400 kHz |
|---|---|---|
| Multibyte write then STOP, multibyte read | Success, `0x3A 0xD2` | Success, `0x3A 0xD2` |
| Write then repeated-START read | Success, `0x3A 0xD2` | Success, `0x3A 0xD2` |
| Address NACK | STOP, failure reported, one result word | Same |
| Nonfinal data-byte NACK | STOP after the NACKed byte, failure reported, one result word | Same |

The monitor counted the clocks after each byte, so a NACK trial fails if the controller sends another byte or omits STOP. It also rejects a wrong read value or a claimed success after a NACK. Pad transitions and capture samples matched the G4 reference.

### TEST-SYS-009 — I2C clock stretch
- Status: passing
- Level: system
- Verifies: SPEC-I2C-003
- Run: test_i2c_stretch
At both rates, have the target stretch SCL during a data bit and an ACK bit. Repeat with 1 µs, 5 µs, and 10 µs holds after controller release.
Pass if the controller waits for each delayed SCL rising edge, preserves the required high time, and finishes with the expected data and ACK sequence.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_i2c_stretch` passed six combined write/read cases: 1 µs, 5 µs, and 10 µs holds at 100 kHz and 400 kHz. In each, the target held SCL low at the ninth and seventeenth clock, exactly where the controller releases it, and the transfer still returned `0x3A 0xD2` with the expected ACK sequence. The monitor checks the stretch position, its duration, and that the controller's next high phase is not shortened.

### TEST-SYS-010 — RP2350 load, start, and reload
- Status: passing
- Level: system
- Verifies: SPEC-HOST-001
- Run: test_host_load_start_reload, test_host_timeouts_and_recovery
Drive the documented RP2350 SPI0 transactions at a 60 MHz chip clock. For each baseline image, measure from its first load transfer to the complete-image reply after `COMMIT`. Confirm that `READY` alone is not a complete-image indication. Issue a separate `START` and check the expected result.
In a separate trial, send only part of an image and stop before completion. Check that the host observes no successful load indication and that the image does not execute. Reset and load a full image.
Repeat the full load and start after a cold restart that models deselection and reselection. Use two images with different pin behavior to check that the second run uses the new image.
Pass if each full load reports success within 1 s, starts on request, and runs the expected image without relying on prior state.
Force the request-frame, reply-ready and reply-frame timeouts from BLK-HOST in separate runs. Check that the driver aborts without automatically replaying a command. Hold `READY` high through the reset recovery deadline and check that the driver reports recovery failure. With a qualified reset, check that a fresh load works and protocol traffic resumes only on an explicit `START`.
Use 1 MHz SCK (DEC-005). Repeat the load once at 500 kHz as the fallback rate.

RTL evidence: `test_host_load_start_reload` passed. A driver model that follows the documented SPI0 sequence loaded the UART transmit, SPI and WS2812 images at 1 MHz SCK, and the UART image again at 500 kHz. Every load finished well under the 1 s limit; `READY` stayed low until `COMMIT` produced a `COMPLETE` reply and then cleared after the reply was read. `START` was a separate command. A truncated `DATA` frame returned `BAD`, `COMMIT` returned `BAD`, and `START` returned `STATE` with nothing driven. After deselection, reselection and reset, the WS2812 image drove pad 0 and the UART image no longer did. `test_host_timeouts_and_recovery` passed: a reply-ready timeout marked the transfer aborted and the driver sent no further frame; an injected stuck `READY` produced a reported recovery failure; a qualified reset then accepted a fresh load and only `START` resumed traffic.

The request-frame and reply-frame deadlines use the same driver accounting but are not separately forced in this run. Timeout values remain provisional and untested on the board.

### TEST-SYS-011 — Toolchain clean build and load
- Status: passing
- Level: system
- Verifies: SPEC-PROG-001
- Run: test_baseline_examples_from_source
Use the documented tool versions and commands in a clean checkout. Remove any generated images before the build. Build every baseline example and load each result through the simulated host interface without preloading chip memory.
Pass if the commands produce all expected images and those images pass the applicable UART, SPI, and I2C baseline tests.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_baseline_examples_from_source` passed. The test deletes the generated image directory and `sw/build`, then runs `python3 sw/build.py --out <dir>`. It produced all seven images: UART transmit, UART receive, SPI mode 0, I2C Fast mode combined, WS2812, 1-Wire and RC5. The four baseline images then loaded through the real loader and ran: the UART transmit monitor decoded the pin stream, the UART receiver returned the sent bytes, the SPI target saw the expected exchange, and the I2C target completed the write and repeated-START read. No image was ever written into simulated memory.

### TEST-SYS-012 — Post-freeze protocol on unchanged RTL
- Status: passing
- Level: system
- Verifies: SPEC-PROG-002
- Run: test_post_freeze_protocol
Record the frozen RTL revision and compare the chosen transaction against the documented pin, electrical, timing, and program resource limits. Record the expected payload, pin sequence, and timing tolerances before authoring the program.
Build and load the program through the released tools. Run it on the frozen revision against an independent peer model or pin-trace checker.
Pass if the payload and pin timing match and the hardware and programming model remain unchanged. Check that the emulator handles protocol timing and decisions without host assistance during the transaction.

Frozen revision: `1ad975f`. Lingga chose PS/2 on 2026-11-24, before the program was written. The asynchronous-reset work (CHG-017) moved the freeze to this revision; the test passed on it. Any further RTL change reopens this test.

Chosen transaction: a PS/2 host-to-device receiver on open-drain pads 6 (clock) and 7 (data). Three 11-bit frames carrying `1C 53 A6`, each start 0, eight data bits LSB first, odd parity, stop 1. Host clock 12.5 kHz (80 µs period; 40 µs low, 30 µs high). The device samples 8 cycles after each falling edge, checks parity and stop, and reports each byte over `host_put`. It must not drive either line.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_post_freeze_protocol` passed. The image was built by `sw/build.py` from `sw/examples/ps2_receive.asm` and loaded through the SPI loader. All three bytes decoded correctly, the odd-parity and stop checks passed, the device drove neither line, and no host service was needed during the frames.

TASK-118 reran the unchanged PS/2 test on adopted RTL `c4779f4`. It passed without changes to the program, protocol fixture or programming model. The original post-freeze demonstration on `1ad975f` remains the evidence that PS/2 did not require an RTL change.

TASK-131 also ran the unchanged PS/2 test on `main` with CHG-031. It passed.

### TEST-SYS-013 — Non-target program benchmarks
- Status: passing
- Level: system
- Verifies: SPEC-PROG-003
- Run: test_ws2812_benchmark, test_onewire_benchmark, test_rc5_benchmark
Run the WS2812, 1-Wire, and RC5 benchmarks at 60 MHz on the same RTL revision. Load each program through the documented host interface. Use the [TASK-009 benchmark profiles](../models/benchmarks/README.md) as the source for stimulus and limits.
Pass if independent fixtures check the two RGB values and latch interval, the 1-Wire presence and full ROM value, and the RC5 address, command, and toggle for both frames. All three benchmarks must meet their timing limits.
Use the same RC5 program at all benchmark rates. Repeat the frame pair with the counter wrapping between the calibration edges. Check that the program reports both frames exactly once and does not require host service during capture.

RTL evidence: all three benchmarks ran at 60 MHz after an SPI load, with no host service during the protocol traffic.

| Benchmark | Check | Result |
|---|---|---|
| WS2812 | 48 pulses, GRB order, high/low widths, 18,000-clock latch | `A5 12 3C 40 E7 81`; minimum margin 1 clock |
| 1-Wire | Presence pulse, 64 ROM samples, eight ROM bytes in order | Presence at cycle 34,217; minimum margin 62 clocks |
| RC5 | Address, command and toggle for two frames, 52 sample positions | Both frames reported, including a run with the counter wrapping between the calibration edges; minimum margin 26,669 clocks |

The WS2812 and 1-Wire checks decode the driven pins independently of the program. The RC5 check verifies the two sample windows and the report windows against its own stimulus. The RC5 run took about 38 minutes of simulated time in Icarus.

### TEST-SYS-014 — External pin interface
- Status: passing
- Level: system
- Verifies: SPEC-PIN-001, SPEC-PIN-002, SPEC-PIN-003
- Run: test_external_pin_interface
Load and start over the specified dedicated pins. Check that the reply uses the specified `MISO` and `READY` pins. Check that loader traffic before `START` does not drive any `uio` pad. Toggle the unused dedicated inputs and check that they do not affect the run. Check that unused dedicated outputs stay low.

Load images that move the same sample-and-drive sequence across all eight pads. Check input sampling without output ownership. Check push-pull low, high and release, and open-drain low and release. Attempt a write without output ownership. Check that it does not drive the pad. Monitor the pin values and output enables.

Repeat with a pad update due on each release edge. Check that reset, synchronized deselect, `STOP`, and fault release override that update. For a fault on edge F, check an update on F and release on F + 1. Separately check that all pad values and enables hold after `DONE` until `STOP`. Compare the protocol pad trace with the reference model cycle by cycle.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_external_pin_interface` passed eight pad rotations, four release-edge cases, and one `DONE` hold case. The rotation used 1 MHz host SPI at a 60 MHz ASIC clock. It checked framing on `MISO` and `READY`, toggled all five unused dedicated inputs, checked the other dedicated outputs stayed low, and checked that the protocol pads did not drive before `START`. Each pad sampled both levels without ownership, faulted on an unowned write, and drove and released in both configured modes in separate images. The checker compared `uio_out` and `uio_oe` against the G4 timing and stop model on every ASIC clock. The directed release cases used faster host SPI stimulus for precise frame placement. Electrical checks still require TEST-ACC-004.

The unchanged four-state gate test passed on the [exact 89-buffer CHG-031 netlist](evals/EVAL-053-capture-deadline-reset.md#extracted-89-buffer-route). That candidate has electrical violations. Rerun the test on any different submission netlist.

### TEST-SYS-015 — I2C stretch timeout
- Status: passing
- Level: system
- Verifies: SPEC-I2C-003, CHG-013
- Run: test_i2c_stretch_timeout
Hold SCL low indefinitely at a data clock and at the repeated-START setup with a timeout armed. The controller must report a timeout within the limit, release both lines, and leave a concurrent SPI context unaffected. A 10 µs stretch must still complete normally.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_i2c_stretch_timeout` passed four cases: Standard and Fast mode, with the target holding SCL after the ninth and after the seventeenth clock. In each, the controller reported status 2 (SCL timeout) 59,982 cycles after the hold against a 60,000-cycle limit, stopped clocking the held bus, released SCL and SDA, and completed all six concurrent SPI exchanges correctly. The 10 µs finite stretch is covered by TEST-SYS-009.

### TEST-SYS-016 — Low-speed USB fixed SETUP probe
- Status: passing
- Level: system
- Verifies: BLK-CORE
- Run: test_usb_ls_fixed_setup

EVAL-054 exploration. On unchanged RTL, load the fixed low-speed USB image
over the normal host SPI pins. Check one known SETUP and DATA0 pair for a
correct ACK waveform and reply timing. Require silence for a damaged CRC and
for an unrelated valid request. This does not verify USB support or change G7.
See [EVAL-054](evals/EVAL-054-usb-low-speed.md) for the pin timing and the
inputs that received no reply.

## Integration tests

### TEST-INT-001 — Shared issue under timed-I/O contention
- Status: passing
- Level: integration
- Verifies: ARCH-B, DEC-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, BLK-TIMER
- Run: test_shared_issue_deadlines
Replay concurrent UART RX and 1 MHz SPI, and 10 µs stretched Fast-mode I2C, with the G4 issue and pad-observation timing. Sweep relative start phase and repeat near timestamp wrap. Force queue-full, same-cycle due events, and simultaneous captures in directed cases. Pass if independent monitors match payload and pin timing, every accepted nonflushed update hits its deadline exactly once, and neither context loses its capture. Record peak queue occupancy, longest runnable-to-issue wait, and minimum slack from acceptance to deadline. In an intentional overcommit case require a reported fault and no late pad update.
Use the BLK-PADS overlap pin map. Preload host payload, then run without host service during the transactions; check preserved result order for each context.
Load the SPI transmit words through host `WRITE`. The program must consume them with `host_get` and send its results with `host_put`. Drain the results with host `READ` after the run. Change a preloaded word in a directed trial and check that the SPI peer observes the new word on the pins.
Exercise capture-derived deadlines in the encoded programs near wrap. Check that an output delayed by queue pressure still targets the original observation time plus the programmed offset, or faults without a late drive.
Mix compact and vector instructions in one loaded image. Schedule a vector that drives some pads and releases others when only one queue slot is free. Check that it occupies one slot and all selected pads update together at its deadline.

RTL evidence: `bash scripts/sim.sh COCOTB_TEST_FILTER=test_shared_issue_deadlines` passed 11 scenarios. The UART RX and 1 MHz SPI overlap runs used three relative start phases at each of two timer epochs. Fast-mode I2C ran alongside SPI at both epochs, with two 600-clock stretches per transaction. A separate run changed the second host transmit word and checked the new value on MOSI. The peer monitors checked protocol timing and payload order. Pin transitions and capture timestamps and values matched the G4 model for the nonfaulting runs.

| RTL scenario | Peak queue entries | Longest runnable-to-issue wait (clocks) | Minimum acceptance-to-deadline margin (clocks) |
|---|---:|---:|---:|
| UART RX and SPI, including changed transmit word | 3 | 4 | 13 |
| Stretched I2C and SPI | 4 | 4 | 11 |
| Directed full queue across wrap | 4 | 2 | 20 |
| Intentional overcommit across wrap | 4 | 2 | 54 (accepted updates only) |

In the full-queue case, both contexts observed the same capture edge. The mixed drive/release vector took the last slot. The pending compact update reused a slot on the first due edge and kept its original capture-derived deadline. In the overcommit case, that deadline expired before admission. The core reported a fault and the rejected update never reached the pads. These clock counts are from RTL simulation, not routed timing.

### TEST-INT-002 — Load, run and stop across the pad boundary
- Status: passing
- Level: integration
- Verifies: ARCH-B, BLK-HOST, BLK-PROGRAM, BLK-PADS, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Run: test_pin_load_run_smoke, test_load_run_stop_boundary
Load a short program over the dedicated SPI pins, check the `READY`-gated reply, then start it. Stop with a pad update due on the edge after the validated `STOP` frame closes. Repeat around synchronized deselect, reset and core fault with a capture pending. Also try malformed and truncated reloads. Pass if partial images cannot fetch, accepted starts fetch only committed words, and safe/flush wins on each specified safe edge. A subsequent shorter image must not execute residual words or complete old operations.
Lose a valid `START` reply after execution and corrupt a valid payload-write reply in separate runs. Check that the host does not repeat either request. Assert recovery reset with a pad update due, check safe outputs and cleared work, then reload and start explicitly.
Save a timestamp before stopping. After reload, check that a timed instruction cannot use the old saved timestamp before a new capture has saved a time.
Repeat with `edge_delta` waiting on a transition. Stop and reload. Check that the pending capture does not retire and the old timestamp cannot be used.
Stop with a payload instruction blocked. Check that reload cannot complete the old transfer or expose stale FIFO words.
Fault one context with a drive, capture, guard and host payload pending in the other, and with a halted context's update still queued (CHG-008). Pass if work due on the fault edge completes once, everything later is discarded, and the pads go safe on the next edge. Compare with `models/benchmarks/g4_stop.py`.

RTL evidence: `bash scripts/sim.sh` passed both cases. The pin-only case uses 1 MHz SPI at a 60 MHz chip clock and checks the synchronized observation edge, payload echo, and pad hold in `DONE`. The directed cases align a due update with each safe edge, check clean reload and no stale fetch or pending work, and compare the fault pad trace with the directed EVAL-012 model. A cocotb host peer applies the lost/corrupt reply recovery sequence without replay. Production RP2350 driver recovery and physical timing are not covered.

## Unit tests

### TEST-UNIT-001 — Shared issue and context isolation
- Status: passing
- Level: unit
- Verifies: BLK-CORE
- Run: test_issue_context_isolation
Stub the program and timed-I/O endpoints. Check issue slots with both contexts runnable, then block one context on drive credit, result availability and payload in separate runs. Pass if the other context issues at the next free selection boundary, context state stays isolated, and the blocked instruction retires once with its saved operands. A deadline that expires while blocked must fault even if credit never returns. Also check redirect cost and non-retirement on reject.
Save different observation times in the two contexts. Delay a consume, then check it saves the observation time, not the consume time. Check that a consume without a save preserves the saved time. Exercise carry across bit 15 and wrap across bit 23 in deadline arithmetic. After reset, start or global flush, an instruction that uses the invalid timestamp must fault without issuing a drive or sample.
Check mask, values and enables from each drive format. Include pad 7 in both shift positions and reject duplicate pins, an empty vector mask and nonzero reserved bits. Block a shift request, then accept it and check its register shifts once. In a separate trial, reject the retry and check the register stays unchanged.
Run `host_get` on empty ingress and `host_put` on full egress. Check that the other context can issue. Release each stall and check for one transfer without refetch. A blocked read must not change its destination. A blocked write must retain its source word.
Check `edge_delta` across wrap and with an interval greater than 65,535 cycles. Check both destination words, timestamp replacement and offset clear. Inject an invalid saved time or destination and confirm no arm request. Reject an out-of-range interval without a partial register write. Confirm that one context cannot replace the other's timestamp.
Arm a `fence` with `delta` = 0, 1, `2^23−1`, `2^23` and `2^24−1` (CHG-007). Pass if only 1 and `2^23−1` wait, each retires on `cycle == target`, and no case faults. Repeat across counter wrap. Stall the context after its guard opens and check it still retires. Check that both contexts classify their own targets.
Fault an operation on edge F with the other context runnable (CHG-008). Pass if the faulting operation does not retire, nothing issues on F or later, the fault record names the context, PC and cause, and `halt` in one context does not stop the other or cancel its accepted updates.
On a successful `edge_delta`, check that `Rd`, `Rd+1` and the cleared offset pair all change on the retirement edge and no other register changes, for each `Rd` from R1 to R4 (CHG-009).
Run `host_get` on an empty ingress while the host commits a word on the same edge (CHG-010). The instruction must retire on a later edge, once, with that word.
Run `shift_pin` with order 0 and 1 (CHG-012). Check the pad bit (bit 15 or bit 0) and the shift direction. Block an LSB-first request, then admit it and check the register shifts right once. Reject a retry and check the register is unchanged.
Run `wait_to` (CHG-013): expiry writes only `Rt` and leaves the saved time and offset; a match behaves as `wait_save`; an expiry outside the future half faults at the first execute; the other context keeps issuing during a long timed wait.

### TEST-UNIT-002 — Registered fetch and image bounds
- Status: passing
- Level: unit
- Verifies: BLK-PROGRAM
- Run: test_program_store_visibility
Write 1-word and 128-word images, read endpoints and reload a shorter image over a longer one. Present reads before commit and writes during run; perturb unwritten memory across resets. Pass if fetch latency is one registered slot, only committed in-range words become instructions, invalid running PCs return fault, and illegal writes cannot alter live code.
Include a CRC failure after tentative words reached the array. Keep `image_valid` low for that trial; no fetch may return those words.

### TEST-UNIT-003 — Exact due cycles and queue backpressure
- Status: passing
- Level: unit
- Verifies: BLK-DRIVE
- Run: test_timed_drive_queue
Fill all four slots. Enqueue out of deadline order, retire disjoint masks together, and accept into a slot on its retirement edge. Try an overlapping mask, an unowned pin, a zero deadline delta and an expired retry. Cross wrap and assert flush on a due edge. Pass if the scoreboard sees each accepted, nonflushed masked update once on its programmed edge, no rejected update reaches a pad, and merged value/OE fields match the masks.
With one slot free, admit a full-width mask and retire its mixed values and enables as one event. Repeat with one unowned bit and check that the whole request is rejected.
Assert a core fault on edge F with updates due on F and F + 1 (CHG-008). The update due on F must retire in full; the one due on F + 1 and all queued entries must never reach a pad.

TASK-118 reran this test on adopted RTL `c4779f4`. The first run failed after a synthetic timer jump skipped the compare register's sampling edge. The corrected stimulus starts one edge before the target. It requires no update on that edge and the same exact update on the target edge. The corrected test passed without an RTL change.

### TEST-UNIT-004 — Context capture ownership and observation edge
- Status: passing
- Level: unit
- Verifies: BLK-CAPTURE
- Run: test_capture_slot_ownership
Arm both contexts and arrange two results on one edge. Cover a transition on the arm edge, a subsequent edge, a level already present, a timed sample across wrap, stalled consumption and an attempted overwrite. Pass if captured values and pre-edge timestamps match the observation rule, only owners consume results, reads never bypass completion, and reset or flush discards all live slots.
Exercise falling, rising and either-edge arms. Hold a result across counter wrap before consuming it. The result must keep the original observation time, not the consume time.
Arm a guarded level with a target equal to a later observation edge, an already-passed target, and a target across wrap (CHG-007). The first must match on the target edge, and the passed target on the first edge after arm, without a fault. Hold the level absent for more than `2^23` cycles after the guard opens (reduced width allowed), then apply it. It must match on the next observation edge. An unguarded arm must ignore the target field.
With an observation due on the fault edge F, check it is recorded, and that `flush` on F + 1 clears both slots and guard bits and suppresses observations on that edge (CHG-008).
Arm a timed guarded level (CHG-013): a match before expiry, expiry with no match, a match and expiry on the same edge (match wins), `Rt = 0` (no expiry), a guard target already passed, and expiry across wrap.

### TEST-UNIT-005 — Timebase, half range and wrap
- Status: passing
- Level: unit
- Verifies: BLK-TIMER
- Run: test_cycle_timer_wrap
Start from reset, run a reduced-width instance through wrap, and exercise the shared deadline rule with deltas 0, 1, half-range minus one, half range and all ones. Pass if the counter advances exactly once per cycle regardless of run state, the first active edge sees zero, and the accepted deltas are exactly the valid future half range.
Check pre-wrap and post-wrap observations as an interval input to the core. Confirm that resetting or stalling one context does not introduce a second timebase or change the counter's cycle sequence.
With the same deltas, check the guard classification of CHG-007: only `1` through `2^23−1` are future, while 0 and the past half are reached, not invalid.

### TEST-UNIT-006 — Pad synchronization and safe drive
- Status: passing
- Level: unit
- Verifies: BLK-PADS
- Run: test_pad_sync_and_safe_drive
Change inputs away from clock edges and check the two-flop path. Apply partial pin updates, open-drain low and release, and coincident reset or safe assertion. Pass if pad outputs change only on sampling edges, open drain never drives high, unmasked pins retain state, and reset or safe overrides any competing update. This logic test does not measure metastability or pad timing.
Check dedicated host pin mapping and registered `MISO`/`READY`. Toggle host inputs without changing the protocol pad ownership or enables.
Apply one update with both driven and released pads. Check that an enable of zero releases a masked pad even if its value bit is high. Also check open-drain high releases with enable set, and unmasked pads retain their state.
Apply reset, deselect, safe and a due update on one edge in every combination. Pass if the priority is reset, deselect, safe, update (CHG-008). In `DONE`, pads must hold their last values.

### TEST-UNIT-007 — Complete image before run
- Status: passing
- Level: unit
- Verifies: BLK-HOST
- Run: test_loader_commit_and_start
Drive valid, truncated, overlong and bad-CRC SPI frames; try invalid entry PCs and overlapping write allocations. Check little-endian word writes and `READY` for a separate reply with the first bit preloaded. Attempt start before and after commit, loading while running, and deselection or fault while work is active. Check per-context FIFO order, full and empty handling, and a clean reload after each stop path. Pass if only validated settings become active, completion precedes start, and stop clears timed work, payload and image validity as specified.
End requests one bit early, one byte early and one bit late. Stall SCK with `CS` low. Check that no command executes before exact frame validation. Interrupt or overclock a reply to a payload read, then start a new reply frame and check bit-zero restart with exactly one FIFO pop. Reset during a request and with a pending reply in separate runs. Check that no stale reply remains and that the next request needs a fresh `CS` falling edge after synchronized `CS` high.
Check one word per core handshake and preserve FIFO order and context isolation under stalls. Check that host `READ` and `WRITE` still use their existing framing, including empty and full replies.
Reach `DONE` and `FAULTED` with words in both payload FIFOs (CHG-008). Pass if the host can drain egress, `START` is rejected, the `STOP` reply carries the run state and fault record, and `STOP` then clears payload and image validity.
Push and pop one FIFO on the same edge from both sides when empty, full and in between (CHG-010). Pass if order and count match a reference queue, a full push and an empty pop wait without a pass-through, and `FULL`/`EMPTY` replies leave the queue unchanged.
Run `READN` with counts 1–4 against 0–8 queued words and `WRITEN` with 1–4 words against 0–8 free slots (CHG-011). Interrupt a `READN` reply and restart it: it must send the same words, and only an exact-length close may free them. Corrupt a `WRITEN` CRC: no word may be committed. Check the accepted count and that the core never pops a tentative word.

### TEST-UNIT-008 — Payload FIFO staging and occupancy
- Status: passing
- Level: unit
- Verifies: BLK-HOST
- Run: test_host_payload_fifos
Drive FIFO host strobes directly and compare both contexts with a queue scoreboard. Test reads and writes of 1 to 4 words against all occupancies. Check staged writes stay hidden until commit, abort preserves committed data, peek does not remove data, and invalid release has no effect. Check simultaneous core and host transfers at empty, full, and intermediate occupancy. This test does not validate SPI framing, CRC, or replies.
