# Journal

Dated log of every work session, oldest first. The entry number follows the order of the log,
not the task ID: one entry can cover multiple tasks, and a task can span multiple entries.
Append each new entry with the next number. See [Tasks](tasks.md) for the list in task ID order.

Format (keep it short):

```markdown
## NNN · YYYY-MM-DD: <agent or Lingga> (<task IDs or session topic>)
Did: what was done, with IDs.
Results: numbers, pass/fail, links to reports.
AI vs human: what the AI produced; what Lingga decided or changed.
Problems: anything that went wrong or surprised us.
Next: the next step and any question for Lingga.
```

---

## 001 · 2026-11-20: Lingga + Claude (project start)
Did: set up the V-model process: AGENTS.md, SETUP.md, design/ records, check_trace.py and
WSL scripts. Wrote the first requirements from the competition rules (all `draft`).
AI vs human: Claude drafted the process and requirement text; Lingga chose the method
(V-model with full traceability), the tools (OpenCode, Verilog + cocotb, WSL for tools,
Windows for files) and will decide the requirements at G1.
Next: Lingga reviews requirements (TASK-001) and sets up WSL (TASK-002).

## 002 · 2026-11-20: Lingga + OpenCode (TASK-002, TASK-003)
Did: Created `~/ttsetup/venv` in WSL, installed the pinned packages from `test/requirements.txt`, and ran `bash scripts/sim.sh` against the unchanged template.
Results: `test.test_project` passed on Icarus Verilog 12.0 with cocotb 2.0.1 (1 passed, 0 failed; 100 µs simulated). Local result: `test/results.xml`.
AI vs human: Lingga asked for help with setup. OpenCode installed the simulation dependencies and ran the test. No design decisions were made.
Problems: `check_env.sh` can print `OK` for missing commands or packages because it checks the exit status of `head`. SymbiYosys and Docker remain unavailable in WSL.
Next: Lingga reviews requirements (TASK-001) and decides when to finish TASK-002. LibreLane can wait until the hardening run (TASK-004).

## 003 · 2026-11-20: Lingga + OpenCode (TASK-002 installation)
Did: Installed the OSS CAD Suite (2026-11-19) and LibreLane 3.1.0.dev4 in WSL. Installed Docker Desktop 4.99.0 in per-user mode with the WSL 2 backend. Fixed `check_env.sh` so a failed version command no longer prints `OK`.
Results: SymbiYosys v0.71-7-gb21f778 passed a small Z3 proof. The RTL template passed again (1 passed, 0 failed). Docker Desktop opened its welcome window; Docker is not yet available from Ubuntu.
AI vs human: Lingga approved installing the remaining tools. OpenCode installed and checked them. No design decisions were made.
Problems: The suite's `vvp` wrapper overrides the Python home. `env.sh` now prefers system Icarus for cocotb when both system binaries are present.
Next: Lingga completes Docker Desktop's first-run setup. Then verify `docker run --rm hello-world` from Ubuntu to finish TASK-002 before starting TASK-004.

## 004 · 2026-11-20: OpenCode (TASK-002 recheck)
Did: Rechecked the WSL setup from Ubuntu.
Results: `bash scripts/check_env.sh` reported all tools and packages OK. Docker 29.9.3 pulled and ran `hello-world` from Ubuntu. TASK-002 is done.
AI vs human: Lingga asked for the recheck. OpenCode ran both checks. No design decisions were made.
Problems: None in the setup checks.
Next: Run local hardening and gate-level simulation in TASK-004.

## 005 · 2026-11-20: Lingga + OpenCode (TASK-001)
Did: Recorded approval of all 32 requirements without changing their text or priorities.
Results: `check_trace.py --gate G1 --write-trace` reported `GATE G1: MET`, with 0 errors and 0 warnings.
AI vs human: Lingga approved the requirements. OpenCode recorded the decisions and ran the checker.
Problems: None.
Next: Ask Lingga for G1 sign-off before tagging `g1-req` or moving to G2.

## 006 · 2026-11-20: Lingga + OpenCode (G1 sign-off)
Did: Recorded G1 sign-off, closed TASK-001, and set G2 as the current stage.
Results: `GATE G1: MET`. All 32 requirements are agreed. The checker reported 0 errors and 0 warnings.
AI vs human: Lingga approved closing G1 and requested a push. OpenCode updated the project records and ran the checker.
Problems: None in the G1 check.
Next: Draft the rules and constraints specification (TASK-005). The template hardening check (TASK-004) is still open.

## 007 · 2026-11-20: OpenCode (TASK-005)
Did: Drafted `SPEC-RST-001`, `SPEC-RST-002`, and `SPEC-PHY-001`. Planned seven acceptance tests and three system tests.
Results: All ten `REQ-RULE-*` items now have a draft specification or a planned acceptance test. The trace checker reported 0 errors and 0 warnings. No design tests ran.
AI vs human: OpenCode drafted the checks and proposed the four-edge reset window. Lingga approved the underlying requirements at G1. The specifications remain drafts.
Problems: None in the trace check. G2 remains open pending the remaining coverage and specification review.
Next: Draft UART, SPI, and I2C specifications and tests (TASK-006). Keep the template unchanged for TASK-004.

## 008 · 2026-11-20: Lingga + OpenCode (TASK-006)
Did: Drafted two UART, one SPI, and three I2C specifications for `REQ-PROTO-001` through `REQ-PROTO-003`. Added one planned system test per spec.
Results: Checked the I2C timing values against NXP UM10204. The trace checker reported 0 errors and 0 warnings. No design tests ran.
AI vs human: Lingga asked to proceed after discussing the reset window. OpenCode kept four edges as a provisional limit and drafted the protocol targets for review. No spec was marked agreed.
Problems: None in the trace check. G2 still needs the remaining coverage and approval of the drafts.
Next: Draft the programmability and host interface specifications (TASK-007). Local template hardening (TASK-004) remains open.

## 009 · 2026-11-20: Lingga + OpenCode (TASK-007)
Did: Drafted `SPEC-HOST-001` and `SPEC-PROG-001` through `SPEC-PROG-003`, with four planned system tests. Linked the existing reselection draft to the loader contract.
Results: Specified load and start behavior, baseline toolchain outputs, three non-target benchmarks, and a separate protocol selected after an RTL revision is frozen for verification. The checker reported 0 errors and 0 warnings. G2 still has 9 uncovered Must or Should requirements and 13 draft specs. No design tests ran.
AI vs human: Lingga asked to proceed with TASK-007. OpenCode drafted the contract and proposed the 1 s load limit and the benchmark list. No spec was marked agreed.
Problems: Pin assignments, transfer format, and exact benchmark timings remain open. The benchmark profiles belong to TASK-009.
Next: Draft the remaining acceptance tests and review coverage (TASK-008). Local template hardening (TASK-004) remains open.

## 010 · 2026-11-20: Lingga + OpenCode (TASK-008)
Did: Added nine planned acceptance tests (`TEST-ACC-008` through `TEST-ACC-016`). Recorded conditional checks for all six Could requirements without registering them as G7 tests.
Results: All 20 Must and 6 Should requirements now have a specification or acceptance test. The G2 checker found 0 errors and 0 warnings. Only the 13 draft specs remain on its open-point list. No design tests ran.
AI vs human: Lingga asked to proceed with the next task. OpenCode proposed the acceptance scenarios. No requirement priority or spec approval changed.
Problems: None in the trace check. The checker requires all registered acceptance tests to pass at G7, so the optional checks stay conditional until selected.
Next: Prepare the benchmark profiles at 60 MHz (TASK-009). Local template hardening (TASK-004) remains open.

## 011 · 2026-11-20: Lingga + OpenCode (TASK-009)
Did: Defined seven benchmark profiles at 60 MHz with stimuli, pass criteria, and timing budgets. Linked the three non-target profiles to `TEST-SYS-013` and left the post-freeze protocol unselected.
Results: Checked timing conversions, the synthetic 1-Wire ROM CRC, RC5 frame fields, and UART/SPI overlap. The trace checker found 0 errors and 0 warnings. No architecture models or RTL tests ran.
AI vs human: Lingga asked to proceed. OpenCode chose the proposed fixture variants and documented their sources. Lingga has not yet approved the G2 specs.
Problems: WS2812B revisions have different pulse widths. The benchmark uses the V1.0 data sheet instead of assuming one limit applies to all variants.
Next: Lingga reviews the 13 G2 drafts. Local template hardening (TASK-004) remains open.

## 012 · 2026-11-20: Lingga + OpenCode (G2 specification approval)
Did: Recorded approval of all 13 specs without changing their wording.
Results: The trace checker reported `GATE G2: MET`, with 0 errors and 0 warnings. No design tests ran.
AI vs human: Lingga approved the specs. OpenCode recorded the approval and ran the checker.
Problems: None in the trace check.
Next: Ask Lingga to sign off on G2 before tagging `g2-spec` or starting G3.

## 013 · 2026-11-20: Lingga + OpenCode (G2 sign-off)
Did: Recorded G2 sign-off and set G3 as the current stage.
Results: `GATE G2: MET`. All 13 specs are agreed, and all 26 Must and Should requirements have planned checks. No design tests ran.
AI vs human: Lingga approved closing G2 and requested a push. OpenCode verified the gate and updated the project records.
Problems: None in the trace check.
Next: Draft architecture candidates and plan their benchmark evaluations. Template hardening (TASK-004) remains open.

## 014 · 2026-11-20: OpenCode (TASK-010)
Did: Drafted ARCH-A (independent engines), ARCH-B (one core with timed I/O), and ARCH-C (sequencer with configurable lanes). Planned the common pin-level protocol comparison (EVAL-001) and the area, timing and toolchain comparison (EVAL-002).
Results: Three candidates and two planned evaluations. The trace check found no errors or warnings. No candidate benchmark ran, and G3 remains open.
AI vs human: Lingga requested G3 work in parallel with the template smoke test. OpenCode drafted the options and methods; Lingga has not selected an architecture.
Next: Build the shared benchmark fixtures and candidate cycle models in TASK-011.

## 015 · 2026-11-20: OpenCode (TASK-004)
Did: Confirmed Docker was already running. Ran `/usr/bin/time -p bash scripts/harden.sh --setup` on the unchanged Tiny Tapeout template using LibreLane `3.1.0.dev4` and Tiny Tapeout support tools `0922544`.
Results: The setup attempt stopped after 32.08 s (wall time), exit 1. No hardening started, no gate-level netlist was produced, and gate-level simulation did not run. This does not verify REQ-RULE-008.
AI vs human: Lingga requested this smoke test in parallel with G3. OpenCode ran the setup and left the template files unchanged.
Problems: `tt_tool.py --create-user-config` rejects the empty title, author and description in the stock `info.yaml`.
Next: Ask Lingga to approve a metadata-only override in the WSL smoke-test copy, then rerun hardening and simulate the generated netlist.

## 016 · 2026-11-20: Lingga + OpenCode (TASK-004 complete)
Did: Filled only the three approved metadata fields in the WSL copy, added local Git provenance for `tt_tool.py`, and finished hardening. Ran `gl_sim.sh` on the generated netlist using the exact Ciel PDK revision from the flow.
Results: Hardening passed in 348.85 s wall time. Gate-level `test_project` passed (1/1, 1.65 s wall time). See the [smoke-test report](../reports/harden/20261120_1602/README.md). No project acceptance tests ran.
AI vs human: Lingga approved the scratch-copy metadata. OpenCode ran the flow and verified that the repository template files were unchanged.
Problems: The wrapper excludes Git metadata that `tt_tool.py --harden` needs. Gate-level simulation also needed `PDK_ROOT` pointed at Ciel's version directory. The report documents both workarounds and the warnings.
Next: TASK-011, shared benchmark fixtures and candidate cycle models. G3 remains open.

## 017 · 2026-11-20: OpenCode (TASK-011)
Did: Built three exploratory scheduling models, shared pin-level peers and monitors for all seven profiles, and archived the per-case results and traces under EVAL-001.
Results: All 2,262 cases passed across the three candidates. Eight model sanity tests passed. B filled its four-entry output queue in the overlap case; C used both configurable lanes. No RTL or acceptance tests ran.
AI vs human: Lingga authorized the benchmark work. OpenCode implemented and ran the comparison. Lingga has not selected an architecture.
Problems: The first idle-skipping implementation skipped the cycle that made a synchronized input visible. Fixed it and checked sparse and dense traces for all three models on the stretched Fast-mode I2C case. The models do not yet measure binary image size or fetch and branch latency.
Next: TASK-013 to encode programs and rerun the critical cases before sizing and timing probes in TASK-012.

## 018 · 2026-11-20: OpenCode (TASK-013)
Did: Built packed instruction and lane images and reran 1 MHz SPI modes 0–3, UART/SPI overlap, and Fast-mode I2C with clock stretching and NACKs. The interpreter enforces bank capacities and charges issue slots for fetch, execution, taken branches and descriptor reads.
Results: All 33 encoded cases and 12 model sanity tests passed. A and C used 62 of 64 code words for the Fast-mode I2C exchange. B reached four output entries during the 10 µs I2C stretch case. Results, images and traces are under EVAL-001.
AI vs human: Lingga authorized the encoded comparison. OpenCode wrote and ran the provisional images and model. Lingga has not selected an architecture or approved an ISA.
Problems: These cases do not measure host loading, timestamp rollover, or the mapped area and timing of the actual hardware.
Next: TASK-012 to map area and timing probes on IHP for each viable candidate.

## 019 · 2026-11-20: OpenCode (TASK-012)
Did: Mapped representative flop stores, datapaths, I/O timing logic and loader front ends for all three architectures. Ran unplaced timing at three IHP corners and slow-corner timing after placement and design repair using the 8×4 row geometry.
Results: Placed area was 0.406, 0.316 and 0.266 mm² for A, B and C. All passed estimated slow-corner setup at 60 MHz; all showed about −0.23 ns hold slack at a synchronizer input. See EVAL-002. These are probe measurements, not final design sign-off.
AI vs human: Lingga authorized the comparison. OpenCode built and ran the probes. No architecture or decision weights have been approved.
Problems: Unbuffered control loads made unplaced timing much worse than placed timing. The probe does not include clock-tree synthesis, routed parasitics or the full host interface.
Next: Ask Lingga which tradeoff should drive the draft architecture decision. Keep G3 open.

## 020 · 2026-11-20: OpenCode (TASK-014)
Did: Drafted DEC-001 around B's shared program capacity. Compared the measured code space, area and timing across EVAL-001 and EVAL-002, with the remaining validation risks listed separately.
Results: The draft recommends B and proposes weights. It does not assign scores or change candidate or gate status. No tests ran in this task.
AI vs human: Lingga authorized drafting the decision. OpenCode wrote the recommendation and proposed weights. Lingga has not approved the weights or selected an architecture.
Next: Ask Lingga to confirm or revise the proposed weights before scoring the decision.

## 021 · 2026-11-20: Lingga + OpenCode (TASK-015)
Did: Scored DEC-001 from the archived EVAL-001 and EVAL-002 data. Changed each approved weight up and down by 10 percentage points, rescaling the others for each test.
Results: B scored 4.264/5, C 2.200/5, and A 1.800/5. B ranked first in all six sensitivity tests. No architecture status changed, and no design tests ran.
AI vs human: Lingga approved the 50% program space, 30% area, and 20% setup slack weights. OpenCode calculated and recorded the scores. Lingga has not yet approved the selection.
Next: Ask Lingga to select ARCH-B. Leave G3 open until approval and the gate check.

## 022 · 2026-11-20: Lingga + OpenCode (TASK-016)
Did: Recorded ARCH-B as chosen in DEC-001 and retained A and C as rejected alternatives.
Results: `check_trace.py --gate G3` reported MET with zero errors and zero warnings. No design tests ran; final fit and routed timing are unverified.
AI vs human: Lingga approved selecting ARCH-B. OpenCode recorded the selection and ran the gate checker. G3 sign-off has not been requested or recorded yet.
Next: Ask Lingga to sign off G3. After approval, tag the gate and start G4 block and unit-test planning.

## 023 · 2026-11-20: Lingga + OpenCode (TASK-017, G3 sign-off)
Did: Recorded G3 sign-off for ARCH-B and set G4 as the current stage. Kept DEC-001 and its evaluation evidence unchanged.
Results: `check_trace.py --gate G3` reported MET with zero errors and zero warnings. No design tests ran. Final fit and routed setup and hold remain unverified.
AI vs human: Lingga approved closing G3. OpenCode ran the gate check and updated the project records.
Next: TASK-018, draft the hardware block boundaries and plan unit-test coverage for ARCH-B.

## 024 · 2026-11-20: Lingga + OpenCode (TASK-019)
Did: Configured this checkout to use WSL Git and SSH with a dedicated key. No global Git or SSH settings changed.
Results: GitHub authentication, remote lookup, and a dry-run push succeeded. No remote refs changed and no design tests ran.
AI vs human: Lingga registered the public key. OpenCode verified the account and configured the checkout.
Next: TASK-018 remains the next design task.

## 025 · 2026-11-20: Lingga + OpenCode (TASK-018)
Did: Drafted seven ARCH-B block contracts, provisional area allowances and a candidate pin split. Added `TEST-UNIT-001` through `TEST-UNIT-007`, `TEST-INT-001` and `TEST-INT-002`, and an editable hardware overview.
Results: Trace checker found zero errors and warnings. G4 remains open with seven draft blocks. The draw.io validator found zero errors and warnings, and the PNG review checked routing and label placement. No hardware tests ran and no RTL changed.
AI vs human: Lingga asked to proceed with G4 and asked about diagram rules. OpenCode drafted the interfaces and planned tests. Lingga has not approved the block contracts or the gate.
Next: TASK-020 for deadline replay; TASK-021 for loader and pin allocation. Tile fit and routed timing remain open.

## 026 · 2026-11-20: Lingga + OpenCode (TASK-020)
Did: Built a cycle-level exploration of G4 issue, capture and timed output. Reused the G3 programs and independent peer monitors. Archived the sweep in EVAL-003.
Results: Four slots passed 58/58 cases at each of two counter starts, including wrap. Three slots passed 58/58 but had up to 16 queue-blocked cycles per case. All 19 Python checks and 33 G3 encoded cases passed. No RTL tests ran.
AI vs human: Lingga authorized the replay. OpenCode wrote and ran the probe and recommends retaining four output slots and one capture slot per context. Lingga has not agreed any block or gate.
Next: TASK-021, compare the loader transports and validate the pin split. Final timestamp/ISA encoding and routed timing remain open.

## 027 · 2026-11-20: Lingga + OpenCode (TASK-022)
Did: Published version 2 of the ARCH-B overview with separate data and control arrows. Kept version 1 and recorded the project diagram convention.
Results: The validator and visual review checked the revised drawing. No hardware contracts or gate status changed.
AI vs human: Lingga chose solid for data and dashed for control. OpenCode updated the drawing and documented the convention.
Next: TASK-021, compare loader transports and validate the pin split.

## 028 · 2026-11-20: Lingga + OpenCode (TASK-021)
Did: Compared nibble and dedicated SPI transports, checked the ETR RP2350 pin table, and modeled payload and stop/reload. Archived EVAL-004 and drafted DEC-002 and CHG-001.
Results: All 192 modeled loads and 25 Python checks passed. The full 128-word image took 13.628 ms over modeled SPI, versus 6.050 ms on the nominal nibble link and 27.100 ms with delayed polling. Both layouts leave eight bidirectional pads for protocol use. No firmware, RTL or board test ran.
AI vs human: Lingga requested the next task. OpenCode produced the probe and recommends SPI. Lingga has not approved the transport or block interfaces.
Next: TASK-023, ask Lingga to approve or revise DEC-002 and CHG-001. The gate stays open.

## 029 · 2026-11-20: Lingga + OpenCode (TASK-023)
Did: Recorded Lingga's approval of DEC-002 and CHG-001. Updated the loader, pad adapter, program store and affected test plans. No blocks were approved.
Results: EVAL-004 reproduced all 192 modeled loads and all 25 Python checks passed. Traceability was clean. No RTL or firmware changed, and no board or project verification tests ran.
AI vs human: Lingga approved the SPI transport, pin map and proposed interface. OpenCode applied the change and rechecked the affected records.
Next: TASK-024, draft timeout and recovery behavior. G4 remains open.

## 030 · 2026-11-20: Lingga + OpenCode (TASK-024)
Did: Drafted CHG-002 for SPI timeouts, interrupted frames and corrupted replies. Added proposed cases for loader, integration and system checks.
Results: The proposal keeps the approved pin map and frame format. It calls for reset and reload instead of automatically repeating an operation with unknown outcome. No recovery tests ran and no block contract changed.
AI vs human: Lingga authorized drafting recovery. OpenCode proposed the behavior and provisional timeouts. Lingga has not approved CHG-002.
Next: TASK-025, review CHG-002. G4 remains open.

## 031 · 2026-11-20: Lingga + OpenCode (TASK-025)
Did: Recorded Lingga's approval of CHG-002. Updated the loader and pad drafts and added recovery cases to the verification plan.
Results: Traceability was clean. No RTL or firmware changed and no recovery verification tests ran. The timeout values still need board measurements.
AI vs human: Lingga approved resetting and reloading after an uncertain transfer without automatic command replay. OpenCode applied the change and reviewed affected records.
Next: TASK-026, compare ISA timestamp representations. G4 remains open.

## 032 · 2026-11-20: Lingga + OpenCode (TASK-026)
Did: Ran the EVAL-005 exploration for split and fused register pairs and a dedicated timestamp. Archived the wrap, contention and queue cases. Drafted DEC-003 and CHG-003.
Results: The fused pair and dedicated operand used two words and admitted in 3–7 cycles without queue stalls in the representative cases. The split pair used four words and took 7–17 cycles. The probe ran 222 cases, including expected late rejections. All 29 Python checks passed. No RTL changed.
AI vs human: Lingga authorized the comparison. OpenCode wrote the model and recommends the dedicated operand. Lingga has not approved the decision or change.
Next: TASK-027, review DEC-003 and CHG-003. G4 remains open.

