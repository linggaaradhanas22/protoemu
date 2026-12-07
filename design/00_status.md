# 00 — Project status

Progress board. Agents update "Next tasks", "Open questions" and the gate table at the end of
every session. Only Lingga marks a gate ✅.

**Last updated:** 2026-12-07 (TASK-130 archived CHG-031 candidate passed local precheck; G7 still open)
**Current stage:** G7 (final sign-off and submission preparation).

The adopted EVAL-051 layout passes `TEST-SYS-001`. The regression accounts for 30 passing checks: 28 fresh canonical passes and two preserved Verilator passes on the identical RTL. The reset proof and paired simulation also passed. See the [canonical evidence](../reports/harden/20261204_eval051/README.md).

## Gates

| Gate | Name | Status | Tag | Check |
|---|---|---|---|---|
| G1 | Requirements agreed | ✅ Approved by Lingga | `g1-req` | `check_trace.py --gate G1` |
| G2 | Spec agreed | ✅ Approved by Lingga | `g2-spec` | `--gate G2` |
| G3 | Architecture decided | ✅ Approved by Lingga; ARCH-B selected in DEC-001 | `g3-arch` | `--gate G3` |
| G4 | Micro-architecture agreed | ✅ Reapproved by Lingga after the decision review and EVAL-025 | `g4-uarch-r2` (prior `g4-uarch`) | `--gate G4` |
| G5 | RTL + unit tests | ✅ Approved by Lingga; 7 of 7 blocks implemented, 8 of 8 unit tests passing | `g5-rtl` | `--gate G5` |
| G6 | System verified | ✅ Approved by Lingga on the exact EVAL-051 candidate | `g6-verified` | `--gate G6` |
| G7 | Sign-off: precheck + write-up | ⏳ | `g7-submit` | `--gate G7` |

What each gate needs (the checker tests these; Lingga also reviews the content):
- **G1**: every REQ is `agreed` or `rejected`.
- **G2**: every Must/Should REQ has a SPEC or an acceptance TEST; every SPEC is agreed and has a TEST.
- **G3**: ≥ 2 ARCH options; exactly 1 `chosen`; an agreed DEC chooses it, backed by finished EVALs, no guesses.
- **G4**: every BLK agreed and has at least one unit TEST.
- **G5**: every BLK implemented; all unit tests passing.
- **G6**: all integration and system tests passing; every SPEC verified.
- **G7**: all acceptance tests passing; every Must REQ verified; `WRITEUP.md` exists; precheck clean.
- Every gate: zero checker errors, zero `suspect` items.

## Key dates

| Date | Milestone |
|---|---|
| 2027-01-10 | RTL freeze target (REQ-GOAL-005, Should) |
| 2027-01-18 | Submission deadline (REQ-RULE-010) |