## 033 · 2026-11-20: Lingga + OpenCode (TASK-027)
Did: Recorded approval of DEC-003 and CHG-003. Updated the core, capture, drive and timer drafts and the affected test plans.
Results: The shared timer and timed-I/O interfaces are unchanged. The new test cases cover saved-time validity, context isolation, wrap and stable deadlines under retries. No RTL changed and no registered tests ran.
AI vs human: Lingga approved one saved timestamp per context. OpenCode applied the change and reviewed the affected records.
Next: TASK-028, prototype the instruction encoding. G4 remains open.

## 034 · 2026-11-20: Lingga + OpenCode (TASK-028)
Did: Ran EVAL-006 as an exploration. Assembled 24-bit instruction words that use saved timestamps and replayed the existing SPI, stretched I2C and concurrent UART/SPI fixtures.
Results: All 116 modeled cases and 33 Python checks passed. I2C used 63 words with eight cycles of minimum drive and sample slack. The overlap used 36 words with 13 cycles of minimum drive slack. The prototype does not cover all eight pads or establish physical timing. No RTL changed.
AI vs human: Lingga authorized the prototype. OpenCode wrote and ran the exploration. No final encodings or blocks were approved.
Next: TASK-029, compare drive encodings for eight pads. G4 remains open.

## 035 · 2026-11-20: Lingga + OpenCode (TASK-029)
Did: Ran EVAL-007 as an exploration. Compared compact one- and two-pad instructions with an eight-pad vector. Replayed the critical protocol fixtures on the approved pin map.
Results: Each format passed 116 modeled cases. All 38 Python checks passed. Compact I2C used 63 words with 8 cycles of minimum drive slack, versus 74 words and 6 cycles for vector. An eight-pad edge used four queue entries with compact and one with vector. No production RTL changed.
AI vs human: Lingga authorized the comparison. OpenCode wrote and ran it and recommends compact for routine updates and a vector timing probe for wide updates. No final encoding or block was approved.
Next: TASK-030, probe issue and retirement timing at 60 MHz. G4 remains open.

## 036 · 2026-11-20: Lingga + OpenCode (TASK-030)
Did: Built and placed the EVAL-008 exploratory issue and pad-retirement slice for compact, vector and hybrid decoding. Simulated a directed hybrid queue and pad sequence.
Results: Hybrid placed setup slack was +4.566 ns at the slow corner. Fast hold slack was −0.199 ns overall and −0.037 ns for internal register paths. Hybrid placed slice area was 55,542 µm². The smoke check and all 38 Python model checks passed. No production RTL changed.
AI vs human: Lingga authorized the probe. OpenCode ran it and recommends carrying both formats into review. No final encoding or block was approved.
Next: TASK-031, draft the ISA and block review package. Full-chip fit and routed timing remain open.

## 037 · 2026-11-20: Lingga + OpenCode (TASK-031)
Did: Drafted the G4 review, candidate ISA table, DEC-004 and CHG-004. Linked every block to its planned unit check and recorded the remaining ISA and timing gaps.
Results: The draft carries compact and vector operations into review using EVAL-007 and EVAL-008 as evidence. No RTL, model or registered test changed.
AI vs human: Lingga authorized the review package. OpenCode drafted it. No pad format, block or gate was approved in this task.
Next: TASK-032, review DEC-004 and CHG-004. G4 remains open.

## 038 · 2026-11-20: Lingga + OpenCode (TASK-032)
Did: Recorded approval of DEC-004 and CHG-004. Updated the core, program store, drive and pad drafts and added decode, shift and output enable cases to the verification plan.
Results: Traceability was clean and all 38 Python model checks passed. Block interfaces and pin mapping did not change. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved keeping both timed pad formats in the draft ISA. OpenCode recorded the decision and applied the change. Neither the release opcodes nor G4 were approved.
Next: TASK-033, prototype generic host payload instructions.

## 039 · 2026-11-20: Lingga + OpenCode (TASK-033)
Did: Ran EVAL-009 as an exploration. Replaced benchmark reports and the fixed SPI transmit word with FIFO instructions in the overlap program. Drafted CHG-005.
Results: All 96 concurrent UART/SPI model cases and 41 Python checks passed. A directed check stalled one context on empty ingress and full egress without blocking the other. The program used 37 words with 13 cycles of minimum output admission slack. No production RTL changed.
AI vs human: Lingga authorized the prototype. OpenCode wrote and ran it. Lingga has not approved the payload operations or G4.
Next: TASK-034, review CHG-005.

## 040 · 2026-11-20: Lingga + OpenCode (TASK-034)
Did: Recorded approval of CHG-005. Added `host_get` and `host_put` to the ISA, core and host drafts. Planned checks for stalls, context isolation and reload with a pending payload operation.
Results: Traceability was clean and all 41 Python model checks passed. Host framing and pin mapping are unchanged. The opcodes, FIFO depth and simultaneous access rules are not frozen. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved the draft payload operations. OpenCode applied the change and reviewed the linked records. No block or gate was approved.
Next: TASK-035, prototype edge capture and elapsed-time instructions. G4 remains open.

## 041 · 2026-11-20: Lingga + OpenCode (TASK-035)
Did: Explored encoded edge save and interval arithmetic in EVAL-010. Replayed the RC5 benchmark and drafted CHG-006.
Results: All six modeled RC5 cases passed, including wrap at each rate. The 39-word program returned both expected frames. All 45 Python model checks passed. No production RTL or registered tests changed.
AI vs human: Lingga authorized the prototype. OpenCode modeled the instructions, wrote the RC5 program and proposed the behavior for review. Lingga has not approved the change or G4.
Next: TASK-036, review CHG-006. Two-register writeback and opcode allocation are not frozen.

## 042 · 2026-11-20: Lingga + OpenCode (TASK-036)
Did: Recorded approval of CHG-006. Updated the draft ISA and the core, capture and timer records. Added planned checks for edge polarity, wrap, interval writeback and reset.
Results: Traceability reported no errors or warnings. All 45 Python checks and all six RC5 model cases passed. The capture and timer interfaces did not change. The two-register writeback schedule and opcodes remain open. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved the edge capture and elapsed-time behavior for the draft ISA. OpenCode applied the change and reviewed the linked records. No block or gate was approved.
Next: TASK-037, specify timed wait and fence behavior across wrap.

## 043 · 2026-11-20: Lingga + Claude (TASK-037)
Did: Added a 24-bit guard model (`g4_guards.py`) and 13 directed checks. Compared four rules for `fence` and `wait_save` targets in EVAL-011 and proposed the `sticky` rule in CHG-007. `wait_save` without a saved time is now marked as unguarded in the model. `g4_edges.run_case` accepts a probe class.
Results: `sticky` passed 122/122 replays with cycle traces identical to the earlier model. `compare` also passed the replays but missed a level that arrived 2^23 + 1000 cycles after its guard opened. `strict` failed all 96 UART cases because the receiver arms a wait whose target has already passed. All 58 Python model checks passed. EVAL-006, EVAL-009 and EVAL-010 regenerate byte-identical results. Traceability reported no errors or warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga asked Claude to start TASK-037. Claude chose the candidate rules, built the model, ran the replays and drafted EVAL-011 and CHG-007. Lingga has not yet reviewed the proposal. No block, CHG or gate was approved.
Problems: The earlier model's fence and wait checks used unbounded elapsed time and would misbehave after 2^24 model cycles. Guard hardware cost is not measured.
Next: TASK-038, Lingga reviews CHG-007.

## 044 · 2026-11-20: Lingga + Claude (TASK-038)
Did: Recorded approval of CHG-007. Added the guard rule to BLK-CORE, BLK-CAPTURE, BLK-TIMER and the ISA draft. Added boundary, wrap and late-level checks to TEST-UNIT-001, TEST-UNIT-004 and TEST-UNIT-005. Moved the guard model into `g4_timing.py` and made `sticky` the default for `ISAProbe` and its subclasses. Added TASK-039.
Results: All 59 Python model checks passed. EVAL-003 through EVAL-011 regenerate byte-identical results. Traceability reported no errors or warnings. Block interfaces and SPECs did not change. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved the `sticky` guard rule for the draft ISA. Claude applied it and reviewed the linked records. No block or gate was approved.
Next: TASK-039, specify global fault, flush and pending-operation ordering.

## 045 · 2026-11-20: Lingga + Claude (TASK-039)
Did: Added an inert safe-edge hook to `g4_timing.py`, the stop model `g4_stop.py` and 5 directed checks. Compared a fault safe edge on F + 1 against one on F in EVAL-012. Proposed the fault, stop and halt ordering and host run states in CHG-008. Added TASK-040.
Results: 12,520 stopped runs (every issue point in three benchmarks under both rules, plus 6,096 host stop edges) met every check: no duplicate retirement, no lost update, no pad change after the safe edge, and matching traces before the stop. The two rules differ in 3 of 3,212 fault points. A stop can release a pad one cycle after its last change. All 64 Python model checks passed. EVAL-003 through EVAL-011 regenerate byte-identical results. Traceability reported no errors or warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga asked Claude to continue with TASK-039. Claude chose the rules to compare, built the model, ran the sweep and drafted EVAL-012 and CHG-008, including the proposed `DONE` and `FAULTED` behavior. Lingga has not reviewed the proposal. No block, CHG or gate was approved.
Problems: The first results file was 5.8 MB, so it now stores only summaries and failing rows. The timing benefit of the F + 1 rule is a guess; it is not measured.
Next: TASK-040, Lingga reviews CHG-008.

## 046 · 2026-11-20: Lingga + Claude (TASK-040)
Did: Recorded approval of CHG-008. Added the fault, stop and halt ordering and the `HALTED`/`RUNNING`/`DONE`/`FAULTED` run states to BLK-CORE, BLK-HOST, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, the ISA draft and the G4 review list. Added fault-edge, priority and run-state checks to TEST-UNIT-001, 003, 004, 006, 007 and TEST-INT-002. Added TASK-041.
Results: Traceability reported no errors or warnings. Block interfaces and SPECs did not change apart from the run state and fault record in `run_status`. No model code, production RTL or registered verification tests changed.
AI vs human: Lingga approved the ordering and both proposed choices: `DONE` holds the pads, and `DONE`/`FAULTED` keep payload FIFOs until `STOP`. Claude applied the change and reviewed the linked records. No block or gate was approved.
Next: TASK-041, settle the two-word `edge_delta` writeback.

## 047 · 2026-11-20: Lingga + Claude (TASK-041)
Did: Built a two-context register-file probe (`models/physical/regfile_probe.v`) with three ways to write the `edge_delta` high word, plus a random testbench and an IHP mapping runner. Added an optional extra writeback slot to the ISA model and an issue-cost study (`g4_writeback.py`) with 4 checks. Wrote EVAL-013 and applied CHG-009 (small) to BLK-CORE and TEST-UNIT-001. Added TASK-042 and TASK-043.
Results: All variants matched the reference over 4,000 random instructions; a seeded address bug gave 7,931 errors. Mapped areas: held word 25,098.7 µm², narrow port 24,437.4 µm², full second port 27,647.2 µm². The held word cost one extra issue per `edge_delta` and 1 cycle of RC5 sample slack, with no change to the other context's drive slack. All 68 Python model checks passed. EVAL-003 through EVAL-012 regenerate byte-identical results. Traceability reported no errors or warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga asked Claude to do TASK-041. Claude chose the options, built the probes and applied CHG-009 as a small change under AGENTS.md §7, without asking first; Lingga has not reviewed it yet. No block or gate was approved.
Problems: The generic Yosys cell count ranked the options differently from the mapped IHP area; the EVAL uses the mapped result. Register-file timing is not measured.
Next: TASK-042, payload FIFO depth and same-edge host/core access. Lingga to review CHG-009.

## 048 · 2026-11-20: Lingga + Claude (TASK-042)
Did: Built a payload FIFO probe with two same-edge rules (`models/physical/fifo_probe.v`), a random reference testbench, an IHP area runner and a shared mapping helper (`ihp_map.py`, now also used by the EVAL-013 runner). Added a host-rate, demand and UART-burst study (`g4_fifo_depth.py`) with 4 checks. Wrote EVAL-014 and proposed CHG-010. Added TASK-044 and made TASK-043 wait for it.
Results: Both rules matched the reference at depths 2–16; a seeded boundary bug gave 1,191 errors. Four depth-8 queues map to 45,196.7 µm² (3.74 % of the tile); bypass adds 1,184.8 µm². A payload READ takes 468 µs on the 250 kHz loader. Depth 8 holds every specified test's unpacked demand except 1-Wire (9 words). Continuous UART RX is sustainable only up to 19,200 baud; at 115,200 a depth-8 receiver absorbs 10 back-to-back bytes. The refactored EVAL-013 runner reproduces its areas exactly. All 72 Python model checks passed. Traceability reported no errors or warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga asked Claude to continue with TASK-042. Claude chose the rules and depths to compare, built the probes, counted the demand and drafted EVAL-014 and CHG-010. Lingga has not reviewed them. No block, CHG or gate was approved.
Problems: The UART burst limit is a real product limit, not a spec failure; Lingga must decide whether to document it or change the loader. The draft ISA cannot pack two received bytes per word without bit reversal.
Next: TASK-044, Lingga reviews CHG-010 and the burst-limit question.

## 049 · 2026-11-20: Lingga + Claude (TASK-045)
Did: Lingga asked for data before deciding the UART burst limit. Made the loader transport's SCK and frame overhead adjustable (defaults unchanged). Added provisional `READN`/`WRITEN` commands to the host model, a rate sweep (`g4_host_rate.py`) with 6 checks, a multi-word FIFO probe with a random testbench, and an area runner. Wrote EVAL-015 and linked it from CHG-010.
Results: At 115,200 baud and depth 8: 250 kHz single-word stops after 10 bytes; 2 MHz single-word after 47; 4 MHz single-word and 1 MHz with 4-word transfers sustain the stream in both directions. Multi-word transfers alone do not help at 250 kHz. The synchronizer model passes up to 4 MHz (59 ns reply margin) and fails at 8 MHz; 1 MHz leaves 434 ns. Multi-word FIFO access adds 304.8 µm² at depth 8. The 250 kHz load time matches EVAL-004 (13.6 ms); 1 MHz loads in 3.5 ms. All 78 Python model checks passed. EVAL-003 through EVAL-014 regenerate byte-identical results. Traceability reported no errors or warnings. No production RTL, agreed record or registered test changed.
AI vs human: Lingga asked Claude to model the options first. Claude chose the sweep ranges, designed the provisional commands, ran the models and recommended 1 MHz with 4-word transfers. The tight-overhead case is Claude's guess. Lingga has not chosen an option.
Problems: The first multi-word testbench reported a count mismatch caused by a testbench race; quiescing the core before the final check fixed it, and a seeded bug still gives 5,879 errors. Board and pad delays are not modeled.
Next: TASK-044, Lingga decides CHG-010 and the loader option.

## 050 · 2026-11-20: Lingga + Claude (TASK-044)
Did: Recorded Lingga's approval of CHG-010 and of option D from EVAL-015. Applied CHG-010 (registered-status FIFO rule, depth 8) to BLK-HOST, BLK-CORE, TEST-UNIT-001 and TEST-UNIT-007. Wrote CHG-011 and DEC-005, which replaces DEC-002: same SPI0 transport and pins, 1 MHz SCK, and `READN`/`WRITEN` with up to four words. Marked DEC-002 `replaced`. Updated BLK-HOST, BLK-PADS, the micro-architecture README, the G4 review list, the ISA draft, TEST-UNIT-007, TEST-SYS-005 and TEST-SYS-010.
Results: Traceability reported 0 errors and 2 warnings: finished TASK-021 and TASK-023 still point to the replaced DEC-002, which is correct history. Re-checked BLK-PROGRAM, SPEC-HOST-001 and SPEC-RST-002; none depends on the clock rate. No model code, production RTL or registered verification tests changed.
AI vs human: Lingga told Claude to follow its recommendations: approve CHG-010 and choose the 1 MHz, four-word option. Claude wrote DEC-005 and CHG-011 from EVAL-015 and applied both changes. No block or gate was approved.
Next: TASK-043, replay all baseline and non-target programs on the draft ISA. Board check of 1 MHz SPI remains open.

## 051 · 2026-11-20: Lingga + Claude (TASK-043)
Did: Recorded that Lingga accepted CHG-009 as applied and that the two trace-checker warnings stay as correct history (no tool change). Wrote native draft-ISA programs for UART TX/RX, SPI, I2C, WS2812 and 1-Wire with host payload (`g4_suite.py`), and replayed them with RC5 and the overlap case against the independent G3 monitors. Added a prototype `shift_lsb` operation (exploration only) and 3 checks. Wrote EVAL-016 and proposed CHG-012. Added TASK-046.
Results: 914 of 914 cases passed, including the full UART RX baud-error and start-phase sweep (740 cases), all SPI modes at 100 kHz and 1 MHz, all I2C variants at both rates, and timer wrap. Images use 15 to 70 words. The monitors reject UART TX without bit reversal, a wrong I2C address and a short WS2812 pulse. All 81 Python model checks passed. EVAL-003 through EVAL-015 regenerate byte-identical results. Traceability reported 0 errors and the 2 accepted warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga asked Claude to close the open decisions and do TASK-043. Claude wrote the programs and the prototype, chose to sample 1-Wire presence instead of waiting, and proposed CHG-012. Lingga has not reviewed CHG-012.
Problems: The draft ISA cannot send LSB first without host bit reversal. The first 1-Wire program waited for presence with no timeout and copied a write-0 pulse at the 60 µs minimum; both were changed (sampled presence, 65 µs pulse, worst margin 62 clocks).
Next: TASK-046, Lingga reviews CHG-012. Then the G4 block review and full-core timing check.

## 052 · 2026-11-20: Lingga + Claude (TASK-046)
Did: Recorded Lingga's approval of CHG-012. Applied it: `shift_pin` bit 20 selects LSB-first output in the ISA draft, BLK-CORE and TEST-UNIT-001. Replaced the prototype `shift_lsb` in the model with the order bit and added an encoding check. At Lingga's request, wrote the EVAL-017 plan for a wait timeout (I2C clock stretching) and added TASK-047.
Results: Order 0 encodes bit-identically to the old `shift_pin`. EVAL-003 through EVAL-016 regenerate byte-identical results, and all 82 Python model checks passed. Traceability reported 0 errors and the 2 accepted warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved CHG-012 and asked for a plan for the I2C stall. Claude applied the change and wrote the plan with four options (host stop, software polling, timed wait, watchdog). Lingga has not reviewed the plan.
Next: TASK-047, run the EVAL-017 plan, then the G4 block review.

## 053 · 2026-11-20: Lingga + Claude (TASK-047)
Did: Ran the EVAL-017 plan. Added `g4_timeout.py` (I2C program variants with a status register, a stuck-SCL peer, a two-context I2C+SPI runner, host-stop and watchdog models) and a prototype `wait_to` in the ISA model. Added area probes for timed wait slots and a watchdog with a directed testbench, and 5 checks. Wrote the EVAL-017 results and proposed CHG-013. Added TASK-048.
Results: The timed wait passed 14/14 I2C regression and 8/8 stuck-bus cases, detected stuck SCL at the limit (18 cycles early from 64-cycle units) and never disturbed the SPI context. Host stop and the watchdog detected every stuck bus but stopped SPI after 4–5 of 6 exchanges. Software polling failed: at 16 cycles it faulted under contention; at 32–64 cycles it stretched the next SCL clock to 161–193 clocks (window 150–157) and once starved SPI. Guarded timed slots cost +5,479 µm², unguarded ones less than synthesis noise, the watchdog 6,753 µm². All 87 Python model checks passed. Earlier affected EVALs regenerate byte-identical results. Traceability reported 0 errors and the 2 accepted warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved running the plan. Claude built the models and probes and recommends the unguarded timed wait (C2). Lingga has not reviewed CHG-013.
Problems: The first two-context runs faulted because the I2C program's 16-cycle start lead was too short with another context issuing; it now uses 64 cycles. The first unguarded area probe forced every wait unguarded and gave a misleadingly small area; it was fixed. The repeated-START stuck case first used the wrong clock count. Several summary-print bugs cost reruns.
Next: TASK-048, Lingga reviews CHG-013. Then the G4 block review and full-core timing check.

## 054 · 2026-11-20: Lingga + Claude (TASK-048)
Did: Lingga approved CHG-013 (unguarded timed wait). While applying it, the model showed it fails every I2C case: programs run ahead of the pins, so the wait sees SCL still high before the queued fall. Claude stopped and reported. The EVAL-017 claim that the guard was unnecessary was wrong; the earlier passing prototype had kept the guard. Claude measured the alternatives under SPI contention. Lingga then approved the guarded version, which Claude applied to the ISA draft, BLK-CORE, BLK-CAPTURE, TEST-UNIT-001, TEST-UNIT-004 and TEST-SYS-009. EVAL-017 was rewritten with a correction note. Added TASK-049.
Results: Guarded `wait_to` passed 14/14 regression, 9/9 stuck-bus cases and 154/154 runs with SPI busy, with a worst I2C margin of 2 clocks (same as `wait_save`). The unguarded version with a fence passed with 0 clocks of margin and fails without the fence. Both timed versions first faulted under contention with SDA sampled 14 cycles after the rise; sampling at 28 fixed it. All 89 Python model checks passed. Affected earlier EVALs regenerate byte-identical results. Traceability reported 0 errors and the 2 accepted warnings. No production RTL changed and no registered verification tests ran.
AI vs human: Lingga approved CHG-013 twice: first the unguarded version on Claude's wrong recommendation, then the guarded version after Claude reported the error with data. Claude made the error, found it while applying the change and corrected the records.
Problems: A recommendation went to Lingga based on a prototype that did not match the proposed semantics. Future CHGs should be checked against a model of the exact proposed behavior before asking for approval.
Next: TASK-049, prepare the G4 block review sheets.

## 055 · 2026-11-20: Lingga + Claude (TASK-049)
Did: Read all seven block records against CHG-005 to CHG-013 and fixed stale text: BLK-CORE (run status, ISA and encoding sentences, re-fetch option, paragraph order), BLK-CAPTURE (CHG-013 interface fields, edge timeout wording, options text), BLK-TIMER (24-bit width settled) and BLK-DRIVE (options text). At Lingga's request, drew one internal diagram per block in the ARCH-B style. Lingga pointed Claude to the OpenCode drawio skill: Claude followed its hardware-architecture house style and preset, generated the `.drawio` files with `scripts/block_diagrams.py`, checked them with the skill's `validate.py`, inspected draft PNG exports, and exported SVGs through the Windows draw.io install. Wrote the G4 block review sheets and added TASK-050 and TASK-051.
Results: Seven `blk-*_v1` diagram pairs (SVG 20–49 KB, vector text only); after two layout passes no edge crosses another or passes through a block except the expected enclosure warnings. Every block has a unit test; the G4 gate's only open points are the seven block agreements. Traceability reported 0 errors and the 2 accepted warnings. No model code, production RTL or registered tests changed.
AI vs human: Lingga asked for the review and for diagrams if the implementations were fixed, and redirected Claude to the drawio skill. Claude judged all seven structures fixed enough to draw, marking the core's pipeline as subject to the timing check, and recommends agreeing all seven blocks. Lingga has not agreed any block yet.
Problems: The first diagram pass had edges through blocks, crossings and labels on the enclosure; a second layout pass fixed them. The review sheet's first headings duplicated block IDs and broke the trace check; they were renamed.
Next: TASK-050, Lingga reviews and agrees the blocks; TASK-051, full-core timing probe.

## 056 · 2026-11-22: Lingga + OpenCode (TASK-052)
Did: Added the G2 spec links to the ISA draft and distinguished required behavior from draft instruction choices. Made one editable draw.io book with a chip sequence and seven linked block sequences. Exported SVG views and linked them from the block records, G4 review sheets and micro-architecture index.
Results: All eight diagrams passed structural validation with no warnings. Checked draft renders, all eight SVG exports, 69 Markdown links and 36 internal page targets. No RTL, model, block contract or approval status changed.
AI vs human: Lingga approved the documentation work and asked for chip and block levels. OpenCode chose how to split the sequence views and wrote the ISA traceability table. Lingga has not agreed the blocks.
Problems: The first layout triggered false overlap warnings where phase bands crossed lifelines. A separate annotation layer removed those warnings. Shortened a note that ran past its band.
Next: TASK-050, Lingga reviews and agrees the blocks; TASK-051, full-core timing probe.

## 057 · 2026-11-22: Lingga + OpenCode (TASK-050)
Did: Recorded Lingga's approval of all seven block contracts.
Results: The seven block records are agreed. The ISA encoding and the formal G4 gate remain open.
AI vs human: Lingga approved TASK-050 and asked OpenCode to run TASK-051. OpenCode updated the records without changing behavior or marking G4 passed.
Problems: The full-core timing and area check is still outstanding.
Next: Run TASK-051 and present the G4 gate check for approval.

## 058 · 2026-11-22: Lingga + OpenCode (TASK-051, EVAL-018 exploration)
Did: Built a full-core placement probe in `models/physical/` with the loadable store, both contexts, real register file, saved-request retry, guarded capture and timed pad drive. Ran Icarus, Yosys and OpenROAD. No production RTL or agreed contract changed.
Results: The placed probe used about 0.381 mm². At 60 MHz, slow setup missed by 10.226 ns overall and 8.939 ns internally. Fast hold missed by 0.198 ns overall and 0.055 ns internally. The directed probe simulation and all 89 Python model checks passed. Registered project tests did not run.
AI vs human: Lingga requested the probe. OpenCode built it and recommends isolating retry selection from validation and commit before considering more stages. Lingga has not approved a follow-up or passed G4 formally.
Problems: The full issue and retry paths missed setup although the earlier pad slice met it. The probe excludes the host and has no CTS or routing. Python test discovery by folder failed because the tests use relative imports; loading the fully qualified test modules passed.
Next: Ask Lingga for formal G4 approval and whether to run the follow-up probe. Do not freeze the core pipeline on this result.

## 059 · 2026-11-22: Lingga + OpenCode (G4 approval)
Did: Recorded Lingga's approval of G4 and moved the project to G5.
Results: The G4 checker reported MET, zero errors and the two accepted historical warnings. The gate records the block contracts, not physical timing or an ISA freeze.
AI vs human: Lingga approved G4 and authorized the timing follow-up. OpenCode recorded the approval and did not change the block contracts.
Problems: EVAL-018 did not meet 60 MHz.
Next: Run the exploratory follow-up without changing production RTL.

## 060 · 2026-11-22: Lingga + OpenCode (TASK-053, EVAL-019 exploration)
Did: Compared a rerun control, a split saved-request validator and a split validator with carry-save deadline sums. Kept the issue schedule and production RTL unchanged.
Results: The best variant improved slow internal setup slack from −7.445 ns to −5.265 ns and added 5,369 µm² of placed cells. It still missed 60 MHz. All variants passed the Icarus checks with identical 228-sample traces; all 89 existing Python benchmark checks passed. No registered project tests ran.
AI vs human: Lingga authorized the follow-up. OpenCode implemented and measured the probes. Lingga has not chosen a pipeline or approved a staged probe.
Problems: The cycle-to-register-file path still dominates slow setup. Fast hold still fails between the pin synchronizer stages. The first parameterized placement run failed because Yosys renamed the top; giving the parameterized top its original name fixed it.
Next: Ask whether to try a registered select/commit boundary. Replay the timing-sensitive workloads if issue latency changes.

## 061 · 2026-11-22: Lingga + OpenCode (TASK-054, EVAL-020 exploration)
Did: Placed three issue variants and replayed Fast-mode I2C and concurrent UART RX/SPI on each probe RTL. Compared pin activity and payload against the existing independent monitors.
Results: Registered retry selection passed 124/124 cases and had +9.615 ns slow setup slack from saved request to queue, but missed internal setup by 1.499 ns overall. Adding a stage to each fresh instruction met internal setup by 0.302 ns. It passed 20/124 replay cases: eight contended I2C cases faulted and 96 UART/SPI cases missed only the expected chip-select schedule. Directed smoke checks and all 89 Python benchmark tests passed. No registered project tests ran.
AI vs human: Lingga approved the experiment. OpenCode built and measured the probes and recommends keeping the retry boundary as a candidate, not adopting the global extra stage. No production RTL or agreed contract changed.
Problems: The first replay harness discarded pin bits because it reused an iterator for membership tests. Materializing the pin set fixed it before the archived runs. Fast internal hold and overall setup still fail on both staged variants.
Next: Ask whether to narrow the fresh instruction-to-writeback path while keeping the tested retry boundary. Replay the timed workloads before selecting any new schedule.

## 062 · 2026-11-22: Lingga + OpenCode (TASK-055, EVAL-021 exploration)
Did: Compared separate fresh writeback with and without fetch-slot predecode. Kept the registered retry boundary and existing fresh issue schedule. Replayed both candidates and ran clock-tree synthesis and setup/hold repair on separate writeback.
Results: Both variants passed 124/124 RTL protocol replays. Directed tests and all 89 Python benchmark tests passed. Separate writeback was the better placed candidate. After repair it had +0.040 ns setup, +0.081 ns internal hold, and −0.014 ns overall hold at a synthetic host input. The repaired probe used 0.510 mm² of cells, excluding the host. No registered tests ran.
AI vs human: Lingga authorized the experiments. OpenCode recommends separate writeback as the next implementation candidate. No production RTL, contract or gate changed.
Problems: The shell timed out while OpenROAD was still repairing hold. Captured the completed container log and parsed all three phases. The near-zero setup margin and the hold miss leave routed timing open.
Next: Review the one-cycle change to expired-retry detection before adopting the schedule. The directed test confirms no issue or payload transfer from the other runnable context on the fault edge. Check timing and area with the real host and routed design.

## 063 · 2026-11-22: Lingga + OpenCode (G4 reopened)
Did: Marked G4 as reopened in the status board and put G5 on hold.
Results: The seven block records, production RTL and `g4-uarch` tag did not change. The tag records the prior approval. The checker still reports `MET` for the existing block records, not human approval.
AI vs human: Lingga withdrew gate approval pending a decision review. OpenCode recorded that decision. No individual block approval was withdrawn.
Problems: The core retry schedule and its expired-request fault edge need a decision. Review the other open block decisions before reapproval.
Next: Record the remaining decisions and update the affected records after review. Ask Lingga to reapprove G4 before starting production RTL.

## 064 · 2026-11-22: Lingga + OpenCode (TASK-056, EVAL-022 exploration)
Did: Tested expired drive retries while another context becomes ready. Compared same-cycle retry, registered retry and a variant that faults on selection when it selects an already-expired drive. Added a G4 decision review and proposed CHG-014.
Results: The extra edge can expose an older pad update before safe. Both registered variants reject a retry when credit first opens on its final legal edge. The control admits it. The new variant passed all 124 protocol replays. All 89 Python model checks passed separately.
AI vs human: Lingga requested data before making decisions. OpenCode recommends preserving final-edge admission and has not adopted a schedule or changed a contract.
Problems: The selection-fault variant does not recover final-edge admission. Its clock-tree probe stopped at the hold-repair buffer cap without a final timing report.
Next: Ask Lingga whether to preserve final-edge admission. Compare options for the chosen rule and close the other G4 evidence gaps before reapproval.

## 065 · 2026-11-22: Lingga + OpenCode (TASK-057, EVAL-023 and EVAL-024 exploration)
Did: Tested two designs that keep the final legal retry edge. Compared retained timeout storage with a precomputed expiry in simulation and mapping. Exercised the draft instruction map and host command framing.
Results: Both bypass variants recovered the edge but missed slow setup by 7.6 to 9.2 ns. The precomputed-expiry capture was 1,338.5 µm² smaller but used 18 more flops. The opcode map had no duplicates, and the boundary corpus round-tripped. The host commands behaved as documented, including an interrupted reply. All 89 Python model checks passed separately; no registered test ran.
AI vs human: Lingga asked for evidence before deciding. OpenCode recommends keeping same-cycle retry, keeping both encodings provisional, and keeping stored `Rt` until the block is placed.
Problems: The `pad` corpus first used the ISA-draft field layout, which lacks the order bit the model already has. Switched to the suite's map. One shell loop lost its variable when run through the Windows shell; moved it into a checked-in script.
Next: Ask Lingga to confirm the four recommendations, then reapprove G4.

## 066 · 2026-11-22: Lingga + OpenCode (TASK-058)
Did: Recorded Lingga's approval of all four G4 decision recommendations and closed CHG-014 as rejected.
Results: No block contract, ISA field, timeout interface or production RTL changed. Same-cycle retry, the provisional opcode map, stored `Rt` and provisional host status values stand. The trace checker reports 0 errors and the two accepted warnings.
AI vs human: Lingga approved all recommendations. OpenCode recorded them and did not mark G4 itself.
Problems: The micro-architecture gate still needs Lingga's explicit approval before RTL starts.
Next: Ask for formal G4 approval, then tag the gate and start G5.

## 067 · 2026-11-22: Lingga + OpenCode (TASK-059, EVAL-025 exploration)
Did: Placed the agreed same-cycle retry with the faster separate writeback, then ran clock-tree synthesis and setup/hold repair on it and on a registered-host version. Replayed the 124 protocol cases and the directed retry checks on the core.
Results: After repair, setup is -0.023 ns bare and +0.037 ns with the registered host boundary; hold passes at +0.080 ns. Repaired cell area is 511,920 to 517,017 um2. The critical path is the run-control and payload-eligibility cloud, not the writeback. Replay passed 124/124 and the directed checks passed. All 89 Python model tests passed separately.
AI vs human: Lingga asked for the two decisive experiments before deciding. OpenCode ran them and does not claim timing closure; 23 to 37 ps is not routing margin.
Problems: The registered host run initially failed endpoint extraction because flattening prefixes inner names with `dut.`; the extractor now ignores that prefix. The bare repair ends 23 ps short, so the result is at the edge, not closed.
Next: Ask for formal G4 approval, then optimize the run-control cloud in G5 and check the integrated routed design.

## 068 · 2026-11-22: Lingga + OpenCode (G4 reapproved)
Did: Recorded Lingga's reapproval of G4 and opened G5. Added TASK-060 (timebase and program store RTL) and TASK-061 (run-control cloud).
Results: The G4 checker reports MET with 0 errors and the two accepted warnings. G4 is tagged `g4-uarch-r2`; the earlier `g4-uarch` tag stays as history. No block contract changed.
AI vs human: Lingga approved the gate after the decision review and EVAL-025. OpenCode recorded the approval and created the follow-up tasks.
Problems: The 60 MHz margin is 23 to 37 ps before routing, so closure is still open. The two encodings remain provisional.
Next: TASK-060, then TASK-061, then the integrated routed timing check.

## 069 · 2026-11-23: Lingga + OpenCode (TASK-060)
Did: Implemented the 24-bit cycle timer and 128-word program store. Added TEST-UNIT-005 and TEST-UNIT-002 to the default RTL simulation.
Results: Both modules passed Verilator lint. Cocotb passed 3 of 3 tests, including the template smoke test. The store test read all 128 words, then loaded a 1-word image and checked bounds faults.
AI vs human: Lingga asked OpenCode to start G5 work. OpenCode implemented and tested the two agreed blocks without changing either contract.
Problems: The tests use loader state inputs and check timer consumer rules against sampled counts in Python. They do not test the real host, core, or timed I/O. Area and routed timing remain open.
Next: TASK-061. Measure a shorter run-control path without moving any host-visible edge.

## 070 · 2026-11-23: Lingga + OpenCode (TASK-062)
Did: Drafted three external pin specs and one system test in CHG-015. Linked the proposal from the Pins and electrical section.
Results: The proposal records the fixed host pin map, programmable pad behavior, and release and hold rules. The agreed specs, gate statuses, and RTL are unchanged. The G2 checker reports MET with no errors and the two known warnings.
AI vs human: Lingga asked OpenCode to draft the missing pin spec. OpenCode assembled the draft from the agreed pin map and pad contracts. Approval is pending.
Problems: The pin map and board behavior still need hardware verification. No new system test ran.
Next: Ask Lingga to approve CHG-015 before adding the specs and test to the baseline.

## 071 · 2026-11-23: Lingga + OpenCode (TASK-063)
Did: Added SPEC-PIN-001 through SPEC-PIN-003, linked them from BLK-PADS, and added TEST-SYS-014 to the verification plan.
Results: Rechecked the pad contract and its dependent test plans against the new specs. The trace checker reports no errors and the two known warnings. G5 remains the current stage.
AI vs human: Lingga approved CHG-015. OpenCode applied the approved wording and updated the trace links. No RTL or gate status changed.
Problems: TEST-SYS-014 remains planned. Board wiring and electrical behavior still need verification under TEST-ACC-004.
Next: TASK-061, the run-control timing evaluation.

## 072 · 2026-11-23: Lingga + OpenCode (TASK-064)
Did: Published the revision 3 Draw.io source and SVG. Used the same IDs in the overview links and the text diagram.
Results: All seven diagram labels match the block records. Draw.io validation reported no errors or warnings. The render showed all labels without clipping. The geometry and wiring match revision 2.
AI vs human: Lingga asked for labels that match the block records. OpenCode updated the figure and links without changing the design.
Problems: None. No RTL or gate status changed.
Next: TASK-061, the run-control timing evaluation.

## 073 · 2026-11-23: Lingga + OpenCode (TASK-061, EVAL-026 exploration)
Did: Added a probe variant that qualifies FIFO transfers per context without adding a cycle. Reused the existing arbitration and run-control checks.
Results: Both variants passed the directed simulation and matched all 362 trace records. Both passed all 124 protocol replays with matching cycle-trace digests. The candidate mapped to 365,790.298 µm², up 164.506 µm² from the current baseline. That is a mapping result, not a timing result.
AI vs human: Lingga approved running the probe comparison. OpenCode implemented and tested the candidate in the model only. No decision or production RTL changed.
Problems: Docker Desktop's Linux engine was unavailable, so the OpenROAD placement and clock-tree comparison could not run. TASK-061 remains blocked.
Next: Start Docker Desktop's Linux engine. Run both probe variants through placement and clock-tree repair with the same settings.

## 074 · 2026-11-23: Lingga + OpenCode (TASK-065, EVAL-026 physical comparison)
Did: Ran the registered-host baseline and candidate through placement, clock-tree synthesis, and repair at 60 MHz. Archived the timing reports.
Results: Repaired setup was −4 ps for the baseline and −19 ps for the candidate. Both passed hold at +80 ps. The candidate used 1,041 µm² less cell area after repair. All three existing cocotb tests still passed.
AI vs human: Lingga started Docker Desktop and asked OpenCode to continue. OpenCode ran and recorded the comparison. No architecture decision, gate status, or production RTL changed.
Problems: Neither probe met setup. The reported worst paths start at the cycle counter and end at the register file. These are pre-route estimates.
Next: Recommend implementing the agreed BLK-CORE without the variant and using integrated timing to choose the next optimization.

## 075 · 2026-11-23: Lingga + OpenCode (TASK-066)
Did: Implemented BLK-CORE with the agreed round-robin schedule and draft encoding. Added TEST-UNIT-001 with stubbed fetch, timed I/O, and host FIFOs.
Results: Verilator lint, Verilog-2005 elaboration, and generic Yosys synthesis passed. Cocotb passed all four tests. The new core test checked saved retries, timestamp arithmetic, and the F+1 safe signal.
AI vs human: Lingga asked OpenCode to implement the agreed core. OpenCode kept the provisional encodings and did not carry forward the EVAL-026 variant.
Problems: The chip wrapper still uses the template. The real I/O, host, and 60 MHz routed timing remain unverified.
Next: Implement the timed output queue and its unit test.

## 076 · 2026-11-23: Lingga + OpenCode (TASK-067)
Did: Implemented the four-slot timed output queue. Added a directed and seeded randomized scoreboard for TEST-UNIT-003.
Results: Verilator lint, Verilog-2005 elaboration, and generic Yosys synthesis passed. All five cocotb tests passed. The scoreboard checked exact deadline retirement, same-edge slot reuse, full-width updates, and fault-to-flush ordering.
AI vs human: Lingga asked OpenCode to continue with the agreed queue. OpenCode implemented BLK-DRIVE without changing the schedule, pad registers, or wrapper.
Problems: The queue test stubs the fault source. Core and pad integration, area, and routed timing remain unverified.
Next: Implement BLK-CAPTURE and TEST-UNIT-004.

## 077 · 2026-11-23: Lingga + OpenCode (TASK-068)
Did: Implemented the two independent capture slots and added TEST-UNIT-004.
Results: Verilator lint, Verilog-2005 elaboration, and generic Yosys synthesis passed. All six cocotb tests passed. The new test checked simultaneous observations, held timestamps across wrap, match priority on the expiry edge, and fault-to-flush ordering.
AI vs human: Lingga asked OpenCode to continue with input capture. OpenCode implemented the agreed timeout storage and guard rules without changing the wrapper.
Problems: The test feeds synchronized samples and stubs the fault source. Integration, area, and routed timing remain open.
Next: Implement BLK-PADS and TEST-UNIT-006.

## 078 · 2026-11-23: Lingga + OpenCode (TASK-069)
Did: Implemented the pad adapter with the agreed dedicated host pins, two-stage input synchronization, and registered protocol outputs. Added TEST-UNIT-006.
Results: Verilator lint, Verilog-2005 elaboration, and generic Yosys synthesis passed. All seven cocotb tests passed. The new test checked mixed push-pull and open-drain updates and all 16 reset, deselect, safe, and update combinations.
AI vs human: Lingga asked OpenCode to continue with the agreed pad adapter. OpenCode implemented and tested it without changing the pin map or chip wrapper.
Problems: The adapter still uses stubbed host and update inputs in tests. No routed timing or electrical checks ran.
Next: Implement BLK-HOST and TEST-UNIT-007.

## 079 · 2026-11-23: Lingga + OpenCode (TASK-070)
Did: Implemented the four depth-eight payload FIFOs. Added a standalone scoreboard for staging, release, and simultaneous core and host access.
Results: Verilator lint, Verilog-2005 elaboration, and generic Yosys synthesis passed. All eight cocotb tests passed. TEST-UNIT-008 checked transfer sizes 1 through 4 at all nine occupancies, plus 512 seeded cycles.
AI vs human: Lingga asked OpenCode to continue BLK-HOST. OpenCode implemented the FIFO subtask under the agreed depth and no-pass-through rule. No interface contract or gate changed.
Problems: The FIFO test does not exercise SPI framing or CRC. BLK-HOST is not complete and the wrapper is unchanged.
Next: TASK-071, the SPI host loader and TEST-UNIT-007.

## 080 · 2026-11-23: Lingga + OpenCode (TASK-071)
Did: Implemented SPI framing, CRC validation, image and run control, and host commands over the payload FIFOs. Added TEST-UNIT-007.
Results: Verilator lint, Verilog-2005 elaboration, and generic Yosys synthesis passed. All nine cocotb tests passed, including the template smoke test. The G5 checker reports MET with no errors and the two known warnings.
AI vs human: Lingga asked OpenCode to implement the loader. OpenCode kept the host encodings provisional and did not approve or tag G5.
Problems: The loader tests stub the core and program-store boundary. The chip wrapper, board timing, and routed timing remain unverified.
Next: Ask Lingga to approve G5 before chip integration.

## 081 · 2026-11-23: Lingga + OpenCode (TASK-072, G5 sign-off)
Did: Recorded G5 approval and opened G6. Prepared the `g5-rtl` tag for publication on `origin`.
Results: G5 checks as met with no errors and the two known warnings. All seven blocks are implemented and all eight tracked unit tests pass.
AI vs human: Lingga approved tagging and pushing G5. OpenCode recorded the approval and handled the git operations.
Problems: The wrapper still uses the template. Chip integration, board timing, and routed timing remain open.
Next: Connect the blocks in the wrapper and run TEST-INT-002.

## 082 · 2026-11-23: Lingga + OpenCode (TASK-073)
Did: Wired all seven RTL blocks into the Tiny Tapeout wrapper and listed the sources and pin assignments in `info.yaml`. Added the pin-only nominal SPI smoke test and directed wrapper checks for TEST-INT-002.
Results: All 10 cocotb cases and all five G4 stop model tests passed. The fault-edge pad trace matched the model: an update due on F reached the pads once, and the update on F + 1 did not. Verilator lint, Icarus Verilog-2005 elaboration, and generic Yosys synthesis passed.
AI vs human: Lingga approved proceeding with wrapper integration and load/run/stop verification. OpenCode made the changes, ran the checks, and recorded the evidence. No interface, spec, encoding, or gate approval changed.
Problems: Simulated host recovery does not verify RP2350 firmware or the board. Full-chip fit, gate-level behavior, and routed timing at 60 MHz remain unverified.
Next: Run TEST-INT-001 on the wrapper under timed-I/O contention.