## Next tasks
1. Choose the submission commit and tie its hardening output to a precheck report for the exact GDS (`TEST-ACC-005`, `TEST-ACC-010`). All 10 local prechecks passed on [the archived `chg031-final` candidate](../reports/precheck/20261205_chg031/README.md). Do not substitute a `main` build: `main` lacks the CHG-031 capture reset.
2. Record the remaining evidence against the [acceptance criteria](06_verif_plan.md#acceptance-tests). After the tile-budget and port-interface checks passed, G7 has 13 planned acceptance tests and 9 unverified Must requirements.
3. Keep the G6 layout untouched. Leave CHG-030 and USB exploration paused during submission checks.

The [write-up](../WRITEUP.md) includes the project V-model, an RP2350 loading example and a KLayout view of the accepted CHG-031 GDS.
The [repository overview](../README.md) links the [Tiny Tapeout datasheet source](../docs/info.md) and the [design records index](README.md).
The docs and GDS workflows both use `ihp-sg13cmos5l`. Tiny Tapeout's docs check and two-page PDF build passed locally. GitHub Actions was not run.

Keep local experiment worktrees under `runs/worktrees/` inside this repo, not beside the project.

Use the [top-level diagram](05_microarch/README.md) to find block records by ID. The [diagram convention](05_microarch/diagrams/README.md) uses solid arrows for data and dashed arrows for control and status.

## Open questions for Lingga
- **Submission source:** The passing `chg031-final` layout was built from `7dd55ca` on `experiment/chg031`, not `main`. Decide whether to bring the capture reset onto `main` or carry the candidate forward on a dedicated release branch. In either case, document how the delivered GDS was built from the release RTL.
- **Low-speed USB:** [EVAL-054](evals/EVAL-054-usb-low-speed.md) passed one fixed SETUP/DATA0 handshake at nominal speed on unchanged RTL. It missed both tested ±1% host bit-period offsets. This is not USB acceptance or board evidence.
- **G7 write-up:** Review the revised PDF before submission. The RP2350 example describes the simulated loader flow; the board wiring and electrical checks remain open.

## Earlier approved changes by ID

- Lingga approved [CHG-002](changes/CHG-002-loader-recovery.md). TEST-INT-002 exercises recovery with a simulated host peer. Timeout values, board timing, and firmware behavior remain open.
- Lingga approved [CHG-005](changes/CHG-005-host-payload.md) for the draft ISA; CHG-010 settled simultaneous host/core FIFO access.
- Lingga approved [CHG-006](changes/CHG-006-edge-interval.md) for the draft ISA. CHG-009 settled the writeback, CHG-008 the fault behavior, and CHG-016 the final opcodes.
- Lingga approved [CHG-007](changes/CHG-007-modular-guards.md) (24-bit guard rule). Guard area is not measured; check it in the BLK-CORE timing probe.
- Lingga approved [CHG-008](changes/CHG-008-stop-ordering.md) with both proposed choices: `DONE` holds the pads, and `DONE`/`FAULTED` keep payload FIFOs until `STOP`. The probe's registered fault-to-pad path meets placed setup; routed timing remains open.
- Lingga accepted [CHG-009](changes/CHG-009-delta-writeback.md) (narrow second register write port) as applied.
- Lingga approved [CHG-010](changes/CHG-010-payload-fifo.md) (no pass-through, depth 8) and the 1 MHz loader with four-word transfers ([CHG-011](changes/CHG-011-loader-rate.md), [DEC-005](04_decisions/DEC-005-loader-rate.md) replacing DEC-002). 1 MHz SPI must be checked on the board; the fallback is 500 kHz. `READN`/`WRITEN` framing area is not measured.
- Lingga approved [CHG-012](changes/CHG-012-shift-lsb.md) (LSB-first `shift_pin`). Its area is not measured.
- Lingga approved the guarded timed wait [CHG-013](changes/CHG-013-timed-wait.md) after the unguarded version failed in the model (EVAL-017 corrected). It costs 5,479 µm² in the capture slots; the core-side adder operand is not measured.
- **Encoding freeze:** Lingga approved [CHG-016](changes/CHG-016-frozen-encoding.md). The instruction and host command/status bytes are frozen. Host timeout defaults and `STOP` body fields were not part of the freeze.

## Routing trials by change ID

- **Routed timing:** `TEST-SYS-001` passes on the [adopted EVAL-051 route](../reports/harden/20261204_eval051/README.md), with +0.138058 ns worst setup and +0.102037 ns worst hold. The earlier [CHG-018 trial](evals/EVAL-030-post-route-repair.md) failed setup at −4.205 ns and was not adopted.
- **CHG-019 candidate:** The [standalone trial](evals/EVAL-031-local-flush.md) failed setup at −3.072 ns with 1,116 violating endpoints. Its RTL changes are inherited by the adopted CHG-029 RTL, but its route was not adopted.
- **Physical repair on CHG-019:** [EVAL-036](evals/EVAL-036-post-global-route-repair.md) recovered 0.700 ns, but slow setup is still −2.372 ns with 1,106 violating endpoints. The worst path crosses a core wait-target comparison.
- **CHG-020 candidate:** The standalone trial failed slow setup at −3.178 ns with 1,115 violating endpoints. CHG-029 inherits the drive lookahead RTL, but not that layout.
- **CHG-021 candidate:** Magic DRC, Netgen LVS, and routing antenna checks passed. The [full flow](evals/EVAL-035-core-wait-rtl-trial.md) failed on slow setup at −4.295 ns with 1,120 violating endpoints. The candidate was not adopted.
- **Physical repair on CHG-021:** [EVAL-038](evals/EVAL-038-chg021-post-global-route-repair.md) recovered 0.934 ns, but slow setup remains −3.361 ns with 1,106 violating endpoints. CHG-022 remains the better starting point.
- **CHG-022 candidate:** Standard routing gave −2.232 ns with 842 violating endpoints. [Post-global-route repair](evals/EVAL-040-chg022-post-global-route-repair.md) worsened setup to −2.506 ns with 844 violating endpoints. Most failures launch from the fetch context flop.
- **ABC fanout on CHG-022:** [EVAL-042](evals/EVAL-042-abc-buffer-fanout.md) shortened the synthesized selector tree but increased the routed depth. Worst slow setup fell to −3.832 ns with 1,104 violating endpoints. Keep the standard setting.
- **CHG-023 candidate:** Routed setup reached −2.090 ns with 552 violating endpoints. Hold and routing DRC passed. CHG-029 now has better worst slack.
- **CHG-024 candidate:** The [bank split](evals/EVAL-041-fetch-read-bank-split.md) shortened selector buffer chains. Worst slow setup regressed to −3.267 ns with 811 violating endpoints, most from `host.enabled`. One antenna violation remains. Do not adopt.
- **CHG-025 candidate:** The [wait-payload change](evals/EVAL-043-early-wait-payload.md) passed functional checks but regressed to −3.885 ns with 671 violating endpoints.
- **CHG-026 candidate:** The [arithmetic change](evals/EVAL-044-late-timing-immediate.md) recovered 1.184 ns over CHG-025. It reduced the count to 458, but worst slow slack is −2.701 ns, behind CHG-023.
- **CHG-027 candidate:** Routed slow setup is −2.472 ns with 219 violating endpoints. Worst slack trails CHG-023. The worst path starts at `core.fault_pending` and ends at an instruction bit.
- **CHG-028 candidate:** Focused checks passed, but routed slow setup fell to −2.821 ns with 1,093 failing endpoints. The capped report shows the bottleneck moved to `core.fetch_ctx`, not to the response mask. Do not adopt.
- **Standard CHG-029:** Routed setup: −1.650 ns with 306 failing endpoints. The worst path starts at `host.enabled` and crosses the program-read mux. Hold, routing DRC, and antenna checks passed. Two slew violations remain.
- **CHG-029 setup repair:** Extracted worst slow setup fell to −1.738 ns from −1.650 ns, despite reducing failing endpoints from 306 to 265. The resizer found no setup failures before extraction. Hold, routing DRC, and antenna checks passed. Do not adopt.
- **CHG-029 fetch buffer sizing:** [EVAL-050](evals/EVAL-050-chg029-fetch-buffer-sizing.md) reduced failing endpoints to 130 and recovered 0.510 ns on the original worst path to fetch bit 18. Fetch bit 1 became the worst endpoint at −1.687 ns. Hold, routing DRC, and antenna checks passed. The variant does not meet 60 MHz.
- **CHG-029 100-buffer candidate:** Fresh extracted STA at 16.6666 ns has +0.138 ns worst setup and +0.102 ns worst hold. All three corners pass setup and hold. Routing DRC and antenna checks passed. Seven slow-corner slew violations, capacitance violations, and full sign-off remain open.
- **CHG-029 electrical review:** All seven slow-corner slew violations occur on mux select pins driven by `fanout397`. This driver also has the highest capacitance overage. The verified layout has not been modified.
- **CHG-029 verification:** All 30 split regression checks passed. The exact candidate also passed the binary gate-level pad test for all three startup seeds. The four-state pad test still fails on both netlists. The mapped arm proof covers the deadline and state load at the failing sequence's arm edge, not every startup state or subsequent pad behavior. See [EVAL-052](evals/EVAL-052-chg029-candidate-verification.md#binary-gate-level-pad-regression).
- **CHG-029 physical checks:** Magic DRC, Magic illegal-overlap check, and Netgen LVS passed on the same GDS from the timing candidate. OpenROAD routing DRC and antenna checks also passed. Slew and capacitance violations and final sign-off remain open.
- **CHG-030 candidate:** Both runs were stopped at Lingga's request. The 60% run ended its initial detailed route with 191 violations and was stopped during the antenna-repair reroute. The 55% run was stopped during iteration 52, with 1,055 violations at the end of iteration 51. Neither produced extracted timing.
- **CHG-030 checkpoint timing:** [EVAL-048](evals/EVAL-048-predecoded-program-read.md#slow-corner-checkpoint-comparison) found worse slow-corner estimates on `host.enabled` to fetch in both placements. The 55% placement gained only 0.174 ns in worst overall setup. Extracted timing and the source of the local DRC cluster remain unknown. No further routing is recommended on this evidence.
- **CHG-031 89-buffer tests:** The [89-buffer route](evals/EVAL-053-capture-deadline-reset.md#extracted-89-buffer-route) passed 60 MHz timing, the unchanged four-state pad test, and all four-state acceptance cases. Both simulations used the exact archived netlist. These results do not transfer to another route.
- **CHG-031 electrical repair:** The [relay route](evals/EVAL-053-capture-deadline-reset.md#extracted-relay-route) has zero slew and capacitance violations at all corners. Extracted 60 MHz setup and hold pass with worst margins of +0.763 ns and +0.044 ns. Fanout remains open at 347 violations per corner, including 334 clock leaves.
- **CHG-031 clock trial:** The [routed size-eight run](evals/EVAL-053-capture-deadline-reset.md#size-eight-clock-route-trial) has zero clock fanout violations. It fails slow setup by 1.196 ns and has 20 non-clock fanout violations after antenna repair, plus slew and capacitance violations.
- **CHG-031 data repair:** The [split-only reroute](evals/EVAL-053-capture-deadline-reset.md#split-only-extraction-and-local-routing-probe) passes 60 MHz timing, with worst setup +0.464 ns and worst hold +0.100 ns. Slew, clock fanout, routing DRC, and antenna pass. Eight different non-clock fanout violations and up to three capacitance violations remain.
- **CHG-031 diode headroom:** `electrical.cNW8TR` remains the best route and the only one with **zero capacitance and zero slew violations at all three corners**, at +0.165 ns slow setup and +0.100 ns fast hold, with zero routing DRC, antenna and critical disconnected pins. Three fanout items stay open: `_45629_/X` at 12 loads, `_31702_/X` and `fanout629/X` at 9. A [further targeted pass](evals/EVAL-053-capture-deadline-reset.md#third-targeted-fix-and-the-stopping-point) raised fanout to seven, so iterative repair stops here.
- **CHG-031 local routing:** The [fresh DEF import](evals/EVAL-053-capture-deadline-reset.md#fresh-def-import-and-diode-headroom-trials) preserved all 41,137 non-target routed paths and all 41,138 guide records before routing. The one-net reroute inside that frozen layout started at 46 detailed-route violations and the wall limit stopped it before the isolation check. A separate full reroute tests fanout headroom and three buffer upsizes.
- **CHG-031 paused:** Lingga accepted the three fanout items on `electrical.cNW8TR` in [DEC-006](04_decisions/DEC-006-accepted-fanout.md) and chose to verify that layout. The routed views are archived in `runs/adopted/chg031-final/` with the SHA-256 manifest. Iterative repair is closed: a further pass raised fanout from three to seven.
- **CHG-031 physical set complete:** Magic DRC passed on the accepted GDS with 0 errors (run `magic-drc.25sdGV`, 70 minutes). Every physical and gate-level check on `runs/adopted/chg031-final` now passes: stream-out, Magic DRC, illegal overlap, Netgen LVS, four-state pad test and the acceptance replay, all on the same hash-verified views. The only accepted deviation is the three fanout items in DEC-006.
- **CHG-031 acceptance:** Both gate-level checks pass on the accepted `chg031-final` netlist. The four-state pad test passed (run `gates-pins.4srbcP`, seed 1796368754), and the acceptance replay passed all four cases, UART TX, SPI, I2C and UART RX (run `acceptance.5vsOZR`, seed 1796388754). Both used netlist hash `755126837c…`, which matches the archived view. `TEST-ACC-014` is `passing`.

## Verification and design notes

- **Post-freeze protocol:** TEST-SYS-012 passed on frozen revision `1ad975f`. The unchanged PS/2 regression also passed on adopted RTL `c4779f4`.
- **I2C transfers:** Writes, reads and the repeated-START sequence returned the expected bytes. Both injected NACK trials stopped with a reported failure. A held SCL now times out at 59,982 of 60,000 cycles and releases both lines.
- **I2C verification:** Standard mode ran at 97.9 kHz and Fast mode at 392.2 kHz, both inside the specified bands, with no line driven high. Board rise and fall times remain unverified.
- **SPI verification:** All four modes passed at 100 kHz and 1 MHz in RTL simulation, with every half-period exactly nominal. Board timing and electrical margins remain unverified.
- **UART verification:** TX and RX passed in RTL simulation at all five rates. RX passed 810 baud-error and start-phase cases and a 64-byte stream with `READN` at 1 MHz. Board behavior remains unverified.
- **Reset state independence:** The [adopted RTL proof](../reports/formal/20261204-eval051-reset/README.md) passed its base case and induction in 94 s. The paired simulation passed on the same RTL. The result does not cover the four-state gate-level failure.
- **Pin verification:** TEST-SYS-014 passes the [pin specs](02_spec.md#pins-and-electrical) in RTL simulation. Board wiring and electrical checks remain open under TEST-ACC-004.
- **Non-target benchmarks:** WS2812, 1-Wire and RC5 all passed through the loader, including the RC5 wrap case. They are still built from model sources, not the released toolchain.
- **Host integration:** TEST-INT-001 checks multiple payload words under protocol contention. TEST-INT-002 checks pin-level loading and payload echo. Production recovery remains open under TEST-SYS-010.
- **Pad integration:** The nominal SPI simulation and exact safe-edge tests pass. Routed synchronizer timing is unverified.
- **Core, drive and capture integration:** TEST-INT-001 and TEST-INT-002 passed on the adopted RTL. They cover same-cycle retry, merged updates, capture across timer wrap, and the safe edge and flush.
- **Capture timeout storage:** Keep storing `Rt`. Revisit only after a placed capture-block comparison.
- [EVAL-003](evals/EVAL-003-g4-timed-io.md) supports keeping four output slots and one capture slot per context.
- **Earlier 60 MHz probe:** In [EVAL-026](evals/EVAL-026-core-payload-eligibility.md), repaired setup slack was −0.004 ns for the baseline and −0.019 ns for the candidate. These are core probe results, not the full-chip timing result.
- The trace checker warns that finished TASK-021 and TASK-023 point to the replaced DEC-002. Accepted as correct history; the checker is unchanged.
- The adopted route fits 8×4 tiles and meets routed 60 MHz timing. Final sign-off remains open.
- BLK-TIMER and BLK-PROGRAM pass standalone tests and the wrapper load and timebase checks. Their cell area and routed timing remain unverified.