## 083 · 2026-11-23: Lingga + OpenCode (TASK-074)
Did: Added the TEST-INT-001 wrapper test. Replayed UART RX with 1 MHz SPI, and 10 µs stretched Fast-mode I2C with SPI. Added directed cases for concurrent capture, vector drive, same-cycle retry, and overcommit across timer wrap.
Results: All 11 contention scenarios, all 11 cocotb cases, and 12 Python model tests passed. The queue reached four entries, issue wait reached four clocks, and the smallest acceptance-to-deadline margin was 11 clocks. The intentionally late request faulted without driving its pad.
AI vs human: Lingga approved continuing with shared-issue verification. OpenCode built and ran the test and recorded the results. No RTL, encoding, or gate approval changed.
Problems: The contention test seeds the counter for wrap and uses accelerated host SPI. This is not evidence for board SPI rate, tile fit, or routed 60 MHz timing.
Next: Verify the external pin matrix in TEST-SYS-014.

## 084 · 2026-11-23: Lingga + OpenCode (TASK-075)
Did: Added the pin-only system test. At 1 MHz host SPI, rotated unowned input sampling, push-pull drive, and open-drain drive across all eight pads. Added exact-edge reset, deselect, STOP, and fault checks, plus a `DONE` hold case.
Results: All 13 pin scenarios passed. `uio_out` and `uio_oe` matched the G4 model on every checked clock. The five unused dedicated inputs toggled without affecting host or pad behavior. All 12 cocotb tests, nine Python model tests, and Verilator lint passed.
AI vs human: Lingga approved running TEST-SYS-014. OpenCode implemented the test, ran it, and recorded the evidence. No RTL, agreed spec, or gate approval changed.
Problems: This test covers the RTL interface, not connector wiring, pull-up values, or routed timing.
Next: Verify reset convergence and state independence in TEST-SYS-002.

## 085 · 2026-11-23: Lingga + OpenCode (TASK-076)
Did: Added cold and warm reset simulation at 60 MHz and a two-copy formal harness with independent initial state and common inputs.
Results: The three simulations produced identical traces from reset edge four, and the full cocotb regression passed all 13 tests. The four-clock convergence proof and 12-step bounded check passed. The unbounded proof hit its 120 s limit with no counterexample.
AI vs human: Lingga approved working on TEST-SYS-002. OpenCode wrote and ran the tests and kept the spec and gate open. No production RTL changed.
Problems: The proof does not yet cover arbitrary-length host and program activity after reset. Try separate proofs that valid reads cannot observe stale program or payload data.
Next: Verify reload with a fresh DUT under TEST-SYS-003 while the reset proof remains open.

## 086 · 2026-11-23: Lingga + OpenCode (TASK-077)
Did: Ran one SPI-loaded image, then reset and loaded a different image on a separate instance that had never been clocked. Left the first image's held output and pending host reply intact.
Results: TEST-SYS-003 passed at a 60 MHz chip clock and 1 MHz host SPI. Both pad traces matched the G4 model. The second instance returned only its own sample. All 14 cocotb tests passed.
AI vs human: Lingga approved the fresh-DUT reload check. OpenCode added and ran it. No RTL, agreed spec, or gate approval changed.
Problems: This models power loss in RTL simulation, not a board power cycle. The unbounded reset proof remains open.
Next: Prove the valid-read properties for the program store and payload queues before retrying TEST-SYS-002.

## 087 · 2026-11-23: Lingga + OpenCode (TASK-078)
Did: Added formal monitors for the loader's written prefix, the store's valid fetches, and the two contexts' readable FIFO slots. Bound the monitors to the unchanged RTL. Retried the full-chip proof using the proven loader and FIFO invariants.
Results: All three storage checks passed by induction. The four-clock and 12-step checks still pass, and RTL lint is clean. The guided full-chip proof timed out after 120 s without a counterexample.
AI vs human: Lingga approved the storage proofs and full-chip retry. OpenCode wrote and ran them. No RTL, spec, or gate approval changed.
Problems: The storage results do not prove equality of all post-reset chip outputs. TEST-SYS-002 remains open.
Next: Prove equality of valid transactions at block interfaces, then use those results to compose the pin proof.

## 088 · 2026-11-23: Lingga + OpenCode (TASK-079)
Did: Added an inductive relation between both copies' live state and interface signals. Used the proven loader and FIFO invariants to handle storage not cleared by reset.
Results: Boolector proved the base case and temporal induction. Equal external inputs produce identical outputs from reset edge four onward, with no time bound. TEST-SYS-002 passes and closes TASK-076.
AI vs human: Lingga approved continuing the proof. OpenCode built and ran it and recorded the result. No production RTL, agreed specification, or gate approval changed.
Problems: The proof is for digital RTL. It does not cover routed timing or analog reset behavior.
Next: Verify UART TX framing and bit periods in TEST-SYS-004.

## 089 · 2026-11-23: Lingga + OpenCode (TASK-080)
Did: Loaded the G4 UART TX example over 1 MHz SPI at all five specified baud rates. Compared the value and enable on pad 5 with the model each clock and decoded the observed frames with the UART monitor.
Results: TEST-SYS-004 passed at all rates. The monitor decoded 25 frames and measured 150 single-bit intervals, including stop-to-start transitions. Maximum bit-period error was 0.032% against the ±1% limit. TX held idle high in `DONE` and released on `STOP`.
AI vs human: Lingga approved continuing with UART TX verification. OpenCode implemented and ran the test. No production RTL, agreed specification, or gate approval changed.
Problems: The test covers RTL simulation at a 60 MHz clock, not board signal quality or routed timing.
Next: Verify UART RX baud-error tolerance, start-edge phase, and continuous receive with `READN` in TEST-SYS-005.

## 090 · 2026-11-23: Lingga + OpenCode (TASK-081)
Did: Used a free-running 60 MHz RTL fixture to sweep UART RX baud error and start phase. Ran a separate continuous 64-byte stream with SPI `READN` at 1 MHz while UART traffic was active.
Results: TEST-SYS-005 passed 810 tolerance cases in Verilator. Icarus returned all 64 stream bytes in order, and the egress FIFO never filled. All 16 selected Icarus regression tests passed. RTL lint passed.
AI vs human: Lingga approved continuing with UART RX verification. OpenCode implemented and ran the tests and recorded the results. No production RTL, agreed specification, or gate approval changed.
Problems: The tests verify digital RTL, not board signal quality or firmware throughput.
Next: Run the SPI mode and rate matrix in TEST-SYS-006.

## 091 · 2026-11-23: Lingga + OpenCode (TASK-082)
Did: Ran all four SPI modes at 100 kHz and 1 MHz through the wrapper. Each case exchanged two asymmetric bytes in both directions under one chip-select assertion.
Results: TEST-SYS-006 passed all eight cases. The independent target decoded MOSI and returned the expected MISO bytes. Every half-period equalled nominal, and the monitor rejected a deliberately wrong sample edge. The observed pin trace and capture times matched the G4 reference. The full cocotb regression passed all 18 tests, and RTL lint is clean.
AI vs human: Lingga approved continuing with SPI verification. OpenCode implemented and ran the test and recorded the results. No production RTL, agreed specification, or gate approval changed.
Problems: The result covers digital RTL at a 60 MHz clock. Board timing and electrical margins remain open.
Next: Verify I2C Standard and Fast mode timing and open-drain drive in TEST-SYS-007.

## 092 · 2026-11-23: Lingga + OpenCode (TASK-083)
Did: Ran Standard- and Fast-mode I2C traffic through the wrapper with ideal pull-ups, as a STOP followed by a new START and as a repeated START. Measured the resolved bus against every row of the timing table.
Results: TEST-SYS-007 passed all four cases. Standard mode ran at 97.9 kHz and Fast mode at 392.2 kHz. The tightest margin was 13 clocks in Standard mode and 3 clocks in Fast mode. The chip only pulled low or released, and the monitor rejects wrong-rate traffic and false stretch claims. The full cocotb regression passed all 19 tests, and RTL lint is clean.
AI vs human: Lingga approved continuing with I2C verification. OpenCode implemented and ran the test and recorded the results. No production RTL, agreed specification, or gate approval changed.
Problems: Pull-ups are ideal in simulation. Board rise and fall times remain open under the electrical checks.
Next: Verify I2C read/write and ACK/NACK handling in TEST-SYS-008.

## 093 · 2026-11-24: Lingga + OpenCode (TASK-084)
Did: Ran multibyte writes and reads, a write followed by a repeated-START read, an address NACK and a data-byte NACK at 100 kHz and 400 kHz. Compared the bus with the G4 reference and checked ACK bits, START/STOP order and reported results.
Results: TEST-SYS-008 passed all eight cases. Successful transfers returned `0x3A 0xD2`. Both NACK trials ended with STOP and a reported failure, with no further byte on the bus. TEST-SYS-007 still passes after the test refactor, and the monitor rejects wrong ACK patterns.
AI vs human: Lingga approved continuing with I2C verification. OpenCode implemented and ran the tests and recorded the results. No production RTL, agreed specification, or gate approval changed.
Problems: The full suite was last run at TASK-083; this task ran the I2C module alone to keep the edit isolated. Target clock stretching is still untested.
Next: Verify I2C target clock stretching in TEST-SYS-009.

## 094 · 2026-11-24: Lingga + OpenCode (TASK-085 to TASK-087)
Did: Finished I2C stretching, the I2C stretch timeout, and the three non-target benchmarks. The timeout case used the CHG-013 timed wait with an SPI context running in parallel. The benchmarks used the existing model programs, assembled locally and loaded through the SPI loader.
Results: TEST-SYS-009 passed six finite-stretch cases. TEST-SYS-015 passed four held-bus cases: the timeout fired at 59,982 of 60,000 cycles, both lines were released, and six SPI exchanges stayed correct. TEST-SYS-013 passed WS2812 (`A5 12 3C 40 E7 81`), 1-Wire (full ROM) and RC5 (both frames, including wrap). No production RTL changed.
AI vs human: Lingga asked to finish every remaining G6 test. OpenCode wrote and ran them. No production RTL, agreed specification, or gate approval changed.
Problems: The remaining G6 tests need a released toolchain (SPEC-PROG-001), a 60 MHz hardening run (SPEC-PHY-001), and Lingga's post-freeze protocol choice (SPEC-PROG-002).
Next: Ask Lingga about the toolchain, the clock constraint and the post-freeze protocol.

## 095 · 2026-11-24: Lingga + OpenCode (TASK-088 to TASK-090)
Did: Built the released toolchain (`sw/asm.py`, `sw/build.py`, eight sources), the RP2350 driver model, and the post-freeze PS/2 receiver. Set `CLOCK_PERIOD` to 16.667 ns and filled the project metadata so hardening could run.
Results: TEST-SYS-011, TEST-SYS-010 and TEST-SYS-012 all pass. The assembler matches the model encoding word for word; both host tests load and recover correctly; the PS/2 receiver decoded `1C 53 A6` with odd parity on frozen revision 42e7f8c. Hardening could not start because Docker Desktop was not running.
AI vs human: Lingga approved the toolchain, the 60 MHz constraint and the PS/2 choice. OpenCode did the work and recorded the results. CHG-016 (encoding freeze) still awaits approval.
Problems: TEST-SYS-001 and SPEC-PHY-001 need the routing run; nothing else is open for G6.
Next: Start Docker Desktop, run hardening, and record routed timing and tile fit.

## 096 · 2026-11-24: Lingga + OpenCode (TASK-091)
Did: Started Docker Desktop, ran the full hardening flow on the 8×4 template with a 60 MHz constraint, and recorded the result as EVAL-027.
Results: The flow failed timing. Setup is −4.054 ns at the slow corner with 1177 violating endpoints; hold is −0.0097 ns at the fast corner. Typical and fast setup pass. DRC, LVS and antenna pass. The die is 1724 × 711 µm at 56.8 % utilization. TEST-SYS-001 is now failing, so G6 is blocked.
AI vs human: Lingga approved the constraint change and the run. OpenCode ran it and recorded the numbers. The choice between lowering the clock target and changing the RTL is Lingga's.
Problems: Rough arithmetic puts a 50 MHz target about 0.7 ns short and 40 MHz about 4.3 ns clear, but a new constraint changes placement, so these are not predictions.
Next: Ask Lingga whether to lower the clock target or change the RTL.

## 097 · 2026-11-24: Lingga + OpenCode (EVAL-027 diagnosis)
Did: Read the post-route timing reports and classified the failing paths.
Results: All 1,000 reported setup paths start at `rst_n`; the worst runs about 17.4 ns through reset-enable logic after a 3.333 ns input delay. Resets are written synchronously, so `rst_n` becomes data on roughly 5,000 flop inputs.
AI vs human: Lingga asked for the diagnosis before choosing a fix.
Problems: Moving `rst_n` to asynchronous reset pins changes the RTL and reopens the frozen revision.
Next: Lingga decides between the asynchronous-reset change and a lower clock.

## 098 · 2026-11-24: Lingga + OpenCode (CHG-017)
Did: Converted every flop to an asynchronous `rst_n` reset, kept flush/fault/start synchronous, and added a reset-released gate to the program-store write enable. Updated the four block tests that assumed a synchronous clear.
Results: RTL lint passes, all block tests pass, and the composed reset proof still passes. The system suite passed 18 of 19 tests; the only failure was the toolchain test's expected image list, which now includes the PS/2 image and passes. TEST-SYS-012 passed on the new revision `59205c9`. The 60 MHz hardening rerun and the RC5 and UART RX tolerance reruns are in progress.
AI vs human: Lingga chose the asynchronous-reset fix on 2026-11-24 and kept the 60 MHz target.
Problems: TEST-SYS-012 must rerun on the new frozen revision.
Next: Finish the system suite and the hardening rerun, then record EVAL-028.

## 099 · 2026-11-24: Lingga + OpenCode (CHG-017 follow-up)
Did: The first asynchronous-reset hardening run still showed 1177 setup violations starting at `rst_n`. Traced them to combinational enables that still included `rst_n`: the loader's `flush`/`enabled`, drive and capture `enabled`, the core's `go` and `fault_safe`, and the payload `can_write`. Removed `rst_n` from all of them and updated the drive-queue model accordingly.
Results: Lint, all block tests, reset, host and PS/2 tests pass. A second 60 MHz hardening run, RC5 and the UART tolerance sweep are running.
AI vs human: Lingga approved the reset change; this refinement stays inside it.
Problems: The first retry only fixed hold (0 violations) and left setup at −3.985 ns because of these enables.
Next: Record the second hardening result as EVAL-028.

## 100 · 2026-11-24: Lingga + OpenCode (EVAL-028)
Did: Ran two more 60 MHz hardening runs after the reset work, archived the third, and classified the remaining paths.
Results: Hold is fixed (+0.105 ns worst) in both runs. Setup fell from −4.054 to −3.985 ns with async reset alone, then −4.786 ns after removing rst_n from the enables. The worst path is now register to register at 22.165 ns against 17.38 ns required, through about 15 ALU levels. A further 996 reports are reset recovery.
AI vs human: OpenCode ran and recorded. The choice between a pipeline stage and a lower clock is Lingga's.
Problems: 60 MHz still misses by about 4.8 ns; the reset net also needs buffering.
Next: Ask Lingga whether to pipeline the core or lower the clock.

## 101 · 2026-11-24: Lingga + OpenCode (timing decision)
Did: Presented the three-run timing evidence and the remaining 4.8 ns shortfall.
Results: Lingga chose to pipeline the core execute stage, scheduled later. TEST-SYS-001 stays failing and G6 stays open until that work lands. The frozen revision stays `1ad975f` in the meantime.
AI vs human: Lingga made the decision; OpenCode recorded it.
Problems: The chip does not meet 60 MHz yet.
Next: Finish the final regression and commit; pipeline the core in a later session.

## 102 · 2026-11-24: Lingga + OpenCode (final G6 regression)
Did: Ran the complete suite on the final asynchronous-reset RTL.
Results: 29 of 30 tests pass, including both non-target benchmarks, the toolchain, the host driver, PS/2 and every protocol test. Only `test_routed_timing` fails, because the routed design misses 60 MHz. Trace check is clean; the two known DEC-002 history warnings remain.
AI vs human: OpenCode ran the suite and recorded it. Lingga had deferred the core pipeline.
Problems: G6 cannot close until the pipeline lands and hardening passes.
Next: Pipeline the core execute stage (TASK-092) in a later session.

## 103 · 2026-11-27: Lingga + OpenCode (TASK-093, CHG-016)
Did: Froze the instruction words and host command and reply status bytes in the toolchain and block records. No RTL or software behavior changed.
Results: TEST-SYS-011 built eight images and ran the four baselines through the loader. The relevant core, store, host, and integration tests passed.
AI vs human: Lingga approved CHG-016. OpenCode updated the records and reran the tests.
Problems: None for the encoding freeze.
Next: No more encoding work planned. Timing remains open under TASK-092.

## 104 · 2026-11-27: Lingga + OpenCode (TASK-092, EVAL-029 exploration)
Did: Mapped routed setup start and end points to named signals before cutting the execute path.
Results: The worst path is `host.enabled` to `core.regs[0][7]` at −4.786 ns. Host control starts 940 of the 1,000 reported failing data paths; 489 of those host-origin paths end outside the core. The reported reset recovery and removal checks pass.
AI vs human: Lingga authorized continuing after the encoding freeze. OpenCode attributed the paths, paused the pipeline, and proposed CHG-018. Lingga has not approved CHG-018.
Problems: A core-only pipeline cannot close all failing paths. No RTL or flow settings changed, and G6 remains blocked.
Next: Ask Lingga to approve a physical enable/flush fanout trial before deciding whether to pipeline.

## 105 · 2026-11-27: Lingga + OpenCode (TASK-094, EVAL-030 exploration)
Did: Started post-global-route design and timing repair from the archived checkpoint in a separate LibreLane run. No RTL, clock, or Tiny Tapeout configuration changed.
Results: Both repair passes completed; final routing and extracted timing are pending. Five focused RTL simulations passed, including the safe-edge and PS/2 cases. The composed reset proof passed its base case and timed out in induction.
AI vs human: Lingga approved CHG-018 for a physical-only trial. OpenCode set per-run overrides and ran the checks.
Problems: 60 MHz is not yet verified. TEST-SYS-002 is suspect after the inconclusive proof rerun. The timing test also uses a tile area smaller than the IHP template; no test threshold changed.
Next: Record the candidate's extracted timing and physical checks, compare path groups, and repeat the reset proof before sign-off.

## 106 · 2026-11-27: OpenCode (TASK-094 results)
Did: Archived extracted timing and compared path groups after the CHG-018 reroute.
Results: Slow setup improved by 0.581 ns to −4.205 ns, with 1,164 violating endpoints. The worst path still starts at `host.enabled`. Hold, reported recovery/removal, routing DRC, Magic DRC, LVS, and antenna checks passed.
AI vs human: Lingga approved the physical trial. OpenCode analyzed the result and proposed CHG-019. Lingga has not approved an RTL change.
Problems: The candidate was not adopted. G6 remains blocked by setup and the inconclusive reset proof rerun.
Next: Decide whether to prototype same-cycle local control distribution under CHG-019. Defer the core pipeline until its need can be measured separately.

## 107 · 2026-11-27: OpenCode (full regression result)
Did: Checked the completed `bash scripts/sim.sh` run and reran the G6 trace check.
Results: 29 of 30 checks passed on unchanged RTL. TEST-SYS-001 was the only failure and read the baseline timing report (−4.786 ns), not the unadopted CHG-018 candidate (−4.205 ns). The trace checker found no errors.
AI vs human: OpenCode verified the results. Lingga has not approved CHG-019.
Problems: Routed setup still fails. The formal reset proof remains inconclusive despite the passing reset simulation.
Next: Await the CHG-019 decision; repeat the formal reset proof before sign-off.

## 108 · 2026-11-27: Lingga + OpenCode (TASK-095, EVAL-031 exploration)
Did: Built a local-write candidate on `experiment/chg019` (`52fd92d`) and started an isolated hardening run, a side-by-side pin comparison, and reset proof.
Results: Lint passed. The synthesized capture D sinks reachable from `host.enabled` dropped from 159 to 107. The core and host counts did not change. No routed result yet.
AI vs human: Lingga approved the prototype, not adoption. OpenCode implemented and tested it outside `main`.
Problems: The remaining shared control paths may still dominate. The frozen RTL and G6 status are unchanged.
Next: Collect the candidate's pin and reset results, then compare routed timing and decide whether further changes are warranted.

## 109 · 2026-11-27: OpenCode (TASK-095 contention and reset results)
Did: Recorded TEST-INT-001 with the candidate and reference timers set to the same epochs. Reran the candidate reset proof with a longer timeout.
Results: All 11 contention scenarios passed, including timer wrap and queue overcommit. The candidate pins matched the frozen reference. The candidate reset base case and induction both passed in 171 s.
AI vs human: OpenCode recorded the result. Lingga approved the prototype only; adoption remains undecided.
Problems: The results apply to the candidate only. The baseline reset proof rerun and 60 MHz timing remain open on `main`.
Next: Collect the broader simulation and extracted timing results.

## 110 · 2026-11-27: OpenCode (TASK-095 broader simulation)
Did: Checked the broad candidate simulation log against its cocotb XML.
Results: All 16 selected tests passed. The shell reported a quoting error after the tests finished. The current script passes its syntax check and ran the separate contention comparison successfully.
AI vs human: OpenCode recorded the candidate results. Lingga has not approved adoption.
Problems: This is not routed timing evidence. No main branch test or gate status changed.
Next: Compare extracted timing with the frozen baseline and CHG-018 trial.

## 111 · 2026-11-27: OpenCode (TASK-095 routed result)
Did: Archived the CHG-019 metrics and compared the extracted paths with the frozen baseline and CHG-018.
Results: Worst setup improved by 1.714 ns versus the frozen baseline to −3.072 ns, with 1,116 violating endpoints. The worst paths now start at the shared cycle counter. Hold, reported recovery/removal, routing DRC, Magic DRC, LVS, and antenna checks passed.
AI vs human: Lingga approved the prototype only. OpenCode measured it and left `main` unchanged.
Problems: The 60 MHz target still fails. The baseline reset proof rerun remains open.
Next: Trace the shared-counter and drive-queue paths (TASK-096) before proposing an RTL change.

## 112 · 2026-11-27: OpenCode (TASK-096, EVAL-032 exploration)
Did: Traced the routed timer and queue paths down to the comparator inputs and checked the one-slot lookahead recurrence in Python.
Results: 884 of 1,000 reported failing paths crossed the same drive deadline comparator. The lookahead model passed 65,536 small-width cases and 8,192 selected 24-bit cases. No RTL changed.
AI vs human: Lingga approved the path analysis. OpenCode prepared CHG-020, which has not been approved for an RTL trial.
Problems: The 60 MHz target still fails. Lookahead can introduce a new path into the deadline-match flops; the model does not measure it.
Next: Ask Lingga whether to prototype CHG-020 on top of the CHG-019 candidate.

## 113 · 2026-11-27: Lingga + OpenCode (TASK-097, EVAL-033 exploration)
Did: Built `7a44efc` on `experiment/chg020`. Started pin comparison, reset proof, and hardening in isolation.
Results: Lint and TEST-UNIT-003 passed. The directed full-queue test retired two updates at `0xFFFFFF`, reused a slot on that edge, and drove its replacement at `0x000000`.
AI vs human: Lingga approved the prototype, not adoption. OpenCode implemented and tested it outside `main`.
Problems: The 60 MHz result is not yet known. G6 and the frozen RTL on `main` are unchanged.
Next: Record the wider functional checks and compare routed timing against CHG-019 before recommending adoption or another change.

## 114 · 2026-11-27: OpenCode (TASK-097 candidate reset proof)
Did: Checked the formal reset result for candidate `7a44efc`.
Results: The base case and induction passed in 165 s. The result applies to CHG-020, not the frozen RTL on `main`.
AI vs human: OpenCode recorded the proof. Lingga approved the prototype only.
Problems: The baseline proof timeout and G6 status are unchanged.
Next: Record the pin comparison and routed timing when those runs finish.

## 115 · 2026-11-27: OpenCode (TASK-097 candidate simulation)
Did: Checked the CHG-020 simulation log and cocotb XML for `7a44efc`.
Results: All 16 selected tests passed. The top-level comparison found no pin mismatch with `1ad975f`, including all 11 contention scenarios. GNU Make warned about file timestamps, but compilation and simulation completed.
AI vs human: OpenCode recorded the results. Lingga approved the prototype only.
Problems: The results do not establish routed timing. The frozen RTL and G6 status on `main` are unchanged.
Next: Compare extracted 60 MHz timing against CHG-019 and the frozen baseline.

## 116 · 2026-11-28: OpenCode (TASK-097 routed results)
Did: Compared the three routed revisions at all corners. Mapped the slow-corner paths and checked setup into and out of the four new match flops. Archived the metrics and path evidence in EVAL-033.
Results: CHG-020 fails slow setup at −3.178 ns with 1,115 violating endpoints. Worst slack is 1.608 ns better than frozen RTL and 0.106 ns worse than CHG-019. Two core wait-target comparisons account for all 1,000 reported failing paths. Hold and reported recovery and removal pass.
AI vs human: OpenCode analyzed the routed prototype. Lingga approved that prototype only. No candidate merged and no new RTL trial started.
Problems: TEST-SYS-001 still fails. The separate baseline reset proof timeout keeps TEST-SYS-002 suspect. G6 stays blocked.
Next: Ask Lingga to approve a model of next-cycle wait-target predicates before any follow-on RTL trial. Keep TASK-092 deferred.

## 117 · 2026-11-28: Lingga + OpenCode (TASK-098, EVAL-034 exploration)
Did: Compared the existing wait predicates with a one-edge lookahead in a reduced scheduler model.
Results: All arithmetic checks passed. The eight directed traces matched on 22 edges, including queue reuse across wrap, guard hits while busy, and pad release on stop, deselect, reset, or fault.
AI vs human: Lingga approved modeling only. OpenCode ran the model and recorded CHG-021 as a proposal. No RTL changed.
Problems: The model does not measure setup or prove RTL behavior. G6 remains blocked by routed timing and the baseline reset proof timeout.
Next: Ask Lingga whether to approve the isolated CHG-021 trial. Keep TASK-092 deferred.

## 118 · 2026-11-28: Lingga + OpenCode (TASK-099, EVAL-035 exploration)
Did: Built CHG-021 as `2cdabb7` on `experiment/chg021` and started the pin comparison, candidate reset proof, and 60 MHz hardening. Moved the unchanged TASK-087 entry between TASK-086 and TASK-088.
Results: Lint and TEST-UNIT-001 passed. The directed test checked a retry at `0xFFFFFF`, rejection at the `0x000000` deadline, and a fence hit at that same wrap edge.
AI vs human: Lingga approved the isolated trial and requested numeric task order. OpenCode implemented and tested the candidate without changing production RTL.
Problems: Routed timing and the wider candidate checks are pending. The baseline reset proof timeout still blocks G6 separately.
Next: Record the completed checks and compare routed slack and path groups with CHG-019 and CHG-020.

## 119 · 2026-11-28: Lingga + OpenCode (TASK-099 through TASK-102, timing exploration)
Did: Reran the baseline reset proof, corrected the timing test footprint check, and started two independent timing trials. EVAL-036 runs physical repair from the CHG-019 checkpoint. EVAL-037 isolates execute operands on a branch based on CHG-021.
Results: The frozen baseline reset proof passed in 186 s. The CHG-021 proof passed in 128 s. The footprint check accepts all three archived IHP 8×4 reports. The frozen report still fails setup. CHG-022 passed lint and the core unit test.
AI vs human: Lingga authorized routine timing work without more approvals while preserving the target and existing constraints. OpenCode recorded and started the isolated trials. No production RTL, encoding, constraint, or gate approval changed.
Problems: The timing trials are still in progress. The separate baseline reset simulation passed and TEST-SYS-002 is passing for frozen RTL. No routed closure result yet.
Next: Compare extracted slack at all corners and trace remaining critical paths. Run full sign-off checks on any promising result before adoption.

## 120 · 2026-11-28: OpenCode (TASK-102 candidate reset result)
Did: Reran the composed reset proof on CHG-022 at `3236099`.
Results: The base case and induction passed in 237 s. The three focused simulations passed earlier, including all 11 frozen pin contention scenarios.
AI vs human: OpenCode ran the check under Lingga's timing-closure authorization. No production RTL or constraints changed.
Problems: Routed slack remains open. Passing reset does not establish timing or full equivalence.
Next: Compare CHG-022 extracted results to its CHG-021 parent before choosing the next change.

## 121 · 2026-11-28: OpenCode (TASK-099 candidate simulation result)
Did: Checked the frozen pin comparison and cocotb results for CHG-021 at `2cdabb7`.
Results: All 16 selected tests passed, with no skips. All 11 contention scenarios matched the frozen pin trace. The boundary test also passed.
AI vs human: OpenCode recorded the results under Lingga's timing-closure authorization. No candidate merged.
Problems: Simulation and the earlier reset proof do not establish routed timing.
Next: Compare extracted results from the three timing trials.

## 122 · 2026-11-28: OpenCode (TASK-101 and TASK-103, physical timing exploration)
Did: Compared extracted timing after extra global-route repair on CHG-019. Started the same repair from CHG-021's checkpoint.
Results: Worst slow setup improved from −3.072 ns to −2.372 ns. There are still 1,106 violating endpoints. The worst path crosses the context 1 wait-target comparison. Hold and routing DRC passed.
AI vs human: OpenCode ran the trials under Lingga's timing-closure authorization. No production settings or RTL changed.
Problems: The CHG-019 repair trial still misses 60 MHz. It did not run Magic DRC or LVS.
Next: Compare the CHG-021 and CHG-022 timing reports and the CHG-021 repair run when available.

## 123 · 2026-11-28: OpenCode (TASK-099 and TASK-104, timing exploration)
Did: Compared CHG-021 extracted STA and mapped the worst paths. Built CHG-023 to select request data before late retry qualification, then started the pin, reset, and timing checks.
Results: CHG-021 slow setup regressed to −4.295 ns with 1,120 violating endpoints. The worst path crosses retry arbitration and an execute operand mux. CHG-023 passed lint and three focused simulations, including all 11 frozen pin contention scenarios.
AI vs human: OpenCode ran these isolated trials under Lingga's timing-closure authorization. No candidate merged and no timing constraints changed.
Problems: CHG-021 misses 60 MHz. The remaining physical results and the other timing trials are not yet available.
Next: Compare CHG-022, CHG-023, and CHG-021 with physical repair before choosing the next base.

## 124 · 2026-11-28: OpenCode (TASK-104 candidate reset result)
Did: Checked the composed reset proof for CHG-023 at `c32e04f`.
Results: The base case and induction passed in 198 s.
AI vs human: OpenCode recorded the proof under Lingga's timing-closure authorization. No candidate merged.
Problems: This proof checks reset independence. It does not establish timing closure or equivalence to frozen RTL.
Next: Compare the extracted timing reports before choosing the next trial.

## 125 · 2026-11-28: OpenCode (TASK-102, TASK-105, TASK-106 timing exploration)
Did: Measured CHG-022 after routing. Started physical repair from its checkpoint. Built CHG-024 at `9cee7ed` and started pin comparison, reset proof, and routing.
Results: CHG-022 gained 2.063 ns over CHG-021, reaching −2.232 ns with 842 violating endpoints. Hold and routing DRC passed. The registered fetch context launches 834 reported failures. CHG-024 passed lint and the core unit test.
AI vs human: OpenCode ran isolated trials under Lingga's timing-closure authorization. Production RTL and clock constraints did not change.
Problems: CHG-022 still fails 60 MHz. The run stopped after STA and does not establish full sign-off.
Next: Compare the outstanding extracted results and check whether the read-bank flop reduces the fetch context's load.

## 126 · 2026-11-28: OpenCode (TASK-106 candidate simulation)
Did: Checked the focused simulation results for CHG-024 at `9cee7ed`.
Results: Three tests passed with no failures or skips. All 11 contention scenarios matched frozen RTL at the pins. The boundary test also passed.
AI vs human: OpenCode recorded the results under Lingga's timing-closure authorization. No RTL was merged.
Problems: The reset proof and extracted timing remain open for this candidate.
Next: Verify the mapped read-bank flop and compare its slack against CHG-022.

## 127 · 2026-11-28: OpenCode (TASK-106 candidate reset result)
Did: Checked the composed reset proof on CHG-024 at `9cee7ed`.
Results: The base case and induction passed in 234 s, including the assertion that the selectors agree during a live fetch.
AI vs human: OpenCode recorded the proof under Lingga's timing-closure authorization. No RTL was merged.
Problems: The result checks reset and read-bank agreement, not full equivalence or timing closure.
Next: Use extracted timing to check the two selector paths against CHG-022.

## 128 · 2026-11-28: OpenCode (TASK-103 physical timing result)
Did: Compared CHG-021 with post-global-route repair against its standard run and prior timing trials.
Results: Worst slow setup improved by 0.934 ns to −3.361 ns, with 1,106 violating endpoints. The worst path still launches from `core.wait_kind[0][0]`. Hold and routing DRC passed.
AI vs human: OpenCode ran the trial under Lingga's timing-closure authorization. No RTL or constraints changed.
Problems: Repaired CHG-021 still misses 60 MHz and trails standard CHG-022. The trial did not run Magic DRC or LVS.
Next: Compare the outstanding CHG-022 repair, CHG-023, and CHG-024 timing results.

## 129 · 2026-11-28: OpenCode (TASK-105 physical timing result)
Did: Compared extracted timing after extra global-route repair on CHG-022 and archived the metrics and slow paths.
Results: Worst slow setup lost 0.274 ns, ending at −2.506 ns with 844 violating endpoints. The same fetch-context path still dominates. Hold and routing DRC passed.
AI vs human: OpenCode ran the trial under Lingga's timing-closure authorization. No RTL or constraints changed, and the repair was not adopted.
Problems: Both CHG-022 runs still miss 60 MHz. The repair reduced capacitance violations but worsened setup at every corner.
Next: Compare CHG-023 and CHG-024 against standard CHG-022.

## 130 · 2026-11-28: OpenCode (TASK-104 timing result and follow-up trials)
Did: Compared extracted CHG-023 timing. Started a synthesis fanout trial on CHG-022 and an early wait-payload RTL trial on CHG-023.
Results: CHG-023 reached −2.090 ns slow setup with 552 violating endpoints. Hold and routing DRC passed. The worst path starts at an opcode bit and ends at a wait-payload flop. CHG-025 passed lint and the directed core test.
AI vs human: OpenCode ran the isolated trials under Lingga's timing-closure authorization. No candidate was merged. The clock constraint, tile footprint, and public encodings did not change.
Problems: CHG-023 still misses 60 MHz. The follow-up runs have not produced extracted timing.
Next: Compare CHG-024 and the new trial results. Verify the exact candidate before adoption if it closes timing.

## 131 · 2026-11-28: OpenCode (TASK-108 functional checks)
Did: Compared CHG-025 at `ad992dc` against frozen pins and proved the core equivalent to its CHG-023 parent for valid transfers. Reran the composed reset proof separately.
Results: All three focused simulations passed, including all 11 pin-contention cases. The reset proof passed in 165 s. The core proof passed by induction in 11 s and verified that speculative payload stays hidden until a wait is installed.
AI vs human: OpenCode ran these checks under Lingga's timing-closure authorization. No production RTL was changed.
Problems: Extracted timing is still pending. The core comparison does not prove full-chip equivalence against the frozen revision.
Next: Compare the routed result with CHG-023 and trace the longest remaining path.

## 132 · 2026-11-28: OpenCode (TASK-109 target arithmetic trial)
Did: Started CHG-026 from CHG-025 to shorten the decode-to-target path. The stamp and offset sum no longer waits for the decoded immediate.
Results: Lint and the core-level equivalence proof passed, with induction and base case taking 19 s total. Focused simulation and routing started.
AI vs human: OpenCode ran this isolated trial under Lingga's timing-closure authorization. No production RTL, timing constraint, or encoding changed.
Problems: The routing result is not known. The added sum could shift the worst path or increase area.
Next: Compare all routed metrics against the respective parents. Keep G6 blocked until the exact candidate passes 60 MHz setup and full verification.

## 133 · 2026-11-28: OpenCode (TASK-109 pin comparison)
Did: Checked the focused simulation results for CHG-026 at `2c308f8`. Started the composed reset proof on the same candidate.
Results: All three simulations passed. All 11 contention scenarios matched frozen RTL at the pins. The boundary checks passed.
AI vs human: OpenCode ran the isolated checks under Lingga's timing-closure authorization. No RTL was merged.
Problems: The reset proof and extracted timing remain pending.
Next: Compare CHG-026 and CHG-025 using the extracted reports.

## 134 · 2026-11-28: OpenCode (TASK-109 reset result)
Did: Checked the composed reset proof for CHG-026 at `2c308f8`.
Results: Boolector passed the base case and induction in 197 s.
AI vs human: OpenCode ran the proof under Lingga's timing-closure authorization. No production RTL changed.
Problems: The proof checks reset independence. Routed 60 MHz timing remains unverified.
Next: Compare CHG-026 and CHG-025 using the extracted reports.

## 135 · 2026-11-28: OpenCode (TASK-106 routed result)
Did: Compared CHG-024 with its CHG-022 parent. Checked both selectors in the mapped netlists and archived the extracted results.
Results: Synthesis and routing retained the separate selector flop. `host.enabled` replaced `core.fetch_ctx` as the worst launch point. Slow setup regressed to −3.267 ns with 811 violating endpoints. Hold and routing DRC passed.
AI vs human: OpenCode evaluated the isolated candidate under Lingga's timing-closure authorization. No candidate was merged and no constraints changed.
Problems: One antenna violation remains. The wrapper reported an error after LibreLane saved the results. Future runs execute LibreLane as the wrapper's final process.
Next: Compare the remaining fanout and RTL trials with their parents. CHG-023 remains the best measured candidate.

## 136 · 2026-11-28: OpenCode (TASK-107 ABC fanout result)
Did: Compared the CHG-022 run at ABC fanout 32 with the standard run at fanout 10. Archived the extracted metrics and slow paths.
Results: Synthesis shortened the fetch-context buffer tree. The routed tree grew deeper, and slow setup fell to −3.832 ns with 1,104 violating endpoints. Hold and routing DRC passed.
AI vs human: OpenCode ran the isolated trial under Lingga's timing-closure authorization. No RTL or timing constraints changed. The override was not adopted.
Problems: The older wrapper reported a shell error after LibreLane saved the metrics. This trial still misses 60 MHz.
Next: Compare CHG-025 and CHG-026 using the extracted reports. CHG-023 remains the best measured candidate.

## 137 · 2026-11-28: OpenCode (TASK-108 through TASK-110 routed comparisons)
Did: Archived CHG-025 and CHG-026 timing. Started CHG-027 with the arithmetic change alone on CHG-023.
Results: CHG-025 reached −3.885 ns. CHG-026 recovered to −2.701 ns with 458 violating endpoints. CHG-023 still has the best worst slack at −2.090 ns. CHG-027 passed lint, the core proof against CHG-023, and three focused simulations. All 11 contention scenarios matched frozen pins.
AI vs human: OpenCode ran isolated trials under Lingga's timing-closure authorization. Production RTL, encodings, and constraints did not change.
Problems: All measured candidates miss 60 MHz. The older wrappers for CHG-025 and CHG-026 returned errors after LibreLane had saved the metrics.
Next: Record CHG-027's reset proof. Compare its extracted slack and path groups against CHG-023 and CHG-026.

## 138 · 2026-11-28: OpenCode (TASK-110 reset result)
Did: Checked the composed reset proof for CHG-027 at `d37c56a`.
Results: Boolector passed the base case and induction in 142 s.
AI vs human: OpenCode ran the isolated check under Lingga's timing-closure authorization. Production RTL and the gate status did not change.
Problems: The reset proof does not establish routed 60 MHz timing.
Next: Compare CHG-027's extracted slack and path groups against CHG-023 and CHG-026.

## 139 · 2026-11-28: OpenCode (TASK-099 full-flow result)
Did: Archived CHG-021's final metrics and compared them with the extracted STA record.
Results: Magic DRC, Netgen LVS, and routing antenna checks passed. The final metrics match the earlier timing record. Slow setup remains at −4.295 ns with 1,120 violating endpoints.
AI vs human: OpenCode recorded the completed trial under Lingga's timing-closure authorization. No RTL was merged and the G6 status did not change.
Problems: LibreLane saved the final views but exited with code 1 because the slow corner failed setup.
Next: Compare CHG-027 with CHG-023 when its routed timing is available.

## 140 · 2026-11-28: OpenCode (TASK-110 result and TASK-111 fetch trial)
Did: Archived CHG-027's routed metrics and started CHG-028. The new candidate moves fetch qualification after the program-data register.
Results: CHG-027 reduced slow setup violations from 552 to 219, but worst slack worsened to −2.472 ns. The worst path runs from `core.fault_pending` into the instruction register. CHG-028 passed lint and the core proof that invalid instruction data does not affect state or valid transfers.
AI vs human: OpenCode ran isolated trials under Lingga's timing-closure authorization. No candidate was merged. The target, footprint, and encodings did not change.
Problems: The standalone store proof initially failed on the parent and candidate because its scoreboard counted writes blocked by reset release. The corrected check passed for CHG-028. No candidate has met routed 60 MHz timing.
Next: Check CHG-028's pin comparison, composed reset proof, and routed timing.

## 141 · 2026-11-28: OpenCode (TASK-111 functional results)
Did: Recorded CHG-028's focused simulation and composed reset evidence in EVAL-046.
Results: All four simulations passed, including TEST-SYS-012. All 11 contention scenarios matched frozen pins. Boolector passed the composed reset proof in 122 s. The program-store unit test also passed, checking response timing and all 128 addresses.
AI vs human: OpenCode recorded the checks under Lingga's timing-closure authorization. No RTL was merged or gate approved.
Problems: The extracted timing result was not yet available.
Next: Compare CHG-028's routed timing with CHG-027 and CHG-023 before choosing the next trial.

## 142 · 2026-11-28: OpenCode (TASK-111 routed result and TASK-112 carry-save trial)
Did: Archived CHG-028's extracted metrics and launched CHG-029 from CHG-023. CHG-029 shortens the deadline and expiry sums without changing the issue schedule.
Results: CHG-028 regressed to −2.821 ns with 1,093 slow setup violations. Every failure in the capped report starts at the fetch context selector. The report no longer shows fetch-register failures, but the candidate misses timing. Hold, routing DRC, and antenna checks passed. CHG-029 passed lint, core equivalence, all four focused simulations, and the 96 s composed reset proof. All 11 contention scenarios matched frozen pins.
AI vs human: Lingga asked to resume timing closure. OpenCode kept the measured candidates isolated and started the next trial. No RTL was merged and no gate was approved.
Problems: TEST-SYS-001 still fails; CHG-023 remains best by worst slack at −2.090 ns. Docker Desktop's Linux engine was unavailable, so CHG-029 hardening stopped before routing.
Next: Rerun hardening on `c4779f4` once Docker Desktop is ready.

## 143 · 2026-11-28: OpenCode (TASK-112 hardening restart)
Did: Confirmed that WSL could reach Docker and restarted the extracted timing run on `c4779f4`.
Results: The rerun is in progress. The previous functional evidence still applies because the revision is unchanged.
AI vs human: Lingga asked to continue. OpenCode restarted the trial without changing the RTL or flow settings.
Problems: Routed 60 MHz setup remains unverified for this candidate.
Next: Compare extracted metrics and failing paths with CHG-023 when the run finishes.

## 144 · 2026-11-28: OpenCode (TASK-112 routed result and TASK-113 program read trial)
Did: Archived CHG-029's extracted results and started CHG-030. The new trial replaces the binary program-read mux with a two-stage decoded read without adding a cycle.
Results: CHG-029 improved worst slow setup by 0.440 ns to −1.650 ns and cut the failing endpoints from 552 to 306. Hold, routing DRC, and antenna checks passed. CHG-030 passed lint and the standalone store freshness proof.
AI vs human: OpenCode used Lingga's timing-closure authorization to run the next isolated trial. No RTL was merged and no gate was approved.
Problems: CHG-029 still misses 60 MHz, and two slew violations remain. CHG-030's first convergence check timed out building the AIG; the same proof is running with a longer limit.
Next: Check CHG-030's functional and extracted timing results against CHG-029.

## 145 · 2026-11-28: OpenCode (TASK-113 simulation results)
Did: Recorded CHG-030's focused simulation results in EVAL-048.
Results: All six simulations passed, including program-store visibility, load/run/stop boundaries, and PS/2. All 11 contention scenarios matched frozen pins.
AI vs human: OpenCode recorded the evidence under Lingga's timing-closure authorization. No RTL or gate status changed.
Problems: The reset proof retry and routed timing are pending.
Next: Compare CHG-030 and CHG-029 after extracted timing is available.

## 146 · 2026-11-28: OpenCode (TASK-113 reset proof)
Did: Recorded CHG-030's convergence and composed reset proof results.
Results: The convergence check passed in 87 s with the longer limit. The composed reset proof passed in 136 s elapsed.
AI vs human: OpenCode recorded the proof results under Lingga's timing-closure authorization. No RTL or gate status changed.
Problems: Extracted timing is pending.
Next: Compare CHG-030 and CHG-029 once the routed result is available.

## 147 · 2026-12-01: OpenCode (TASK-113 routing diagnosis)
Did: Compared the CHG-030 and CHG-029 routing logs and checked the Docker and Windows event times.
Results: CHG-030 had 601 tracks of global-route overflow versus zero for CHG-029. Detailed routing still had 99 violations after iteration 52. Iteration 51 took 48 min 19 s without fixing any. Docker Desktop exited nearly four hours after the last router output, just before Windows logged sleep.
AI vs human: Lingga asked why the trial stalled. OpenCode inspected the existing logs. No rerun, RTL change, flow change, or gate decision was made.
Problems: The logs do not identify why the process stopped. No extracted timing exists for CHG-030.
Next: Keep CHG-029 as the measured base. If Lingga wants to pursue CHG-030, use a bounded congestion check before retrying detailed routing.

## 148 · 2026-12-01: OpenCode (TASK-113 bounded routing probe)
Did: Moved the CHG-030 worktree from `Projects` to `Worktrees`. Reused its saved pre-global-route state to test 12% track reservation instead of 30%.
Results: Global-route overflow fell from 601 to zero in 8 s of OpenROAD runtime. The worktree kept its branch, commit, and simulation and proof artifacts. The bounded continuation started from the clean global-route checkpoint.
AI vs human: Lingga approved the bounded routing check and requested the worktree move. OpenCode changed only the trial configuration. No RTL, project flow setting, or gate changed.
Problems: A clean global route does not prove detailed routability or 60 MHz timing. The continuation is limited to 35 minutes.
Next: Check detailed routing and extracted timing before comparing CHG-030 with CHG-029.

## 149 · 2026-12-01: OpenCode (TASK-113 trial workspace cleanup)
Did: Moved the CHG-019 through CHG-030 worktrees into `runs/worktrees/` and updated their evaluation commands. New CHG-030 probes write to `runs/chg030/`.
Results: All 12 worktrees kept their branches and revisions. No `protoemu-chg*` folders remain beside the project.
AI vs human: Lingga asked to keep the CHG worktrees inside the project. OpenCode moved them without changing RTL, merging branches, or interrupting the active routing job.
Problems: The active run still uses its WSL checkpoints and output directory.
Next: Archive the CHG-030 routing files inside `runs/chg030/` once the active run stops, then check the timing result.

## 150 · 2026-12-01: OpenCode (TASK-113 bounded routing result)
Did: Checked the continuation after its timeout. Moved the CHG-030 routing and probe directories into the project's ignored `runs/chg030/archive/` directory.
Results: The run stopped at its 35 minute limit. The first detailed-routing pass last logged 90% completion and 32,690 violations so far. No completed route or extracted timing was saved.
AI vs human: Lingga approved a bounded retry and asked to keep its files inside the project. OpenCode recorded the result and moved the files. No RTL, project flow setting, or gate changed.
Problems: A zero-overflow global route was not enough to finish detailed routing in the allotted time.
Next: Keep CHG-029 as the best measured baseline and ask Lingga which timing-closure trial to pursue next.

## 151 · 2026-12-01: OpenCode (TASK-113 routing retry without a timeout)
Did: Restarted detailed routing from the archived CHG-030 global-route checkpoint. Removed the wall-clock limit for this run only.
Results: The container started with the same RTL, track reservation, and clock target. The new output directory is `runs/chg030/sta.Xu8Cbk/`.
AI vs human: Lingga asked to continue the same change regardless of runtime. OpenCode launched the retry without changing RTL, merging the branch, or changing any gate.
Problems: No extracted timing is available yet. The run needs Docker and the host to stay available.
Next: Check the completed flow for detailed-route violations and compare extracted timing with CHG-029, if available.

## 152 · 2026-12-01: OpenCode (TASK-113 placement trial)
Did: Checked the live route, the last completed violation breakdown, and the router settings. Launched an isolated 55% placement-density trial from the saved placement input.
Results: The last completed pass still had 204 violations, with 165 on Metal2. The run was active but had not logged progress past 70% of iteration 57. The new trial is at `runs/chg030/spread.DbUcMg/`.
AI vs human: Lingga asked to diagnose and fix the slow route. OpenCode kept the original run active and tested a placement-only change. No RTL, project flow setting, clock constraint, or gate changed.
Problems: Global routing found a zero-overflow solution, but exact wire shorts and spacing violations remain. The dominant nets or regions are not known yet.
Next: Check the new placement's global-route result. If clean, try detailed routing with periodic violation reports to locate persistent problems and extract timing if it finishes.

## 153 · 2026-12-01: OpenCode (TASK-113 less dense placement routed globally)
Did: Verified the saved 55% placement checkpoint and started its continuation with a detailed-routing violation report every five iterations.
Results: Global routing had zero overflow and 3,023,438 µm of wire, about 0.7% less than the 60% placement. LibreLane completed the placement run before the wrapper printed a shell error and returned 127. The next run accepted the checkpoint and started antenna repair.
AI vs human: OpenCode continued the routing diagnosis Lingga requested. Both detailed-route trials remain isolated. No RTL, project flow setting, clock constraint, or gate changed.
Problems: No detailed-routing or extracted timing result for the 55% placement yet. Do not edit the wrapper while a run is using it.
Next: Compare detailed-routing violations and any extracted timing with the 60% trial and CHG-029.

## 154 · 2026-12-01: OpenCode (TASK-113 detailed-routing stall check)
Did: Checked the 60% placement log, Docker memory status, and OpenROAD thread states without interrupting either run.
Results: At 18:39, the last output was still from 15:43, at 70% of iteration 57 with 204 violations. The previous complete pass reported 165 shorts and 39 spacing violations, with 165 of the total on Metal2. Two OpenROAD threads were runnable and 30 were waiting in the thread snapshot. Docker reported no out-of-memory kill. The 55% run finished iteration 4 with 9,279 violations.
AI vs human: Lingga asked why the 60% run was stuck. OpenCode checked the live process and left both runs active as requested earlier.
Problems: The 60% run has no per-pass violation reports to locate the exact nets. The evidence does not distinguish a slow routing search from a router bug.
Next: Use the 55% run's periodic reports to locate any persistent violations and compare the completed routes if available.

## 155 · 2026-12-01: OpenCode (TASK-114 CHG-029 setup repair)
Did: Checked both CHG-030 runs and the saved violation reports. Started a timing-repair trial from CHG-029's global-route checkpoint with a 55 minute limit.
Results: The 60% run still had 204 violations in its last logged progress and no update since 15:43. The 55% run's `drc-15.rpt` contains 2,575 markers, including 1,286 with lower-left coordinates in the 100 × 100 µm bin at (1100, 300). Most markers are on Metal2. The CHG-029 repair flow started at `runs/chg029/repair.2gtkkL/`.
AI vs human: Lingga asked for a timing solution. OpenCode left both CHG-030 runs active and tested repair on the best measured candidate. No RTL, clock constraint, standard flow configuration, or gate changed.
Problems: CHG-030 has no extracted timing. The repair on CHG-029 has not yet been measured.
Next: Check extracted timing and routing checks for the CHG-029 trial. If it does not close setup, use its path report to choose the next change.

## 156 · 2026-12-01: OpenCode (TASK-114 extracted setup repair result)
Did: Compared the completed EVAL-049 route and extracted timing with standard CHG-029. Checked both CHG-030 processes without stopping them.
Results: Worst slow setup fell from −1.650 ns to −1.738 ns. Failing endpoints fell from 306 to 265. Hold, routing DRC, antenna, and critical disconnected-pin checks passed. The worst path still launches from `host.enabled` and reaches the fetch instruction register.
AI vs human: OpenCode ran the timing-repair comparison in response to Lingga's request for timing closure. No production RTL, clock, footprint, or approval changed.
Problems: The resizer reported no setup violations before extraction, but the extracted report still fails the 60 MHz target. CHG-030 still has no extracted result.
Next: Keep standard CHG-029. Review a focused trial on the host-to-fetch path, then check the remaining opcode-launch paths against extracted timing.

## 157 · 2026-12-02: OpenCode (TASK-113 routing trials stopped)
Did: Stopped the two CHG-030 routing containers and confirmed both shell jobs exited. Preserved the run directories.
Results: The 60% run had reached antenna repair after ending its initial detailed route with 191 violations. The 55% run stopped during iteration 52, after iteration 51 reported 1,055 violations. Neither reached extracted STA.
AI vs human: Lingga asked to stop both jobs. OpenCode stopped them and did not start another run.
Problems: CHG-030 has no extracted timing result. G6 remains blocked.
Next: Leave both jobs stopped. Keep CHG-029 as the best measured baseline.

## 158 · 2026-12-04: OpenCode (TASK-113 saved report review)
Did: Read the mid-PnR worst-slack reports from both stopped runs and counted violations by layer and by the 100 µm square containing each marker's lower-left corner. Used the 55% run's `drt-run-0` reports numbered 15, 45 and 50.
Results: At typical corner, estimated setup/hold were +7.283/+0.287 ns at 60% density and +7.255/+0.255 ns at 55%. The square at (1100, 300) µm accounted for 1286/2575, 664/1486 and 528/1055 markers in those reports. In report 50, 743 markers were on Metal2 across the whole layout.
AI vs human: Lingga asked for suggestions. OpenCode inspected saved outputs; no routing run was launched or approved.
Problems: The recurring cluster identifies a region, not its cause. Extracted CHG-030 timing is unknown.
Next: Compare slow-corner estimates at the same stage and map the local markers to nets and pins before choosing any placement change.

## 159 · 2026-12-04: Lingga + OpenCode (TASK-115 slow-corner checkpoint comparison)
Did: Loaded the three saved post-global-route databases and ran slow-corner STA with identical saved constraints and the same global-route RC estimation method. Saved the probe, logs, and path reports.
Results: CHG-029 estimated +1.619 ns worst setup and +2.991 ns from `host.enabled` to fetch. CHG-030 at 60% estimated +1.324 ns and +1.603 ns, respectively. At 55% it estimated +1.793 ns and +2.146 ns. EVAL-048 records the full comparison.
AI vs human: Lingga approved the checkpoint comparison and started Docker. OpenCode ran the probe and recommended leaving detailed routing stopped. No RTL, constraints, or routing settings changed.
Problems: CHG-029's extracted setup slack is −1.650 ns despite the positive estimate. CHG-030 still has no extracted timing. The checkpoints use different track reservations.
Next: Keep standard CHG-029 as the measured baseline. Ask Lingga before starting another physical trial.

## 160 · 2026-12-04: Lingga + OpenCode (TASK-116 CHG-029 fetch buffer sizing)
Did: Upsized seven buffers on the extracted worst fetch path in a copy of the CHG-029 post-CTS checkpoint. Verified their pin connections, legalized placement, and ran routing and extracted STA.
Results: The original path improved by 0.510 ns. Worst slow setup fell from −1.650 ns to −1.687 ns as a different fetch bit became critical. Failing endpoints fell from 306 to 130. Hold, routing DRC, and antenna checks passed.
AI vs human: Lingga approved a targeted CHG-029 trial. OpenCode chose the buffer swaps and ran the experiment. Production RTL and constraints did not change. Neither CHG-030 run restarted.
Problems: The new worst path goes through a different buffer branch. Two slow-corner slew violations remain. The candidate does not meet 60 MHz.
Next: Keep standard CHG-029 as the measured baseline. If Lingga approves another sizing trial, map the branches shared by the failing fetch paths before selecting cells.

## 161 · 2026-12-04: Lingga + OpenCode (TASK-117 extracted-RC screen)
Did: Loaded the routed CHG-029 wire parasitics and verified baseline timing. Ranked buffers across both failing launch families, screened combinations, and started a fresh route of the 100-swap candidate.
Results: With fixed RC, worst slow setup improved from −1.650 ns to +0.162 ns and fast hold stayed at +0.088 ns. Including near-critical paths improved the screen result to +0.218 ns but was not routed.
AI vs human: Lingga asked OpenCode to continue timing closure. OpenCode chose the screen and trial. RTL, clock, and footprint did not change. CHG-030 stayed stopped.
Problems: The fixed-wire screen does not model changed placement and routes. The routed result is still pending.
Next: Compare freshly extracted timing and physical checks before adopting the candidate.

## 162 · 2026-12-04: OpenCode (TASK-117 extracted timing result)
Did: Reviewed the completed 100-buffer reroute and reran STA on the same extracted layout at 16.6666 ns to satisfy the `50/3 ns` limit.
Results: All three corners passed setup and hold. Worst slack was +0.138 ns for setup and +0.102 ns for hold. Routing DRC, antenna checks, and critical disconnected-pin checks passed.
AI vs human: OpenCode verified and recorded the candidate result under Lingga's timing-closure request. Lingga has not approved adoption or a gate change. No tracked RTL or flow constraints changed.
Problems: Seven slow-corner slew violations and capacitance violations remain. No full candidate sign-off or regression has run.
Next: Preserve the routed candidate for electrical review, Magic DRC, Netgen LVS, and regression.

## 163 · 2026-12-04: Lingga + OpenCode (TASK-118 candidate verification started)
Did: Identified the exact routed layout by checksum. Started the physical checks, full RTL regression, and pin-level gate simulation in separate output directories. Mapped electrical violations to routed nets and cells.
Results: All seven slow-corner slew violations trace to `fanout397`, the same buffer with the largest capacitance overage. The candidate still passes extracted setup and hold.
AI vs human: Lingga approved continuing verification. OpenCode ran checks without changing the layout or the production flow.
Problems: Icarus did not drive timing-check signals in the installed flop models. The retry uses a separate zero-delay model copy. Final physical and simulation results are pending.
Next: Record the completed check results before proposing candidate adoption or electrical repair.

## 164 · 2026-12-04: OpenCode (TASK-118 regression diagnostics)
Did: Compared the two routed logical netlists and split RTL regression by simulator. Started isolated gate-level pin tests on both the standard and resized netlists.
Results: All 41,365 logical cell instances and their connections match after accounting for buffer strengths and physical-only cells. The gate-level smoke passed. The gate-level pad rotation saw an unknown output. The Verilator UART RX sweep passed, but Verilator did not preserve the unknowns required by the untouched-instance test, which passed on Icarus.
AI vs human: OpenCode narrowed the checks under Lingga's verification request. No layout, PDK, production RTL, or gate status changed.
Problems: The broader simulation attempts timed out, and the cause of the unknown output during pad rotation is not established.
Next: Compare the targeted pin results and collect the split RTL and physical reports.

## 165 · 2026-12-04: OpenCode (TASK-118 isolated candidate pin result)
Did: Recorded the isolated gate-level `TEST-SYS-014` run on the resized CHG-029 netlist.
Results: The run reproduced the unknown `uio_out` at 642716.67 ns. The standard-netlist control and the other verification jobs have not reported results in this session.
AI vs human: OpenCode recorded the finding under Lingga's verification request. No further run was launched and no design or gate status changed.
Problems: Gate-level pad rotation has failed twice on the candidate, and the cause is unknown.
Next: Collect the already launched control and verification results. Ask Lingga before starting further diagnosis.

## 166 · 2026-12-04: OpenCode (TASK-118 physical verification timeout)
Did: Checked the saved physical verification output after the flow stopped.
Results: Magic and KLayout stream-out completed. The 40-minute cap stopped the run in Magic DRC, with exit 137 and no finished DRC report. Netgen LVS was not reached.
AI vs human: OpenCode recorded the incomplete checks under Lingga's verification request. No design, PDK, or gate status changed.
Problems: Physical sign-off remains incomplete. The reported timeout is not a DRC finding.
Next: Recommend separate DRC and LVS runs on the unchanged candidate so a DRC timeout cannot prevent LVS from running.

## 167 · 2026-12-04: OpenCode (TASK-118 standard-netlist pin control)
Did: Compared the completed standard-netlist control with the resized candidate's isolated gate-level pin test.
Results: Both failed `TEST-SYS-014` with an unknown `uio_out` bit at 642716.67 ns, using the same seed and simulation procedure. The observed failure is not specific to the buffer changes.
AI vs human: OpenCode recorded the comparison under Lingga's verification request. No extra run was launched and no design or gate status changed.
Problems: The source of the unknown bit is not established. Physical sign-off and the split RTL results remain open.
Next: Ask Lingga before running a narrow waveform trace on the standard netlist or restarting physical checks separately.

## 168 · 2026-12-04: OpenCode (TASK-118 split UART RX result)
Did: Verified the dedicated Verilator UART RX job's exit status and cocotb result.
Results: All 810 UART RX tolerance cases passed across five baud rates on CHG-029 RTL.
AI vs human: OpenCode recorded the result from the verification Lingga approved. No additional jobs were started and no design or gate status changed.
Problems: The UART pass does not resolve the gate-level pad failure or complete physical sign-off.
Next: Collect the remaining split RTL result. Wait for Lingga's approval before further gate-level or physical checks.

## 169 · 2026-12-04: OpenCode (TASK-118 split Icarus timeout)
Did: Checked the split Icarus job's exit status and test log.
Results: The first 15 tests logged passes. The 35-minute limit stopped the run during RC5, before any RC5 pass or final XML report. No assertion failure was logged.
AI vs human: OpenCode recorded the result from the verification Lingga approved. No new jobs were started and no design or gate status changed.
Problems: RTL regression is incomplete. The shared gate-level pad failure and physical sign-off are still open.
Next: Recommend running RC5 separately from the shorter RTL tests. Wait for Lingga's approval before starting another run.

## 170 · 2026-12-04: Lingga + OpenCode (TASK-118 isolated RC5 regression)
Did: Started the unchanged RC5 test on Verilator with a 60-minute cap and the other 28 RTL tests on Icarus in a separate job. The UART RX sweep already passed.
Results: Both new jobs are pending. Their separate reports let the shorter tests finish even if RC5 times out.
AI vs human: Lingga approved splitting the remaining RTL runs. OpenCode started them without changing RTL, the routed candidate, or gate status.
Problems: The shared gate-level pad failure and physical sign-off remain open. No further gate-level or physical runs were started.
Next: Check both result files before recording complete RTL coverage.

## 171 · 2026-12-04: OpenCode (TASK-118 short RTL regression passed)
Did: Checked the Icarus job's exit status and cocotb results.
Results: All 28 selected checks passed, including RTL pad behavior and the timing check against the candidate's extracted metrics. With the earlier UART RX result, 29 of the 30 candidate checks have passed. RC5 is pending.
AI vs human: OpenCode recorded the result of the split run Lingga approved. No new jobs were started and no design or gate status changed.
Problems: The shared gate-level pad failure and physical sign-off remain open.
Next: Collect the standalone RC5 report before recording complete RTL regression coverage.

## 172 · 2026-12-04: OpenCode (TASK-118 split regression complete)
Did: Checked the standalone RC5 result and compared the three split XML reports for coverage.
Results: RC5 passed with and without timer wrap. All 30 distinct candidate checks passed across Icarus and Verilator, including the check against the saved extracted timing metrics.
AI vs human: OpenCode recorded the result of Lingga's approved split run. No new checks were launched, and the layout and gate status did not change.
Problems: The shared gate-level pad failure, Magic DRC, and Netgen LVS remain open.
Next: Recommend a focused waveform around the first unknown pad output on the standard netlist. Wait for Lingga's approval.

## 173 · 2026-12-04: Lingga + OpenCode (TASK-118 gate-level pad trace)
Did: Repeated the pad test on standard CHG-029 and captured the final 1.72 µs. Isolated two capture deadline D cones with their observed side inputs and ran them using the same IHP cell models.
Results: Two deadline bits stayed unknown across the capture arm edge. The unknown spread through capture state and core fault logic before reaching both pad vectors. The two isolated cones calculated zero for every binary assignment but returned X on unknown feedback.
AI vs human: Lingga approved the waveform investigation. OpenCode added diagnostic tooling and recorded the results without altering RTL, routed netlists, PDK models, or gate status.
Problems: The full gate-level pin test still fails. The isolated result does not prove independence from arbitrary startup state across the mapped design. Physical checks remain open.
Next: Check startup-state independence on the mapped capture logic before changing RTL or waiving a test.

## 174 · 2026-12-04: Lingga + OpenCode (TASK-118 capture arm proof)
Did: Replayed the pad test on CHG-029 RTL. Checked the reset wiring of the mapped slot control and previous-pin flops. Used the recorded arm inputs to prove the candidate's mapped next state and deadline against the RTL.
Results: The RTL pad test passed. The mapped cone always entered ARMED and loaded deadline 38554 over 100 free bits, including all 24 old deadline bits. A deliberately wrong deadline failed the proof.
AI vs human: Lingga approved the mapped check. OpenCode built and ran the proof without modifying the design or physical outputs.
Problems: The proof covers one arm edge only. Later capture and pad behavior, Magic DRC, and Netgen LVS remain open.
Next: Extend the check through the capture and pad-update sequence before changing RTL or the test.

## 175 · 2026-12-04: Lingga + OpenCode (TASK-118 independent LVS and DRC)
Did: Checked the G6 trace report and candidate hashes. Started independent physical continuations from the existing stream-out, and started a binary gate-level pad regression on the unchanged candidate.
Results: Netgen LVS passed with zero errors and Magic reported zero illegal overlaps. The candidate's extracted reports have no constraint issues from `check_setup` at the three corners. Standalone Magic DRC and the binary pad test are pending.
AI vs human: Lingga asked OpenCode to continue toward G6. OpenCode ran checks without modifying RTL, the layout, or the gate. Lingga has not approved candidate adoption.
Problems: The canonical timing test has not been updated because the candidate is not adopted. The four-state pad failure and the remaining electrical violations are still recorded.
Next: Collect Magic DRC and pad results. Review evidence for adopting the exact candidate before updating canonical test status or requesting G6 approval.

## 176 · 2026-12-04: OpenCode (TASK-118 binary pad runner retry)
Did: Fixed the Python import path in the binary gate-level runner after cocotb could not import the archived model package. Restarted the same pad test.
Results: The earlier run built the simulator but did not execute the test. The retry is pending.
AI vs human: OpenCode corrected the verification harness under Lingga's G6 request. No RTL, routed artifact, or gate status changed.
Problems: The import error was a harness issue, not a design result. Magic DRC and the gate-level pad result are still open.
Next: Record the completed results before making a candidate adoption recommendation.

## 177 · 2026-12-04: OpenCode (TASK-118 standalone Magic DRC pass)
Did: Checked the standalone Magic DRC result and compared its GDS and layout hashes against the LVS and timing candidate artifacts.
Results: Magic DRC finished with zero errors and exit status 0. Magic DRC and Netgen LVS used the same GDS; both output directories match the timing candidate's recorded ODB, logical netlist, and SPEF hashes.
AI vs human: OpenCode recorded results of the checks run under Lingga's G6 request. No adoption or gate change was made.
Problems: Electrical violations and the four-state pad failure remain open. The binary pad retry has not reported a result in this session.
Next: Record the binary pad result and present the exact candidate for adoption review without claiming full sign-off.

## 178 · 2026-12-04: OpenCode (TASK-118 binary gate-level pad pass)
Did: Verified the binary pad runner's exit status, three XML reports, and candidate netlist hash.
Results: The full pin-interface test passed on the exact candidate for seeds 17, 109, and 271. The G6 checker still lists canonical TEST-SYS-001 and its dependent SPEC-PHY-001 as open.
AI vs human: OpenCode recorded the result of the verification Lingga authorized. No candidate adoption, test status change, or gate approval was made.
Problems: The four-state pad result, slew and capacitance violations, and full final-netlist acceptance regression remain open.
Next: Ask Lingga whether to adopt the exact candidate for G6 verification, separately from final sign-off.

## 179 · 2026-12-04: Lingga + OpenCode (TASK-118 G6 candidate adoption)
Did: Adopted the exact `c4779f4` RTL and archived the 100-buffer layout without rerouting. Checked the archive against the timing and physical runs. Bound the canonical timing test to the adopted source and reports. Preserved the baseline timing XML outside the current test results.
Results: Canonical timing passed at 16.666599 ns at every corner. Worst setup was +0.138058 ns and worst hold was +0.102037 ns. Lint, the reset proof and paired simulation, and PS/2 passed. The drive unit passed after its forced timer jump was corrected to include the compare sampling edge.
AI vs human: Lingga approved exact candidate adoption for G6 verification only. OpenCode archived, checked and documented the evidence. Lingga did not approve G6 or final sign-off.
Problems: The short canonical regression is pending. The interim checker lists the reopened integration and capture tests. CHG-030 remains stopped. The four-state pad failure, electrical violations and TEST-ACC-014 remain open.
Next: Collect the canonical regression and rerun the G6 checker. Ask Lingga for separate G6 approval if the checker reports `MET`.

## 180 · 2026-12-04: OpenCode (TASK-119 G6 readiness)
Did: Checked the canonical regression exit status and XML. Combined its passing test names with the two preserved Verilator results. Rechecked the source and layout hashes. Restored the reopened test statuses after their passes and ran the G6 checker.
Results: The 28 fresh Icarus passes and two preserved Verilator passes cover all 30 checks. The G6 checker reports MET, zero errors and two existing history warnings.
AI vs human: OpenCode checked and recorded the evidence. Lingga approved candidate adoption only. G6 remains unapproved and untagged.
Problems: Final sign-off remains open. The four-state pad failure, electrical violations, and TEST-ACC-014 are not waived. CHG-030 remains stopped.
Next: Ask Lingga to approve G6 on the adopted EVAL-051 layout.

## 181 · 2026-12-04: Lingga + OpenCode (TASK-120 G6 approval)
Did: Reran the G6 checker and recorded Lingga's approval on the exact adopted EVAL-051 candidate.
Results: G6 is MET with zero errors and two existing history warnings. The approved snapshot is tagged `g6-verified`.
AI vs human: Lingga approved G6 and requested the outstanding tests. OpenCode recorded the approval and tag. Lingga did not approve final sign-off or submission.
Problems: The four-state pad failure, electrical violations and TEST-ACC-014 remain open. CHG-030 remains stopped.
Next: Run the outstanding checks on the unchanged route and mapped netlist under TASK-121.

## 182 · 2026-12-05: OpenCode (TASK-121 four-state fix and physical trials)
Did: Found the four-state cause in the unreset capture deadline registers. Added CHG-031, synthesized and routed it, and reran the unchanged pad test. Screened the CHG-031 route for buffer fixes and tried three routing variants.
Results: The synthesis netlist and the `chg031c` routed netlist both pass the four-state pad test. The routed CHG-031 candidate misses slow setup by 0.849 ns because the flow inserted a hold delay on a setup-critical path. The fixed-RC screen reached ?0.0685 ns. Electrical work cleared all slew and about 90% of cap violations on the G6 route, but a second pass regressed setup. The final acceptance harness passes on RTL and fails on the G6 netlist at 3.46 ms for the same unknown-pad reason.
AI vs human: OpenCode ran the trials under Lingga's instruction to resolve the three items. No RTL, gate, or submission decision was made. The G6 tag stays on the timing-clean EVAL-051 candidate.
Problems: A timing-clean CHG-031 route is still missing. Clock-leaf fanout violations remain. TEST-ACC-014 cannot pass until the four-state fix is in the submitted netlist.
Next: Ask Lingga whether to fund the dedicated CHG-031 ECO or patch the G6 netlist's deadline-flop reset pins, then finish the electrical and acceptance checks on the chosen netlist.

## 183 · 2026-12-05: Lingga + OpenCode (TASK-122 three-corner CHG-031 screen)
Did: Screened the routed CHG-031 database at all three corners. Ranked buffers on the remaining setup paths and included the capacitance offenders. Left the hold-delay cells unchanged. Started a fresh reroute and independent CHG-031 RTL and gate checks.
Results: The 89-buffer list estimates +0.660799 ns worst setup and +0.057641 ns worst hold on fixed wires. The latter matches the baseline. CHG-031 lint, all three focused RTL checks and the composed reset proof passed. The G6 archive passed its layout hash checks.
AI vs human: Lingga approved the dedicated ECO. OpenCode selected and launched the routed trial. The G6 tag and layout remain unchanged.
Problems: These estimates do not establish routed slack or close the fanout reports. The acceptance replay on the previous CHG-031 netlist is diagnostic only.
Next: Check extracted setup, hold and electrical limits after reroute. Verify the exact netlist before considering final sign-off.

## 184 · 2026-12-05: OpenCode (TASK-122 extracted timing and stopped relay trial)
Did: Archived the 89-buffer layout and checked its hashes. Matched both gate test inputs to the archived logical netlist. Checked the G6 layout hashes and tag again.
Results: Fresh extraction passed 60 MHz timing at all three corners. Worst setup was +0.880881 ns and worst hold was +0.081854 ns. Routing DRC and antenna checks passed. The four-state pad and acceptance runs had no final result at this checkpoint.
AI vs human: Lingga approved the dedicated CHG-031 ECO. OpenCode recorded the evidence and paused after the second relay failure. No gate or submission decision changed.
Problems: The route still has capacitance, slew, and fanout violations. Both relay attempts stopped before routing. The second attempt found no instance named `eco_slew_relay`. The cause is unknown.
Next: Collect the gate results. Ask Lingga whether to diagnose the relay on a copy of the checkpoint or run the capacitance swaps alone first. Keep the G6 layout unchanged.

## 185 · 2026-12-05: Lingga + OpenCode (TASK-122 relay diagnosis)
Did: Probed a copy of the 89-buffer checkpoint. Fixed the relay lookup to use its connected pins. Checked placement on a second copy before starting a new route.
Results: OpenROAD inserted `eco_slew_relay10865`, not the bare base name `eco_slew_relay`. The relay and eight capacitance swaps passed placement checks. The earlier `chg031c` netlist passed the full four-state acceptance replay.
AI vs human: Lingga delegated the choice of next step. OpenCode chose the isolated probe before rerouting. The G6 baseline and gate statuses did not change.
Problems: Extracted results for `electrical.eeEVcP` are pending. The diagnostic acceptance pass belongs only to the earlier route, which misses setup timing. Fanout remains open.
Next: Collect the extracted results and the exact 89-buffer gate results. Check fanout separately. Keep G7 open until one candidate passes all required checks.

## 186 · 2026-12-05: OpenCode (TASK-122 relay extraction and pad retry)
Did: Checked the completed relay route and archived its layout and reports. Checked the 89-buffer pad run's exit status and started a retry with the original test and seed.
Results: The relay route cleared slew and capacitance at all three corners. Worst setup was +0.762601 ns and worst hold was +0.044453 ns. Routing DRC, antenna, and critical disconnected-pin checks passed.
AI vs human: OpenCode analyzed the results and increased the wall-clock limit. Lingga's G6 approval is unchanged. No submission decision changed.
Problems: Fanout rose from 345 to 347 per corner. The first exact 89-buffer pad run hit its 35 min wall-clock limit without a test result. The retry and acceptance replay are pending.
Next: Screen fanout repair without changing G6. Check hold after any clock changes. Repeat the required gate and physical checks on the exact selected candidate.

## 187 · 2026-12-05: OpenCode (TASK-122 candidate acceptance and fanout inventory)
Did: Matched the acceptance input to the archived 89-buffer netlist hash and checked the test XML. Archived the acceptance evidence locally. Compared relay-route loads before and after routing.
Results: All four-state acceptance cases passed on the exact 89-buffer netlist in 10.639233 ms simulated time. The relay route's 334 violating clock leaves were already over the limit before routing. Antenna diodes caused the 13 non-clock violations.
AI vs human: OpenCode recorded the run and diagnosed fanout. Lingga's G6 approval remains unchanged. No candidate was selected for submission.
Problems: The separate 89-buffer pad retry has no final result yet. The relay route still fails fanout. The candidate acceptance pass does not cover a submission netlist.
Next: Screen clock fanout and allow for antenna loads in non-clock repair. Rerun exact-netlist and physical checks after selecting a candidate.

## 188 · 2026-12-05: OpenCode (TASK-122 candidate pad pass and clock fanout screen)
Did: Checked and archived the four-state pad retry. Matched its input hash to the archived 89-buffer netlist and acceptance input. Screened four explicit CTS clustering sizes and an automatic control on the same pre-CTS checkpoint.
Results: The unchanged pad test passed at 8.722300 ms simulated time. The 89-buffer netlist now has both four-state passes. In the clock screen, explicit size eight produced 651 leaf nets with no leaf or branch over eight loads.
AI vs human: OpenCode recorded the results and recommends an isolated flow trial with size eight. Lingga's G6 approval remains unchanged. No new gate or submission decision was made.
Problems: The 89-buffer route still fails electrical checks. The clock screen did not route or establish timing. The relay route still has 13 non-clock fanout violations after antenna repair.
Next: Try the explicit clock setting in isolation. Check the data-path ECO and non-clock antenna loads. Rerun exact-netlist and physical sign-off on the selected candidate.

## 189 · 2026-12-05: Lingga + OpenCode (TASK-122 size-eight clock route trial)
Did: Started an isolated LibreLane trial from the CHG-031 pre-CTS checkpoint with explicit cluster size eight. Counted connected loads in the completed CTS database. Checked the G6 archive hashes and tag.
Results: The new tree has 651 leaf nets and 166 branch nets. None exceeds eight loads at the CTS checkpoint. The new trial uses the standard post-CTS timing resizer without applying the previous data-path ECO.
AI vs human: Lingga asked OpenCode to continue the repair. OpenCode launched the clock trial. No gate or submission decision changed.
Problems: Routed timing, fanout, slew, capacitance, antenna, and DRC are pending. The earlier gate tests do not apply to the new netlist.
Next: Check extracted results. Plan the data-path and antenna-related fanout fixes from those reports. Keep the G6 layout unchanged and CHG-030 stopped.

## 190 · 2026-12-05: OpenCode (TASK-122 routed size-eight control and data repair)
Did: Archived the routed size-eight control. Screened fresh setup and hold paths, then applied 92 buffer swaps, the slew relay, and 20 parallel buffer splits. Audited the placed splits against the pre-route pin sets.
Results: The routed control has zero clock fanout violations and passes routing DRC and antenna checks. Slow setup misses by 1.195824 ns, and all 20 remaining fanout violations follow diode insertion. The fixed-wire swap screen estimates +0.429226 ns worst setup and +0.098529 ns worst hold. The combined repair passed placement and started rerouting.
AI vs human: OpenCode chose the data-path and fanout edits within Lingga's repair request. No RTL, gate, or submission decision changed.
Problems: The combined trial still needs fresh extraction and electrical reports. None of the prior gate-level results covers its netlist.
Next: Check setup, hold, and electrical limits on the new route. Run fresh functional and physical sign-off checks on the exact selected candidate.

## 191 · 2026-12-05: OpenCode (TASK-122 size-eight extraction and residual repair)
Did: Checked the extracted three-corner reports and archived the routed views. Matched the remaining fanout and capacitance drivers to the pre-route ODB. Started a new trial with seven splits and eight swaps.
Results: Worst setup is +0.244761 ns and worst hold is +0.084823 ns. Slew, clock fanout, routing DRC, and antenna checks passed. The residual repair passed placement.
AI vs human: OpenCode selected the residual edits within Lingga's repair request. No gate or submission decision changed.
Problems: `electrical.GrvQI0` still has seven non-clock fanout violations per corner and up to eight capacitance violations. The follow-up has not completed extraction. Earlier simulations do not apply to either netlist.
Next: Check the residual route after extraction. Run fresh four-state pad, acceptance, and physical sign-off checks on the exact selected candidate.

## 192 · 2026-12-05: OpenCode (TASK-122 residual extraction and cumulative repair)
Did: Checked the extracted reports and archived the exact `electrical.E89pbD` views. Matched the ten fanout drivers to pre-route load counts and routed antenna diodes. Started a cumulative reroute with ten new splits and four upsizes.
Results: Worst setup is +0.318716 ns and worst hold is +0.090090 ns. Slew, clock fanout, routing DRC and antenna pass. None of the seven previously failing fanout drivers still violates the limit. The cumulative repair passed topology and placement checks.
AI vs human: OpenCode chose the cumulative repair within Lingga's existing request. The approved G6 layout and gate status did not change.
Problems: Ten different non-clock drivers exceed the fanout limit after antenna diode insertion. Capacitance violations remain at all three corners. Earlier four-state tests do not apply to this layout.
Next: Check the cumulative reroute after fresh extraction. If the violations move again, compare antenna loads before choosing another repair. Run exact-netlist and physical sign-off checks after electrical closure.

## 193 · 2026-12-05: Lingga + OpenCode (TASK-122 antenna and physical check preparation)
Did: Started antenna-only probes on an isolated earlier global-route checkpoint. Added a CHG-031 physical-check runner that verifies the input hashes before continuing from extracted STA.
Results: Jumper-only left 29 antenna violations. Nominal margin produced a byte-identical ODB to default repair. Detailed routing added 54 more diodes. The physical runner rejected a mismatched manifest and accepted the matching checkpoint for diagnostic stream-out. G6 archive hashes and tag still match.
AI vs human: Lingga asked to continue until the repair is complete. OpenCode started the probes and prepared physical checks. G7 approval and submission did not change.
Problems: The cumulative reroute has not produced final results. No candidate has all required checks. The diagnostic stream-out uses a layout with known electrical violations.
Next: Check the fresh cumulative extraction. Keep the default antenna settings. Use the exact electrically clean candidate for new gate-level and physical verification.

## 194 · 2026-12-05: OpenCode (TASK-122 diagnostic stream-out completed)
Did: Checked the completed GDS, checkpoint view paths, and routed view hashes. Traced the antenna-property warning to the five unused dedicated inputs.
Results: Stream-out passed on the `electrical.E89pbD` layout. The warning names only `ui_in[7:3]`, which have no instance connections. The three used dedicated inputs each have one instance connection.
AI vs human: OpenCode checked the diagnostic evidence under Lingga's existing repair request. G6 approval remains unchanged. No new gate or submission decision was made.
Problems: This route still fails electrical limits. Stream-out did not run Magic DRC, overlap checking, or LVS. The cumulative route has no reported extraction result yet.
Next: Check the cumulative reroute after extraction. Run exact-netlist gate tests and physical checks on an electrically clean candidate.

## 195 · 2026-12-05: OpenCode (TASK-122 cumulative extraction and antenna retry)
Did: Archived the exact `electrical.BMLy1G` views. Compared pin counts before routing, after global-route antenna repair, and after detailed routing. Matched the remaining antenna failure to its pin and layer. Started one isolated reroute with nine splits, two upsizes, and up to six detailed-route antenna repair rounds.
Results: Worst setup is +0.309017 ns and worst hold is +0.100383 ns at 60 MHz. Slew, clock fanout, and routing DRC pass. No previously targeted fanout driver still violates the limit. The new repair passed placement and topology checks.
AI vs human: OpenCode chose the retry within Lingga's repair request. No antenna limit, gate status, or submission decision changed. G6 layout hashes still match.
Problems: Diode insertion moved the fanout violations again. Nine new drivers exceed fanout, two drivers exceed capacitance, and one pin fails final antenna. Fresh extraction and antenna results for `electrical.eGaEG1` are pending.
Next: Check the retry after fresh extraction. Run both four-state checks and fresh physical sign-off checks on the exact candidate only after timing and electrical closure.

## 196 · 2026-12-05: OpenCode (TASK-122 antenna cleared and split-only follow-up)
Did: Archived `electrical.eGaEG1` and compared load counts in its pre-route, global-route, and final ODBs. Started a split-only reroute on a separate checkpoint.
Results: Worst setup is +0.315012 ns and worst hold is +0.100695 ns at 60 MHz. Slew, capacitance, clock fanout, routing DRC, and antenna checks pass. The split-only follow-up passed placement and topology checks.
AI vs human: OpenCode selected the eight fanout splits under Lingga's existing repair request. G6 hashes still match. No gate or submission decision changed.
Problems: Eight new non-clock drivers exceed the fanout limit after diode insertion. This netlist has no gate-level or final physical sign-off evidence. Results from the split-only reroute are pending.
Next: Check all corners and final antenna on `electrical.LloCtT`. If violations move again, compare detailed-route diode loads before selecting the next repair.

## 197 · 2026-12-05: OpenCode (TASK-122 split-only extraction and route locality)
Did: Checked extracted corner reports and compared load counts before routing, after global-route antenna repair, and after detailed routing. Archived the exact routed views. Started a one-net routing probe with the input ODB mounted read-only.
Results: Worst setup is +0.463929 ns and worst hold is +0.100448 ns at 60 MHz. Routing DRC and antenna pass. The eight targeted fanout violations cleared. None of their new branches exceeds the limit.
AI vs human: OpenCode chose to test a local routing method under Lingga's existing repair request. G6 archive hashes still match. No gate or submission decision changed.
Problems: The full reroute moved fanout violations to eight other nets and introduced three capacitance offenders. The probe is not a repaired candidate and has not reported results yet.
Next: Check whether the router preserved all non-target wires before trying a local fanout repair. Run exact-netlist four-state and physical checks only after timing and electrical closure.

## 198 · 2026-12-05: OpenCode (TASK-122 local routing isolation failed)
Did: Compared the full DEF net sections before and after the one-net route. Tried encoding `FIXED` in wire paths through incremental DEF import on a separate copy.
Results: The one-net probe changed 14 unrelated nets, six of them clock nets. The second probe stopped before routing because the clock wire still decoded as `ROUTED`. Neither changed the archived design. G6 hashes still match.
AI vs human: OpenCode ran and rejected both probes under Lingga's repair request. No G7 approval or submission decision changed.
Problems: Eight non-clock fanout violations and up to three capacitance violations remain on `electrical.LloCtT`. It is not clear how to lock non-target wires in the pinned OpenROAD build.
Next: Ask Lingga whether to test a fresh DEF import on a copy or run another full reroute. Recommend the bounded import test to avoid moving the violations again.

## 199 · 2026-12-05: OpenCode (TASK-122 repair recommendation)
Did: Reviewed the split-only extraction and the two routing probes in EVAL-053.
Results: Recommended testing fresh DEF import on a scratch copy. The test passes only if the target route returns and all other nets retain their wires and vias.
AI vs human: Lingga asked for a suggestion. OpenCode recommended the probe; Lingga has not selected it.
Problems: The current build's ability to preserve fixed wires remains unproven.
Next: If isolation works, test local load splits and buffer sizing. Otherwise, budget for diode loads before another full reroute.

## 200 · 2026-12-05: OpenCode (TASK-122 fixed-path and diode headroom trials)
Did: Imported the archived DEF into a fresh database. Started a one-net route test and a separate full reroute with buffer splits and three upsizes.
Results: All 41,137 non-target routes decoded as `FIXED`. The DEF records and all 41,138 guide records matched before routing. The one-net reroute then produced 46 detailed-route violations and 31 remained when the 12 min limit stopped it, so the isolation comparison never ran. The full repair passed its topology and placement checks. A trailing carriage return in the config path stopped its first invocation before routing, so OpenCode restarted it with a clean path. The new archive tool reproduced the committed split-only manifest exactly. G6 tag and layout hashes still match.
AI vs human: Lingga authorized the repair. OpenCode chose and started the isolated trials. No limit, gate, or submission decision changed.
Problems: A frozen layout leaves too little room to reroute the freed net, and one detailed-route pass needs more than 12 min. No new candidate has passed extracted checks.
Next: Read the diode headroom extraction. Run exact-netlist and physical checks only on a clean candidate. Treat local repair as unproven unless a longer isolation probe is needed as a fallback.

## 201 · 2026-12-05: OpenCode (TASK-122 long-net diode headroom)
Did: Routed the targeted repair on `electrical.m4WYEG`, then generated a structural split set for long loaded nets.
Results: All ten earlier offenders cleared. Extraction passes at +0.307 ns slow setup and +0.090 ns fast hold, with zero routing DRC, antenna and critical disconnected pins. Four new long nets exceed fanout and two `buf_1` outputs exceed capacitance by about 4 %. A census shows 76 signal nets carry 102 of the 108 antenna diodes, most of them long nets with two to five loads, so prediction from earlier routes is unreliable.
AI vs human: Lingga authorized the repair and told OpenCode to proceed. OpenCode chose the targeted split set and the long-net rule. No gate, limit or submission decision changed.
Problems: The design has 1,826 signal nets at exactly eight loads, so any diode creates an offender. The 401-net split changes a passing route and may disturb timing.
Next: Check extracted timing and electrical counts on `cts8-longnet-headroom`. If timing falls, restrict the split set to nets off the critical path.

## 202 · 2026-12-05: OpenCode (TASK-122 split result and jumper-first trial)
Did: Evaluated the 401-net structural split, then started a jumper-first antenna trial on the targeted base with no structural change.
Results: `electrical.TYSt4G` reached +0.700 ns slow setup, the best yet, and cut capacitance violations from two to one. Fanout violations rose from four to six and antenna diodes from 108 to 160. One clone branch, `eco_fanout__37486__out`, took 16 diodes across four loads. The clone-placement hypothesis does not explain it: the other 464 branches took 22 diodes in total.
AI vs human: Lingga asked whether the effort works. OpenCode reported that the method clears targets but does not yet close, and chose the jumper-first trial. No gate or limit changed.
Problems: Splitting long nets into few-sink branches can worsen the antenna ratio, so it is not the lever. The 20-load outlier shows one routing accident can dominate a branch.
Next: Read the jumper-first extraction. If diodes fall but offenders remain, fix the remaining named nets on that base instead of splitting more.

## 203 · 2026-12-05: OpenCode (TASK-122 jumper-first result and post-GRT repair)
Did: Evaluated the jumper-first trial and started the flow's post-global-route design repair on the same base.
Results: `electrical.EdjD8W` cut antenna cells from 108 to 60 and kept slow setup positive at +0.204 ns. The six remaining violations are the narrowest so far: three nets at 9 loads and capacitances 0.2 to 3.2 % over the 0.300 pF limit. DRC, antenna and critical disconnected pins are zero.
AI vs human: OpenCode selected jumper-first and the post-GRT repair under Lingga's standing repair request. No limit, gate or submission decision changed.
Problems: Neither trial closes the check. The remaining margin is small but not zero.
Next: Read the post-GRT repair extraction. If it closes, archive the layout and start the exact-netlist and physical checks.

## 204 · 2026-12-05: OpenCode (TASK-122 second targeted fix and pause)
Did: Ran two targeted load-rule passes and the post-global-route repair trial, then paused the electrical closure at Lingga's request.
Results: `electrical.cNW8TR` is the first CHG-031 route with zero capacitance and zero slew violations at all three corners. Slow setup is +0.165 ns and fast hold +0.100 ns. Routing DRC, antenna and critical disconnected pins are zero. Three fanout violations remain: `_45629_/X` at 12 loads, `_31702_/X` and `fanout629/X` at 9. Two are one split away; `_31702_` needs its input net split first. The post-GRT design repair was also measured: it repaired zero nets and degraded the route to seven fanout and five capacitance violations, so it is recorded as do not enable.
AI vs human: Lingga chose the target-7 systemic fallback only if needed, approved one more targeted iteration, then paused the work. OpenCode did not waive any check.
Problems: The fanout count has not reached zero. Five routes show offenders moving as antenna diodes move.
Next: Resume from `cNW8TR` with the three splits listed in `00_status.md`, then archive and start the exact-netlist and physical checks.

## 205 · 2026-12-05: OpenCode (TASK-122 final load-count pass and stopping point)
Did: Ran the chained load-count pass on `cNW8TR` after Lingga said to continue, and recorded the stopping point.
Results: `electrical.EmHxGT` applied `_31701_` 8 to 4 + 4, `_31702_` 5 to 2 + 3, `_45629_` 7 to 3 + 4 and `fanout629` 8 to 4 + 4. The chain worked, but fanout violations rose from three to seven and one capacitance violation returned. Timing stayed positive at +0.182 ns slow setup and +0.100 ns fast hold, with zero routing DRC, antenna and critical disconnected pins. Docker Desktop was stopped at the start of the run; OpenCode restarted the engine and reran from a clean directory.
AI vs human: Lingga authorized the pass by saying to continue. OpenCode ran it and stopped at the evidence, without waiving a check.
Problems: Six targeted passes all clear their named nets and move the protection cells elsewhere. `cNW8TR` remains the best route.
Next: Lingga decides between an accepted-deviation decision for the three fanout items on `cNW8TR` and a full re-place with a stricter fanout target.

## 206 · 2026-12-05: OpenCode (TASK-122 accepted layout and verification start)
Did: Recorded [DEC-006](04_decisions/DEC-006-accepted-fanout.md) after Lingga accepted the three fanout items, archived the exact `cNW8TR` views, and started the verification set.
Results: `runs/adopted/chg031-final/` holds the DEF, ODB, netlists and SPEF, identified by [chg031-final-layout.sha256](evals/EVAL-053/chg031-final-layout.sha256). The four-state pad test, acceptance replay and stream-out are running. Nothing is waived: Magic DRC, overlap, LVS, gate-level tests and precheck still apply.
AI vs human: Lingga chose to accept and verify. OpenCode wrote the decision record and started the checks. DEC-006 is `agreed` because Lingga approved it in this session.
Problems: The four-state pad test failed on the CHG-029 netlists and could not be cleared there.
Next: Read the three running checks, then start Magic DRC, overlap and LVS on the same stream-out checkpoint.

## 207 · 2026-12-05: OpenCode (TASK-122 physical checks and pad pass on chg031-final)
Did: Ran stream-out, Magic extraction with the illegal-overlap check, Netgen LVS and the four-state pad test on the accepted layout.
Results: Stream-out exited 0 with GDS SHA-256 `6ba49bc6084eb53cb0117c9b2bebaeac49378de5aa9bddae532ed3b73419b8b1`. Illegal overlap is 0, LVS reports zero device, net, property and unmatched differences, and Netgen says "Circuits match uniquely". The four-state pad test passes on the exact archived netlist (exit 0, seed 1796368754, netlist hash `755126837c…`), which the CHG-029 netlists failed. Magic DRC and the gate-level acceptance replay were restarted after a host reboot and are running.
AI vs human: OpenCode ran the checks under Lingga's standing verification request. No result was claimed before it finished.
Problems: The host reboot killed the first attempts of three checks. Magic DRC has not reported yet.
Next: Read Magic DRC and the acceptance replay, then update `TEST-ACC-014` and the G7 evidence.

## 208 · 2026-12-05: OpenCode (TASK-122 verification complete, task closed)
Did: Finished Magic DRC, recorded the full verification set on the accepted layout, set `TEST-ACC-014` to passing against stored evidence, and closed TASK-122.
Results: Magic DRC reports 0 errors (70 minutes). The gate-level acceptance replay passed all four cases, and its results are stored in `test/gate-acceptance/`. On `chg031-final`: timing passes, capacitance and slew are zero, routing DRC, antenna, disconnected pins, Magic DRC, illegal overlap and LVS are all clean, and both gate-level tests pass. The only deviation is the three fanout items in DEC-006.
AI vs human: OpenCode ran the checks under Lingga's verification request and did not waive anything beyond the DEC-006 items Lingga approved.
Problems: G7 is not met. It lists 27 open points: 15 planned acceptance tests, 12 unverified Must requirements, and the missing write-up.
Next: Build the G7 package, starting with `WRITEUP.md` and the acceptance tests.

## 209 · 2026-12-05: OpenCode (TASK-123 LaTeX write-up with diagrams)
Did: Wrote the submission write-up in LaTeX at Lingga's request, with two TikZ diagrams, and added the build and preview scripts.
Results: `writeup/protoemu-writeup.tex` builds to a 6-page PDF with `writeup/build.sh` inside a Debian container. It covers the problem, the architecture, the timed-I/O model, the ISA, the process, the silicon figures, the two hard parts, AI use, limits, reproducibility and pinout. `WRITEUP.md` points to it, so the G7 write-up requirement is met. G7 now lists 26 open points instead of 27.
AI vs human: Lingga chose LaTeX, plain technical English, no AI-slop prose, and asked for a diagram. OpenCode wrote the text, the diagrams, the build scripts and the records.
Problems: The full TeX Live image pull stalled for 40 minutes and was abandoned. A Debian container with the needed packages builds the document in minutes. Checks: two label collisions in Figure 1 and one in Figure 2 were fixed after rendering the pages to images.
Next: Record the 15 remaining acceptance tests against their evidence.

## 210 · 2026-12-05: OpenCode (TASK-124 write-up revision and GDS snapshot)
Did: Audited the first draft for awkward prose and claims that did not match the design. Rewrote it in first person around the project chronology and replaced the UART example with the schedule used by the program in `sw/examples/`.
Results: KLayout rendered the routing metal from the `chg031-final` stream-out GDS. Its SHA-256 matches the EVAL-053 record. The PDF built to five pages without layout warnings, and all five pages were rendered and inspected. The trace check has zero errors and two existing warnings. G7 still has 26 open points.
AI vs human: Lingga asked for a plain account of the development process and a tool-rendered layout snapshot. OpenCode edited the prose and diagrams, verified the GDS hash and rendered the image. No hardware or sign-off decisions changed.
Next: Lingga reviews the PDF; record the outstanding acceptance tests against their evidence.

## 211 · 2026-12-05: OpenCode (TASK-125 V-model and RP2350 loading)
Did: Added the author's full name, drew the project's design-to-test pairs, and documented SPI wiring, image framing, loading and restart using the UART example.
Results: The assembler emitted 15 instructions and the expected UART configuration. The loader RTL and pin-level regression both use a single `DATA` frame for the program. Rebuilt and inspected all six PDF pages and replaced the original file. No hardware, firmware or sign-off status changed.
AI vs human: Lingga supplied his full name and requested the diagram and programming walkthrough. OpenCode edited and checked the report against the project evidence.
Next: Review the revised report and continue with the remaining acceptance tests.

## 212 · 2026-12-05: OpenCode (TASK-126 low-speed USB exploration)
Did: Built a 58-word fixed USB SETUP/DATA0 image and a host fixture that produces the stimulus independently. Loaded the image over SPI and checked the pins in Icarus on RTL matching `g6-verified`.
Results: TEST-SYS-016 passed. The fixed request got an ACK 162 cycles after the host end-of-packet transition at nominal speed. Both tested ±1% period offsets failed to get a reply. Four negative controls stayed silent. Raw measurements and cocotb evidence are linked from EVAL-054. No RTL, layout, acceptance or gate status changed.
AI vs human: Lingga approved the USB feasibility trial. OpenCode built the probe, ran it and recorded the bounds. No decision was made to add USB hardware.
Next: If Lingga wants to continue USB, try timing recovery on signal transitions and a second valid payload without changing the tapeout RTL.

## 213 · 2026-12-05: OpenCode (TASK-127 documentation order)
Did: Numbered the journal in session order, sorted tasks, system tests and status-board change notes by ID, added task headings for G5 through G7, and repaired two journal links.
Results: Checked the numbered design series for gaps and duplicates. Existing records kept their IDs, statuses and evidence.
AI vs human: Lingga requested the cleanup. OpenCode audited and organized the records. No design or sign-off decisions changed.
Next: Continue G7 acceptance evidence review.

## 214 · 2026-12-05: OpenCode (TASK-128 Tiny Tapeout documentation navigation)
Did: Replaced the stock README with a project overview and smoke-test instructions. Filled the Tiny Tapeout datasheet sections and linked the existing numbered design records through an index.
Results: The Tiny Tapeout documentation check passed for `ihp-sg13cmos5l`. Verified 43 local links and workflow targets. The Icarus smoke test passed and the UART example assembled to 15 words.
AI vs human: Lingga asked to align navigation with the Tiny Tapeout template. OpenCode wrote and checked the documentation. RTL, metadata, workflows and acceptance status did not change.
Problems: The existing docs workflow does not set the IHP PDK explicitly. The full CI datasheet build was not run locally.
Next: Continue G7 acceptance evidence review. Confirm the docs workflow PDK setting before changing it.

## 215 · 2026-12-05: OpenCode (TASK-129 IHP datasheet build)
Did: Set the Tiny Tapeout docs workflow to `ihp-sg13cmos5l`, matching the GDS workflow. Ran `tt_tool.py --check-docs --create-pdf --pdk ihp-sg13cmos5l` in a local copy with tt-support-tools `53ac72e`, Pandoc 3.1.3 and Typst 0.13.1.
Results: The docs check and PDF build passed. Inspected both pages, including the UART instructions and generated pinout, and verified the repository link targets in the PDF. The generated file is local at `runs/task129-datasheet/datasheet.pdf`.
AI vs human: Lingga approved setting the workflow PDK. OpenCode made the change and checked the datasheet. No RTL, layout or gate status changed.
Next: Continue G7 acceptance evidence review. GitHub Actions has not run for this change.

## 216 · 2026-12-07: Lingga + OpenCode (TASK-130 candidate precheck)
Did: Matched `chg031-final` against the archived layout and gate-level replay hashes, compared the wrapper and pinout against the template, and ran Tiny Tapeout precheck on that exact GDS on December 5.
Results: All 10 prechecks passed, with zero KLayout DRC markers. Recorded the results and hashes in the [candidate report](../reports/precheck/20261205_chg031/README.md). Set `TEST-ACC-002` and `TEST-ACC-003` to passing and corrected the stale candidate note in `TEST-ACC-014`. G7 remains open.
AI vs human: Lingga asked to proceed with candidate verification. OpenCode ran the checks and recorded the evidence, without modifying RTL or layout or choosing the submission branch.
Problems: `main` lacks the capture deadline reset used by the archived GDS. The local pass does not establish `TEST-ACC-005` for a submission build.
Next: Lingga chooses the submission branch and the way to carry the exact RTL and layout forward. Then complete the release build and remaining acceptance checks.

## 217 · 2026-12-07: Lingga + OpenCode (TASK-131 capture reset on main)
Did: Applied only the CHG-031 deadline reset to `main`. Verified that `src/` and `info.yaml` match the archived layout's source `7dd55ca` byte for byte. Updated the timing test to check the CHG-031 reports instead of the historical G6 reports.
Results: Verilator lint passed. Nine focused Icarus tests and the routed timing evidence check passed. OpenROAD reproduced all three timing corners on the saved ODB and SPEF with no constraint diagnostics. The composed reset proof inputs match the prior passing CHG-031 run. All archived layout and precheck input hashes still match, and `g6-verified` did not move.
AI vs human: Lingga chose to bring the fix onto `main`. OpenCode applied it, rechecked the affected records and preserved the layout and tag.
Problems: One simulation attempt hit the tool's time limit; the full focused rerun passed. The release build and its precheck evidence remain open.
Next: Prepare the submission build from `main` and tie the delivered artifact to its hardening, precheck and gate-level evidence.

## 218 · 2026-12-07: Lingga + OpenCode (TASK-132 submission build)
Did: Built a local ZIP with the `f4753fe` source snapshot and the exact prechecked `chg031-final` views. Started a separate clean build of the same commit with the Tiny Tapeout configuration and LibreLane.
Results: Verified all 668 bundled files against the manifest and checked the source against `git archive`. The clean build produced a different GDS and netlist, then exited 2. Worst setup was −1.654 ns with 35 violations. All 10 separate prechecks passed on the clean GDS, with zero DRC markers. The [comparison record](../reports/submission/20261207_chg031/README.md) has the exact hashes and results.
AI vs human: Lingga asked to prepare and compare the submission build. OpenCode packaged the verified inputs and started the separate build. Nothing was pushed, uploaded or adopted.
Next: Confirm whether Tiny Tapeout accepts the verified archive as a submission artifact. Otherwise, reproduce its physical repairs in the submission flow and reverify the resulting artifact. Do not use the timing-failing clean build.

## 219 · 2026-12-07: Lingga + OpenCode (TASK-133 local physical repair replay)
Did: Added a [local replay command](../reports/harden/20261207_chg031_replay/README.md) for the last five CHG-031 load splits. It checks the original pre-route input, applies the splits, reroutes, and streams out in separate directories.
Results: Reroute and stream-out exited 0. The DEF, ODB, netlists and LEF matched byte for byte. Only timestamp fields differed in the SPEF and GDS. Extracted worst setup and hold matched at +0.164674 ns and +0.100439 ns. Added an automatic output comparison and ran it successfully on the saved results.
AI vs human: Lingga asked to reproduce the fixes locally. OpenCode ran and checked the replay. No RTL, workflow, or accepted archive changed.
Next: Decide whether to deliver the exact prechecked archive or automate a build using a portable checkpoint. A build from source alone still needs the earlier repair stages.

## 220 · 2026-12-07: Lingga + OpenCode (TASK-134 rebuild from source)
Did: Started a [fresh CHG-031 bootstrap](../reports/harden/20261207_chg031_rebuild/README.md) from Git-tracked `main` with the original clock period, tools and floorplan. Encoded the earlier repair sequence with guards for each intermediate ODB.
Results: Both placement checkpoints and all eight repair ODBs matched. Final routing and stream-out exited 0. The DEF, ODB, netlists, LEF and all three timing corners matched the archive. Only date fields differ in the SPEF and GDS. The archive remained a comparison input only; no saved ODB was used to build.
AI vs human: Lingga asked to continue reproducing the fixes. OpenCode prepared and started the local rebuild. No RTL, workflow or submission artifact changed.
Next: Choose the delivery path for the verified GDS. The stock GitHub Actions build is unchanged. The existing precheck remains tied to the original GDS hash.

## 221 · 2026-12-07: Lingga + OpenCode (TASK-135 repaired build in CI)
Did: Replaced the stock GDS job with the verified repair pipeline and added packaging, a pinned toolchain and a gate-level job that runs the acceptance suite. Added scripts for the full build, artifact packaging and local gate-level runs.
Results: A local rehearsal on `main` `9faf831` rebuilt placement and the clock tree, matched all eight repair databases, routed and verified the layout. It packaged GDS `6584079d8b1e6c6412fcd4b2bafe45bd36bc7bd7a5d6b15a8acc9024b27cac65` with the accepted netlist `755126837c2c7dc78f8acbaf7f40e756d328be150c6bb31d831b3bcd369411be`. `actionlint` passed, and precheck passed all 10 checks on that exact GDS with zero DRC markers.
AI vs human: Lingga asked to wire in the tested flow. OpenCode made the change and ran the rehearsal. Nothing was pushed, tagged or submitted.
Problems: The stock gate-level smoke test does not complete on the accepted netlist, so the gate-level job runs the suite that was actually verified. The workflow has not run on GitHub.
Next: Push only when Lingga agrees, then confirm the GitHub Actions run produces the same verified artifact.

## 222 · 2026-12-07: Lingga + OpenCode (TASK-136 acceptance evidence)
Did: Audited the documentation acceptance checks against the repository and records. Compared the initial commit with the upstream IHP template, checked anonymous repository access, checked the opcode table against the decoder, and reviewed the built write-up.
Results: Closed `TEST-ACC-001`, `TEST-ACC-011`, `TEST-ACC-012` and `TEST-ACC-015`. Corrected the write-up's process name (it said SG13G2) and its precheck statement, then rebuilt the 6-page PDF with no errors or overfull boxes. G7 fell from 20 to 13 open points. `TEST-ACC-006` and `TEST-ACC-010` stay planned because the public branch is still behind and the workflow has not run.
AI vs human: Lingga asked to continue with the remaining work. OpenCode ran the audits and edited the write-up. No RTL or layout changed.
Problems: `TEST-ACC-008` and `TEST-ACC-009` have no example programs or tests yet. The board, deadline, AI-review and freeze checks need Lingga or hardware.
Next: Write the concurrent UART/SPI example and test, then decide with Lingga whether the SPI and I2C target roles are in scope for the submission.

## 223 · 2026-12-07: Lingga + OpenCode (TASK-137 push)
Did: Pushed `main` from `57c8b37` to `f732d76` and checked the public repository and the started workflows.
Results: The anonymous clone at `f732d76` contains the RTL, tests, design records, write-up, license and precheck report, so `TEST-ACC-006` passed. The docs workflow passed. The GDS job failed immediately in its build step, before the first script output; `TEST-ACC-010` stays open.
AI vs human: Lingga asked to push. OpenCode pushed and monitored the runs.
Problems: The GDS build step failed at 13:43:59 with no elapsed time, so it stopped at a preflight check. The most likely cause is the Docker image-ID equality check, which depends on how Docker reports a digest-pulled image. The PDK path is the next suspect.
Next: Re-run with the preflight made layout-independent and the image check replaced by presence plus a digest fallback.

## 224 · 2026-12-07: Lingga + OpenCode (TASK-138 concurrent UART and SPI)
Did: Added `test_concurrent_uart_spi` to `test/test_contention.py`. It runs one image with UART receive at 115200 baud and two 16-bit SPI mode-0 exchanges at 1 MHz.
Results: The test passed in 570.7 µs of simulated time. Three UART bytes were received once in order, both SPI directions matched, the minimum SPI margin was 1 clock, and both exchanges overlapped UART data-bit transitions. `TEST-ACC-008` is passing.
AI vs human: Lingga asked to continue with the remaining checks. OpenCode wrote the test and registered the result.
Next: Fix the GDS job preflight and re-run.
