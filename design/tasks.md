# Tasks

Units of work. Agents pick the first `todo` task of the current stage that is not blocked, set it
to `doing`, and to `done` when finished (or `blocked` with the reason).
Tasks are listed by ID, not by completion date. Keep existing IDs and dependencies unchanged.
Append new tasks with the next number. Keep tasks small (one session each).
See the [journal](journal.md) for the order in which work happened.

Format:

```markdown
### TASK-NNN — <title>
- Status: todo
- Owner: agent | Lingga
- Works on: <IDs>
- Blocked by: <TASK IDs or gate>
Done when: <clear finish condition>
```

---

## Stage G1 — Requirements

### TASK-001 — Review and agree requirements
- Status: done
- Owner: Lingga
- Works on: REQ-RULE-001, REQ-FLEX-001, REQ-PROTO-001, REQ-DEL-001, REQ-GOAL-001
Done when: every REQ in `01_requirements.md` is `agreed` or `rejected` (decide the REQ-GOAL
proposals and stretch-protocol priorities), `check_trace.py --gate G1` says MET, tag `g1-req`.

### TASK-002 — Set up the WSL tool environment
- Status: done
- Owner: Lingga
- Works on: REQ-RULE-001
Done when: `bash scripts/check_env.sh` shows OK for every tool except possibly librelane
(installed later by `harden.sh --setup`).

### TASK-003 — Prove the simulation flow
- Status: done
- Owner: agent
- Works on: REQ-RULE-001
- Blocked by: TASK-002 (simulation prerequisites only)
Done when: `bash scripts/sim.sh` runs the template's example test and it passes; result noted
in the journal.

### TASK-004 — Prove the hardening flow
- Status: done
- Owner: agent
- Works on: REQ-RULE-008
- Blocked by: TASK-003
Result: hardening and gate-level simulation passed. See the [smoke-test report](../reports/harden/20261120_1602/README.md) for the steps used to resume the setup wrapper in the WSL copy.
Done when: the local flow started by `bash scripts/harden.sh --setup` hardens the stock RTL, `gl_sim.sh` passes on the resulting netlist, and the journal records the runtime and any workarounds. (Ask Lingga before installing Docker.)

## Stage G2 — Specification (start after G1)

### TASK-005 — Spec for rules and constraints
- Status: done
- Owner: agent
- Works on: REQ-RULE-002, REQ-RULE-003, REQ-RULE-004, REQ-RULE-005, REQ-RULE-006, REQ-RULE-007
- Blocked by: G1
Done when: each agreed REQ-RULE item has SPEC(s) or an acceptance TEST; all drafts proposed to Lingga.

### TASK-006 — Spec for UART, SPI and I2C
- Status: done
- Owner: agent
- Works on: REQ-PROTO-001, REQ-PROTO-002, REQ-PROTO-003
- Blocked by: G1
Done when: measurable SPECs exist for baud rates/accuracy, SPI modes/clock rates, I2C speeds,
clock stretching and ACK handling, each with a planned system TEST.

### TASK-007 — Spec for programmability and host interface
- Status: done
- Owner: agent
- Works on: REQ-FLEX-001, REQ-FLEX-002, REQ-FLEX-003, REQ-RULE-006, REQ-GOAL-001
- Blocked by: G1
Done when: SPECs say how "unplanned protocol" support is judged (benchmark list), what the
toolchain must provide, and how programs are loaded/reloaded; each has a planned TEST.

### TASK-008 — Acceptance tests and verification plan
- Status: done
- Owner: agent
- Works on: REQ-PROTO-004, REQ-PROTO-005, REQ-DEL-001, REQ-DEL-002, REQ-DEL-003, REQ-DEL-004, REQ-DEL-005, REQ-GOAL-002, REQ-GOAL-005
- Blocked by: G1
Done when: each agreed Must or Should requirement without a SPEC has an acceptance TEST,
the remaining Could requirements have conditional checks, and `06_verif_plan.md` lists methods per level.

### TASK-009 — Benchmark suite for architecture evaluation
- Status: done
- Owner: agent
- Works on: REQ-FLEX-001, REQ-GOAL-001, REQ-PROTO-001, REQ-PROTO-002, REQ-PROTO-003, REQ-PROTO-004
- Blocked by: G1
Done when: `models/benchmarks/` lists each benchmark protocol (targets + non-targets) with its
timing numbers at 60 MHz, ready for stage G3 EVALs.

## Stage G3: Architecture

### TASK-010 — Draft architecture candidates and comparison plans
- Status: done
- Owner: agent
- Works on: EVAL-001, EVAL-002
Historical scope: drafted ARCH-A, ARCH-B, and ARCH-C before the selection.
Done when: three candidates cover all benchmark profiles and the evaluation plans define comparable evidence for protocol fit, physical risk and toolchain effort.

### TASK-011 — Build and run the shared protocol benchmark models
- Status: done
- Owner: agent
- Works on: EVAL-001
- Blocked by: TASK-010
Done when: each candidate has reproducible per-case results, starting with SPI, I2C stretching and concurrency. The exploratory models and traces are in EVAL-001; image and latency checks remain open.

### TASK-012 — Compare mapped area, timing risk and image tooling
- Status: done
- Owner: agent
- Works on: EVAL-002
- Blocked by: TASK-013
Done when: mapped size and timing evidence, input assumptions and image build steps are recorded for each viable design point.

### TASK-013 — Check encodings and rerun the critical protocol cases
- Status: done
- Owner: agent
- Works on: EVAL-001, EVAL-002
- Blocked by: TASK-011
Done when: candidate images for 1 MHz SPI, stretched Fast-mode I2C and UART/SPI overlap can be built, their sizes can be compared to the proposed stores, and the clock-level reruns account for fetch, branch and event latency. Record any candidate needing a revised design point.

### TASK-014 — Draft the architecture decision
- Status: done
- Owner: agent
- Works on: DEC-001
- Blocked by: TASK-012, TASK-013
Done when: the draft compares all three options using both evaluations, recommends an option, and records proposed weights and risks for Lingga to review.

### TASK-015 — Score the architecture decision
- Status: done
- Owner: agent
- Works on: DEC-001
- Blocked by: TASK-014
Done when: DEC-001 records Lingga's approved weights, the scores from both evaluations, and the six sensitivity tests. The architecture remains unselected until Lingga approves it.

### TASK-016 — Record the architecture selection
- Status: done
- Owner: agent
- Works on: DEC-001, ARCH-B
- Blocked by: TASK-015
Done when: Lingga's selection is recorded in DEC-001 and the architecture options, and the G3 checker is run before asking for sign-off.

### TASK-017 — Record G3 sign-off
- Status: done
- Owner: agent
- Works on: DEC-001, ARCH-B
- Blocked by: TASK-016
Done when: Lingga approves closing G3, the gate check reports MET, the sign-off commit is tagged `g3-arch`, and the status board moves to G4.

## Stage G4: Micro-architecture

### TASK-018 — Outline ARCH-B blocks and unit-test coverage
- Status: done
- Owner: agent
- Works on: ARCH-B, DEC-001
- Blocked by: G3
Done when: draft block records define responsibilities and interface boundaries. Each block has a planned unit test. Record open decisions for the timed-I/O queue, capture ownership, timestamp wrap, shared issue path, loader, and pin allocation.

## Repository maintenance

### TASK-019 — Set up GitHub SSH in WSL
- Status: done
- Owner: agent
Done when: WSL Git can reach the repository over SSH and a dry-run push succeeds without a Windows credential helper.

## Stage G4: Evidence and review

### TASK-020 — Check timed-I/O and issue contracts against the critical profiles
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER, TEST-INT-001, EVAL-003
- Blocked by: TASK-018
Done when: a reproducible cycle-level replay reports issue wait, admission slack, slot use and wrap behavior, and supports a recommendation on queue, capture and issue rules.

### TASK-021 — Compare RP2350 transports and pin maps
- Status: done
- Owner: agent
- Works on: BLK-HOST, BLK-PADS, BLK-PROGRAM, TEST-INT-002, EVAL-004, DEC-002, CHG-001
- Blocked by: TASK-018
Done when: the transport comparison accounts for synchronized handshakes, image loading within the specified limit, concurrent pin use, host payload buffering, and stop/reload timing.

### TASK-022 — Distinguish data and control in the ARCH-B diagram
- Status: done
- Owner: agent
- Works on: ARCH-B
Done when: the editable diagram and SVG distinguish solid data from dashed control, and the project records that convention for future revisions.

### TASK-023 — Review the loader transport proposal
- Status: done
- Owner: Lingga
- Works on: DEC-002, CHG-001
- Blocked by: TASK-021
Done when: Lingga approves the SPI proposal or records which option or interfaces to revise.

### TASK-024 — Specify loader recovery
- Status: done
- Owner: agent
- Works on: CHG-002, BLK-HOST, BLK-PADS, TEST-UNIT-007, TEST-INT-002, TEST-SYS-010
- Blocked by: TASK-023
Done when: the draft defines host timeouts and safe recovery from interrupted requests, interrupted or corrupted replies, and reset. The proposed checks cover these cases without assuming the host can safely repeat a command with side effects.

### TASK-025 — Review SPI loader recovery
- Status: done
- Owner: Lingga
- Works on: CHG-002
- Blocked by: TASK-024
Done when: Lingga approves the recovery proposal or records what to revise.

### TASK-026 — Compare ISA timestamp representations
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-TIMER, TEST-UNIT-001, TEST-INT-001, EVAL-005, DEC-003, CHG-003
- Blocked by: TASK-025
Done when: a reproducible exploration compares paired 16-bit registers with a dedicated timestamp operand. Check 24-bit wrap and report instruction count and timing impact for scheduling from an input capture.

### TASK-027 — Review the captured timestamp proposal
- Status: done
- Owner: Lingga
- Works on: DEC-003, CHG-003
- Blocked by: TASK-026
Done when: Lingga approves the proposed timestamp operand or records which option or behavior to revise.

### TASK-028 — Prototype timestamp instruction encoding
- Status: done
- Owner: agent
- Works on: DEC-003, BLK-CORE, BLK-PROGRAM, TEST-INT-001, EVAL-006
- Blocked by: TASK-027
Done when: a draft 24-bit encoding covers capture saves and timed operations, including a plan for offsets that do not fit one instruction. Re-encode and replay stretched I2C and concurrent UART/SPI programs. Report program size and deadline slack without changing RTL.

### TASK-029 — Compare timed drive encodings for eight pads
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-PADS, EVAL-006, EVAL-007, TEST-INT-001
- Blocked by: TASK-028
Done when: compare encodings that can address all eight pads and control output enable. Check instruction count and deadline slack for the critical programs, and identify the operations that need a 60 MHz timing probe before ISA sign-off.

### TASK-030 — Probe eight-pad issue and retirement timing
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-PADS, SPEC-PHY-001, EVAL-007, EVAL-008
- Blocked by: TASK-029
Done when: an exploratory physical model compares the compact and vector issue paths and measures the deadline/admission and due-to-pad paths at 60 MHz. Report timing and area limits before proposing final opcodes. Do not change production RTL.

### TASK-031 — Draft the ISA and block review package
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER, BLK-PROGRAM, BLK-HOST, BLK-PADS, EVAL-007, EVAL-008, DEC-004, CHG-004
- Blocked by: TASK-030
Done when: present the proposed instruction formats and block contracts for review. Record outstanding encoding, execution and timing risks. Do not change the approval status of any block.

### TASK-032 — Review the timed pad formats
- Status: done
- Owner: Lingga
- Works on: DEC-004, CHG-004
- Blocked by: TASK-031
Done when: Lingga approves carrying both pad formats into the ISA draft or records what to revise. This is not G4 approval.

### TASK-033 — Prototype generic host payload instructions
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-HOST, TEST-UNIT-001, TEST-INT-001, EVAL-009, CHG-005
- Blocked by: TASK-032
Done when: propose context-local instructions for reading and writing payload. Replace fixture-specific reports in a replay of concurrent UART/SPI. Check that FIFO backpressure blocks only the requesting context and that each payload operation retires once.

### TASK-034 — Review the generic host payload operations
- Status: done
- Owner: Lingga
- Works on: CHG-005, EVAL-009
- Blocked by: TASK-033
Done when: Lingga approves the proposed draft operations or records what to revise.

### TASK-035 — Prototype edge capture and elapsed-time instructions
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-CAPTURE, BLK-TIMER, SPEC-PROG-003, TEST-UNIT-004, EVAL-010, CHG-006
- Blocked by: TASK-034
Done when: propose how a program captures rising and falling edges and measures intervals across timer wrap. Replay a non-target input workload such as RC5 and report timing and program size. Do not freeze opcodes or change production RTL.

### TASK-036 — Review the edge and elapsed-time operations
- Status: done
- Owner: Lingga
- Works on: CHG-006, EVAL-010
- Blocked by: TASK-035
Done when: Lingga approves the proposed behavior for the draft ISA or records what to revise.

### TASK-037 — Specify modular wait and fence behavior
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-CAPTURE, BLK-TIMER, TEST-UNIT-001, TEST-UNIT-004, EVAL-011, CHG-007
- Blocked by: TASK-036
Done when: propose how timed waits and fences handle already-reached targets, future targets and timer wrap. Check the boundaries in the model and keep final opcodes and production RTL unchanged.

### TASK-038 — Review the modular guard rule
- Status: done
- Owner: Lingga
- Works on: CHG-007, EVAL-011, BLK-CORE, BLK-CAPTURE, BLK-TIMER, TEST-UNIT-001, TEST-UNIT-004, TEST-UNIT-005
- Blocked by: TASK-037
Done when: Lingga approves the proposed fence and wait guard behavior for the draft ISA or records what to revise. After approval, apply CHG-007 to the block, test and ISA records.

### TASK-039 — Specify global fault, flush and pending-operation ordering
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, TEST-UNIT-001, TEST-UNIT-003, TEST-UNIT-004, EVAL-012, CHG-008
- Blocked by: TASK-038
Done when: propose what happens on the edge where one context faults, halts or is flushed while drives, captures, guards or payload transfers are pending. Settle the order against `safe` pad overrides. Check in the model that no operation commits twice or half-commits. Keep opcodes and production RTL unchanged.

### TASK-040 — Review the fault, stop and halt ordering
- Status: done
- Owner: Lingga
- Works on: CHG-008, EVAL-012, BLK-CORE, BLK-HOST, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, TEST-UNIT-001, TEST-UNIT-003, TEST-UNIT-004, TEST-UNIT-006, TEST-UNIT-007, TEST-INT-002
- Blocked by: TASK-039
Done when: Lingga approves the proposed ordering and run states for the draft ISA, including the two listed choices, or records what to revise. After approval, apply CHG-008 to the block and test records.

### TASK-041 — Settle the two-word elapsed-time writeback
- Status: done
- Owner: agent
- Works on: BLK-CORE, TEST-UNIT-001, EVAL-013, CHG-009
- Blocked by: TASK-040
Done when: compare register-file write options for `edge_delta` (one write port over two retirement cycles against two write ports in one) by issue cost in the RC5 and overlap replays and by synthesized area. Propose one. Keep opcodes and production RTL unchanged.

### TASK-042 — Settle payload FIFO depth and same-edge host/core access
- Status: done
- Owner: agent
- Works on: BLK-HOST, BLK-CORE, TEST-UNIT-007, EVAL-014, CHG-010
- Blocked by: TASK-041
Done when: define what happens when the host and a context access the same payload FIFO on one edge, including full and empty boundaries. Size the FIFO depth from the baseline and non-target replays and from synthesized area. Propose one rule and depth. Keep opcodes and production RTL unchanged.

### TASK-043 — Replay all baseline and non-target programs on the draft ISA
- Status: done
- Owner: agent
- Works on: SPEC-PROG-001, SPEC-PROG-003, BLK-CORE, EVAL-016, CHG-012
- Blocked by: TASK-044
Done when: assemble UART TX/RX, every baseline SPI and I2C case and the non-target examples with only draft-ISA operations and host payload. Replay them under the CHG-007 and CHG-008 rules and report pass/fail, words and timing margins.

### TASK-044 — Review the payload FIFO rule and depth
- Status: done
- Owner: Lingga
- Works on: CHG-010, EVAL-014, CHG-011, DEC-005, BLK-HOST, BLK-CORE, BLK-PADS, TEST-UNIT-001, TEST-UNIT-007, TEST-SYS-005, TEST-SYS-010
- Blocked by: TASK-045
Done when: Lingga approves the same-edge rule and depth 8 for the draft, or records what to revise, and decides whether to pursue a faster loader or multi-word `READ`. After approval, apply CHG-010 to the block and test records.

### TASK-045 — Model faster loader clock and multi-word payload transfers
- Status: done
- Owner: agent
- Works on: BLK-HOST, SPEC-UART-001, SPEC-UART-002, EVAL-015
- Blocked by: TASK-042
Done when: sweep loader SCK rate, per-frame overhead, words per transaction and FIFO depth for UART receive and transmit bursts at 38,400 to 115,200 baud. Check which SCK rates the synchronizer timing model allows, and measure the area of multi-word FIFO support. Report data for Lingga's TASK-044 decision; change no agreed record.

### TASK-046 — Review the LSB-first shift option
- Status: done
- Owner: Lingga
- Works on: CHG-012, EVAL-016, BLK-CORE, TEST-UNIT-001
- Blocked by: TASK-043
Done when: Lingga approves the LSB-first `shift_pin` option or chooses documented host bit reversal. After approval, apply CHG-012 to the ISA draft, BLK-CORE and TEST-UNIT-001.

### TASK-047 — Evaluate a timeout for input waits (I2C clock stretching)
- Status: done
- Owner: agent
- Works on: EVAL-017, SPEC-I2C-003, BLK-CORE, BLK-CAPTURE, CHG-013
- Blocked by: TASK-046
Done when: run the EVAL-017 plan: model software polling, a timed wait and a per-context watchdog against all I2C cases plus stuck-SCL cases, with area for the hardware options. Recommend one option to Lingga; change no agreed record.

### TASK-048 — Review the timed wait
- Status: done
- Owner: Lingga
- Works on: CHG-013, EVAL-017, BLK-CORE, BLK-CAPTURE, TEST-UNIT-001, TEST-UNIT-004, TEST-SYS-009
- Blocked by: TASK-047
Done when: Lingga approves `wait_to` (C2) or keeps host `STOP` as the only recovery. After approval, apply CHG-013 to the ISA draft, BLK-CORE, BLK-CAPTURE and the tests.

### TASK-049 — Prepare the G4 block review
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-CAPTURE, BLK-DRIVE, BLK-HOST, BLK-PADS, BLK-PROGRAM, BLK-TIMER
- Blocked by: TASK-048
Done when: for each block, check that its record is consistent after CHG-005 to CHG-013, lists its interface, behavior and open items, and has at least one unit TEST that covers it. Produce a short review sheet per block for Lingga (g4-review step 2). Change no agreed record.

### TASK-050 — Review and agree the seven blocks
- Status: done
- Owner: Lingga
- Works on: BLK-CORE, BLK-CAPTURE, BLK-DRIVE, BLK-HOST, BLK-PADS, BLK-PROGRAM, BLK-TIMER
- Blocked by: TASK-049
Done when: Lingga has read the [block review sheets](05_microarch/g4-block-review.md) and agreed each block or recorded what to change. When all seven are agreed, run the G4 gate check and ask Lingga to pass G4.

Lingga approved all seven block contracts on 2026-11-22. This did not approve the G4 gate or freeze the ISA encoding.

### TASK-051 — Full-core timing probe
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-PROGRAM, BLK-DRIVE, BLK-CAPTURE
- Blocked by: TASK-049
Done when: synthesize and place a probe of the core with the saved-request path, the real register file and the timed-I/O interfaces, and report setup, hold and area against 60 MHz (g4-review step 3). Tracked separately from G4 agreement.

[EVAL-018](evals/EVAL-018-full-core-timing.md) records the completed probe. The measured baseline misses 60 MHz; no design change was applied.

### TASK-052 — Document ISA traceability and system sequences
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-PROGRAM, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER, BLK-PADS, BLK-HOST
Done when: the ISA draft links its programming model to the relevant G2 specs, and an editable chip-level sequence links to one detailed sequence per block. Cross-link the existing block records and structural diagrams. Do not change any behavior or approval status.

### TASK-053 — Compare a split issue path at 60 MHz
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, SPEC-PHY-001
- Blocked by: TASK-051
Done when: compare the baseline and a version that moves validation ahead of saved-request selection without adding an issue cycle. Measure setup, hold and area with the same flow, and check that retry, capture and fault ordering still work. Do not adopt a pipeline change or modify production RTL.

[EVAL-019](evals/EVAL-019-split-issue-timing.md) records the comparison. Both variants improved worst slow setup but failed 60 MHz. No production implementation was selected.

### TASK-054 — Test registered issue boundaries
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, SPEC-PHY-001, SPEC-I2C-003
- Blocked by: TASK-053
Done when: place staged probes at 60 MHz, check safe-edge and deadline behavior, and replay timing-sensitive Fast-mode I2C and concurrent UART/SPI on the staged RTL. Keep production RTL and agreed contracts unchanged.

[EVAL-020](evals/EVAL-020-staged-issue-timing.md) records the comparison. The retry-only variant passed 124/124 replay cases but missed setup. The deeper variant passed internal setup but failed contended I2C and shifted the UART/SPI fixture's chip-select schedule. No production pipeline was selected.

### TASK-055 — Shorten fresh writeback without adding issue cycles
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-PROGRAM, BLK-DRIVE, BLK-PADS, SPEC-PHY-001
- Blocked by: TASK-054
Done when: measure changes to the fresh instruction path against the retry-only control, replay the protocol cases on the leading candidate, and test clock-tree synthesis and hold repair on that candidate. Record limits without changing production RTL or contracts.

[EVAL-021](evals/EVAL-021-fresh-writeback-timing.md) records both candidates. Separate writeback passed 124/124 replay cases and met internal setup and hold after physical repair. Overall hold and routed timing remain open. No production implementation was selected.

### TASK-056 — Measure expired-retry fault ordering
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-PADS, SPEC-PHY-001
- Blocked by: TASK-055
Done when: compare the current fault schedules and an immediate-expiry variant at a free issue boundary. Test pin effects, arbitration and timing. Record evidence and remaining G4 decisions without changing an agreed contract.

[EVAL-022](evals/EVAL-022-expired-retry.md) records the timing, protocol replays and directed cases. [CHG-014](changes/CHG-014-expired-retry-selection.md) is proposed only. Both registered variants lose the final legal admission edge in one directed case.

### TASK-057 — Gather evidence for the reopened G4 decisions
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-HOST, SPEC-PHY-001
- Blocked by: TASK-056
Done when: compare retry policies that preserve the last legal edge, compare guarded timeout storage, and check the candidate ISA and host encodings against their models. Record recommendations and limits without adopting changes.

[EVAL-023](evals/EVAL-023-retry-and-timeout-alternatives.md) and [EVAL-024](evals/EVAL-024-encoding-check.md) record the evidence. [CHG-014](changes/CHG-014-expired-retry-selection.md) is rejected in favour of the existing same-cycle retry schedule.

### TASK-058 — Record the G4 decision approvals
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-HOST
- Blocked by: TASK-057
Done when: the four decision records carry Lingga's approval and the trace checker reports no new error.

Lingga approved all four [G4 decision recommendations](05_microarch/g4-decision-review.md) on 2026-11-22. CHG-014 is rejected. No block contract changed.

### TASK-059 — Place the agreed schedule with and without a host boundary
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, SPEC-PHY-001
- Blocked by: TASK-058
Done when: place the same-cycle retry with the separate writeback, run clock-tree synthesis and repair, and repeat with registered host configuration. Report setup, hold and area, and keep production RTL unchanged.

[EVAL-025](evals/EVAL-025-agreed-schedule-timing.md) records the runs. After repair the agreed schedule is within 23 to 37 ps of 60 MHz setup and passes hold. That is not closure margin.

## Stage G5: RTL and unit tests

### TASK-060 — Implement the timebase and program store
- Status: done
- Owner: agent
- Works on: BLK-TIMER, BLK-PROGRAM
- Blocked by: none
Done when: `src/cycle_timer.v` and `src/program_store.v` implement the agreed blocks, lint clean, and their cocotb tests (TEST-UNIT-005, TEST-UNIT-002) pass. Record the TEST status only after the test ran.

Both modules passed Verilator lint. `bash scripts/sim.sh` passed both unit tests and the template smoke test. The unit tests instantiate the blocks directly, without the host, core, or chip wrapper.

### TASK-061 — Shorten the core run-control cloud
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-PADS, EVAL-026
- Blocked by: none
Done when: propose and measure a partitioning of the run-control and payload-eligibility path that keeps the agreed host-visible timing. Record the result in an EVAL. Carry the partitioning forward only if the timing comparison supports it. Any change that moves a host-visible edge needs a CHG first.

[EVAL-026](evals/EVAL-026-core-payload-eligibility.md) records the candidate and TASK-065's physical comparison. The candidate did not improve worst setup slack, so it was not carried into production RTL.

### TASK-062 — Draft the external pin specification
- Status: done
- Owner: agent
- Works on: BLK-PADS, REQ-RULE-003, REQ-RULE-007
- Blocked by: none
Done when: record the proposed pin specs and system test in a CHG for Lingga's review. Leave the agreed specs and RTL unchanged.

[CHG-015](changes/CHG-015-pin-specification.md) records the draft. TASK-063 applies the approved change.

### TASK-063 — Add the approved pin specs to the baseline
- Status: done
- Owner: agent
- Works on: CHG-015, SPEC-PIN-001, SPEC-PIN-002, SPEC-PIN-003, BLK-PADS, TEST-SYS-014, TEST-INT-001, TEST-INT-002, TEST-UNIT-006
- Blocked by: none
Done when: add the approved specs and planned system test, recheck the pad contract and dependent test plans, and regenerate the trace. No RTL changes.

### TASK-064 — Match the top-level diagram to the block records
- Status: done
- Owner: agent
- Works on: ARCH-B, BLK-CORE, BLK-PROGRAM, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER, BLK-PADS, BLK-HOST
- Blocked by: none
Done when: label each block with its record ID and exact title. Publish a new editable diagram and SVG, and update the overview links. Keep the architecture and earlier diagrams unchanged.

Published [revision 3](05_microarch/diagrams/arch-b_v3.svg) and its [editable source](05_microarch/diagrams/arch-b_v3.drawio). All seven labels match their block records. The diagram geometry and wiring are unchanged.

### TASK-065 — Finish the physical comparison for EVAL-026
- Status: done
- Owner: agent
- Works on: EVAL-026, TASK-061, BLK-CORE, SPEC-PHY-001
- Blocked by: none
Both registered-host variants ran through placement, clock-tree synthesis, and repair with matching settings. Archived the reports and closed TASK-061 without a production RTL change.

### TASK-066 — Implement the shared issue core
- Status: done
- Owner: agent
- Works on: BLK-CORE, TEST-UNIT-001
- Blocked by: none
Done when: the core implements the agreed schedule and draft instruction set, passes lint and its standalone unit test, and leaves the chip wrapper and provisional encodings unchanged.

The core passed Verilator lint, generic Yosys synthesis and `check -assert`, and its cocotb unit test. The EVAL-026 variant was not used. The unit test uses stubs, so it does not verify chip wiring or timing.

### TASK-067 — Implement the timed output queue
- Status: done
- Owner: agent
- Works on: BLK-DRIVE, TEST-UNIT-003
- Blocked by: none
Done when: the four-slot queue passes Verilator lint and its cocotb test. Keep the pad registers and wrapper out of this task.

The queue passed Verilator lint, Verilog-2005 elaboration, Yosys synthesis and its cocotb scoreboard. The chip wrapper is unchanged.

### TASK-068 — Implement context-owned input capture
- Status: done
- Owner: agent
- Works on: BLK-CAPTURE, TEST-UNIT-004
- Blocked by: none
Done when: the two capture slots pass lint and the cocotb checks for ownership, observations, guards, timeouts and flush. Keep synchronization and chip wiring out of this task.

The capture block passed Verilator lint, Verilog-2005 elaboration, Yosys synthesis and TEST-UNIT-004. The chip wrapper is unchanged.

### TASK-069 — Implement the Tiny Tapeout pad adapter
- Status: done
- Owner: agent
- Works on: BLK-PADS, TEST-UNIT-006
- Blocked by: none
Done when: the standalone adapter implements the agreed pin map, synchronization, and registered drive. Pass lint and TEST-UNIT-006. Leave the chip wrapper unchanged until integration.

The adapter passed Verilator lint, Verilog-2005 elaboration, generic Yosys synthesis, and TEST-UNIT-006. The chip wrapper is unchanged.

### TASK-070 — Implement the host payload FIFOs
- Status: done
- Owner: agent
- Works on: BLK-HOST, TEST-UNIT-008
- Blocked by: none
Done when: the four depth-eight queues implement the agreed same-edge rule and support staged writes and peek-then-release reads. Verify the queues without SPI framing.

The four queues passed Verilator lint, Verilog-2005 elaboration, generic Yosys synthesis, and TEST-UNIT-008. SPI framing and command dispatch remain open.

### TASK-071 — Implement the SPI host loader and run control
- Status: done
- Owner: agent
- Works on: BLK-HOST, TEST-UNIT-007
- Blocked by: none
Done when: the loader validates SPI frames, controls image commit and execution, and uses the payload FIFOs for host commands. Pass lint and TEST-UNIT-007 before chip integration.

The standalone loader passed Verilator lint, Verilog-2005 elaboration, generic Yosys synthesis, and TEST-UNIT-007. The host values remain provisional. No chip wrapper changes.

### TASK-072 — Record G5 sign-off
- Status: done
- Owner: agent
- Works on: TASK-071, TEST-UNIT-007
- Blocked by: none
Lingga approved G5 and asked to publish the gate tag. The trace check reports G5 met with no errors and the two known warnings. G6 is now the current stage. The chip wrapper and encodings are unchanged.

## Stage G6: System verification

### TASK-073 — Integrate the chip wrapper and check load, run and stop
- Status: done
- Owner: agent
- Works on: TEST-INT-002, BLK-HOST, BLK-PROGRAM, BLK-PADS, BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER
- Blocked by: none
Wire the agreed interfaces in the Tiny Tapeout top module. Load a directed program over the real SPI pins and test publication, execution, stop priority and clean recovery.

The wrapper and Tiny Tapeout source list are in place. Verilator lint, Icarus Verilog-2005 elaboration, generic Yosys synthesis, and all 10 cocotb cases passed. Both TEST-INT-002 cases passed, and the five G4 stop model tests passed. No block interfaces or provisional encodings changed.

### TASK-074 — Verify shared issue under timed-I/O contention
- Status: done
- Owner: agent
- Works on: TEST-INT-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, BLK-TIMER
- Blocked by: none
Replay protocol images through the wrapper with the G4 peers. Check deadlines, capture results and host payload order under contention, queue pressure and timestamp wrap.

All 11 TEST-INT-001 scenarios and all 11 cocotb cases passed. The 12 relevant Python model tests passed. Peak occupancy was four entries, longest runnable-to-issue wait was four clocks, and minimum acceptance-to-deadline margin was 11 clocks. No RTL or encoding changed.

### TASK-075 — Verify the external pin interface
- Status: done
- Owner: agent
- Works on: TEST-SYS-014, SPEC-PIN-001, SPEC-PIN-002, SPEC-PIN-003, BLK-PADS
- Blocked by: none
Check the dedicated host pins and rotate an input, a push-pull output, and an open-drain output across all eight pads. Compare external output values and enables with the reference on every clock, including each safe edge and `DONE` hold.

TEST-SYS-014 passed all 13 cases, and the full cocotb regression passed all 12 tests. The system test uses external pins only and compares the pad trace with the G4 model. No RTL, pin assignment, or encoding changed. Board electrical checks remain open.

### TASK-076 — Verify reset convergence and state independence
- Status: done
- Owner: agent
- Works on: TEST-SYS-002, SPEC-RST-001, BLK-HOST, BLK-CORE, BLK-PADS
- Blocked by: none
Compare the same post-reset pin sequence from a cold instance and two different warm states. Check external state independence formally with two instances that start in independently unconstrained states.

Cold/warm simulation, the four-clock convergence proof, and 12-step bounded equivalence pass. The unbounded equality proof timed out at 120 s without a counterexample. To close the task, prove that state left uninitialized by reset cannot reach a valid read, then use those results in the two-copy proof.

TASK-079 closed the proof gap using the storage properties from TASK-078 and an inductive relation over the two complete RTL copies.

### TASK-077 — Verify reload on a fresh DUT
- Status: done
- Owner: agent
- Works on: TEST-SYS-003, SPEC-RST-002, BLK-HOST, BLK-PROGRAM
- Blocked by: none
Run program A and leave its image and held output intact. Model power loss with a separate, untouched DUT. Reset it, then load and run a different image through the same SPI pins.

TEST-SYS-003 passed, as did all 14 cocotb tests. Both images matched their reference pin traces. Program B returned its own sampled value, not program A's reply. No production RTL changed.

### TASK-078 — Prove reset freshness at the memory read boundaries
- Status: done
- Owner: agent
- Works on: TEST-SYS-002, SPEC-RST-001, BLK-HOST, BLK-PROGRAM
- Blocked by: none
Check that the real loader and store cannot read an unwritten program word, and that committed FIFO reads cannot observe slots left over from before reset. Keep these checks separate from the proof for all chip pins.

The loader, program store, and both FIFO contexts passed induction. The whole-chip retry with the proven loader and FIFO properties timed out after 120 s without a counterexample. TASK-076 remains blocked. No production RTL changed.

### TASK-079 — Compose the reset independence proof
- Status: done
- Owner: agent
- Works on: TEST-SYS-002, SPEC-RST-001
- Blocked by: none
Prove a relation between the two copies at the block boundaries. Compare live data only, and use the relation to prove pin equality after reset.

The `compose` proof passed the base case and temporal induction. TEST-SYS-002 now passes. No production RTL changed.

### TASK-080 — Verify UART transmit framing and bit timing
- Status: done
- Owner: agent
- Works on: TEST-SYS-004, SPEC-UART-001
- Blocked by: none
Load the UART TX example and payload through the SPI pins at all five specified baud rates. Check framing with an independent UART monitor and compare the TX pin and enable to the model on every clock.

TEST-SYS-004 passed at all five rates. The worst measured bit-period error was 0.032%, within the ±1% limit. The UART monitor decoded all 25 frames, and the pin trace matched the G4 model. No production RTL changed.

### TASK-081 — Verify UART receive tolerance and host drain
- Status: done
- Owner: agent
- Works on: TEST-SYS-005, SPEC-UART-002, BLK-HOST, BLK-CAPTURE
- Blocked by: none
Drive consecutive UART frames across the specified baud and phase matrix. At 115200 baud, check a continuous 64-byte stream while the host drains four-word READN requests at 1 MHz.

TEST-SYS-005 passed all 810 baud-error and phase cases. The continuous 64-byte run passed without a full FIFO. The 16 selected Icarus regression tests passed; Verilator ran the separate tolerance case. No production RTL changed.

### TASK-082 — Verify the SPI mode and rate matrix
- Status: done
- Owner: agent
- Works on: TEST-SYS-006, SPEC-SPI-001
- Blocked by: none
Exchange two bytes in each direction at 100 kHz and 1 MHz in modes 0 through 3. Check both data directions and the pin timing against the reference and the independent SPI target.

TEST-SYS-006 passed all eight cases. Both directions carried the expected asymmetric bytes, and every half-period equalled nominal. The monitor rejects a wrong sample edge or half-period. The full cocotb regression passed all 18 tests, and nine Python SPI/UART model tests passed. No production RTL changed.

### TASK-083 — Verify I2C bus timing and open-drain drive
- Status: done
- Owner: agent
- Works on: TEST-SYS-007, SPEC-I2C-001
- Blocked by: none
Run Standard- and Fast-mode traffic with ideal pull-ups, using consecutive transactions and a repeated START. Measure the resolved bus intervals against the timing table and check that the chip never drives either line high.

TEST-SYS-007 passed all four cases. Standard mode ran at 97.9 kHz and Fast mode at 392.2 kHz. The tightest table margin was 13 clocks in Standard mode and 3 clocks in Fast mode, and the chip never drove either line high. The monitor rejects wrong-rate traffic and false stretch claims. The full cocotb regression passed all 19 tests. No production RTL changed.

### TASK-084 — Verify I2C transfers and ACK/NACK handling
- Status: done
- Owner: agent
- Works on: TEST-SYS-008, SPEC-I2C-002
- Blocked by: none
Run multibyte writes and reads, a repeated-START write-then-read, and two injected NACK trials at both rates. Check data, START/STOP order, read-byte ACKs and failure reporting.

TEST-SYS-008 passed all eight cases. Successful transfers returned the expected bytes, and both NACK trials stopped with a reported failure and no further byte. The full i2c_bus_timing case still passes, and the monitor rejects a wrong ACK pattern. No production RTL changed.

### TASK-085 — Verify I2C clock stretching
- Status: done
- Owner: agent
- Works on: TEST-SYS-009, SPEC-I2C-003
- Blocked by: none
Hold SCL at 1, 5 and 10 µs after the controller releases it, at both rates, and check that the transfer still completes. The infinite-hold timeout cases are separate, in TEST-SYS-015.

TEST-SYS-009 passed six combined write/read cases at both rates with 1, 5 and 10 µs holds. The transfer returned the expected bytes each time. No production RTL changed.

### TASK-086 — Verify the non-target benchmarks
- Status: done
- Owner: agent
- Works on: TEST-SYS-013, SPEC-PROG-003
- Blocked by: none
Load the WS2812, 1-Wire and RC5 programs through the SPI loader and check their pin traces with the independent fixtures, including the RC5 wrap case.

TEST-SYS-013 passed all three benchmarks. WS2812 decoded all 48 pulses, 1-Wire returned the full ROM, and RC5 reported both frames including the wrap run. No production RTL changed.

### TASK-087 — Verify the I2C stretch timeout
- Status: done
- Owner: agent
- Works on: TEST-SYS-015, SPEC-I2C-003, CHG-013
- Blocked by: none
Hold SCL indefinitely at the ninth and seventeenth clock at both rates and check the timeout report, line release, and concurrent SPI traffic.

TEST-SYS-015 passed all four cases. The timeout fired 59,982 cycles after the hold against a 60,000-cycle limit, and six SPI exchanges ran correctly. No production RTL changed.

### TASK-088 — Build the released toolchain
- Status: done
- Owner: agent
- Works with: SPEC-PROG-001, TEST-SYS-011, CHG-016
- Blocked by: none
Add the assembler, build command and example sources, then load every built image through the real loader.

`sw/asm.py` and `sw/build.py` build seven sources. Each assembles to the same words as the model assembler. TEST-SYS-011 passes. The encoding freeze is recorded as proposed CHG-016.

### TASK-089 — Verify the RP2350 driver model
- Status: done
- Owner: agent
- Works on: TEST-SYS-010, SPEC-HOST-001
- Blocked by: none
Model the documented host sequence, load every baseline image, and check partial loads, cold reload, deadlines and recovery.

TEST-SYS-010 passed both tests. Loads at 1 MHz and 500 kHz finished far inside 1 s, partial images were refused, the reload used the new image, and a reply-ready timeout aborted without replay. The stuck-READY recovery failure is injected at the driver input, not at the chip pins.

### TASK-090 — Verify the post-freeze PS/2 receiver
- Status: done
- Owner: agent
- Works on: TEST-SYS-012, SPEC-PROG-002
- Blocked by: none
Freeze revision 42e7f8c, author the PS/2 receiver with the released assembler, and check three frames against a stimulus model.

TEST-SYS-012 passed. The frozen revision is 42e7f8c; the PS/2 receiver decoded `1C 53 A6` with odd parity and drove neither line.

### TASK-091 — Run the 60 MHz hardening and record routed timing
- Status: done
- Owner: agent
- Works on: TEST-SYS-001, SPEC-PHY-001, EVAL-027
- Blocked by: none
Set the clock constraint to 16.667 ns and run the full hardening flow; record timing and area.

The run failed timing: setup −4.054 ns at the slow corner (1177 endpoints) and hold −0.0097 ns at the fast corner. DRC, LVS and antenna passed. Recorded in EVAL-027 and `reports/harden/20261124_0650`. TEST-SYS-001 is marked failing.

### TASK-092 — Pipeline the core execute stage
- Status: blocked
- Owner: agent
- Works on: BLK-CORE, SPEC-PHY-001, TEST-SYS-001, EVAL-028, EVAL-029, EVAL-030, CHG-019, EVAL-033
- Blocked by: Lingga's decision on the next timing trial
Evaluate a register cut if the execute path still needs it after the control-distribution decision. After any RTL change, rerun the unit and system suites, the reset proof, TEST-SYS-012 on a new frozen revision, and hardening.

Lingga chose a core pipeline on 2026-11-24 and directed work to continue on 2026-11-27. The pre-edit review (EVAL-029) found cross-block control failures a core-only stage cannot fix. Pause the RTL change pending Lingga's decision. Baseline: frozen RTL `1ad975f`, with TEST-SYS-001 failing at −4.786 ns.

TASK-097 is complete. The remaining reported paths pass through the wait-target comparisons before issue. Model a narrower scheduler change before reconsidering an execute pipeline.

### TASK-093 — Apply the encoding freeze
- Status: done
- Owner: agent
- Works on: CHG-016, TEST-SYS-011
- Blocked by: none
Recorded the approved instruction and host encoding tables without changing RTL, assembler behavior, or pin timing. TEST-SYS-011, TEST-UNIT-001, TEST-UNIT-002, TEST-UNIT-007, TEST-UNIT-008, TEST-INT-001, and TEST-INT-002 passed.

### TASK-094 — Reroute with physical enable and flush repair
- Status: done
- Owner: agent
- Works on: CHG-018, EVAL-029, EVAL-030, SPEC-PHY-001, TEST-SYS-001
- Blocked by: none
Try post-global-route design and timing repair from the EVAL-029 checkpoint. Compare all routed corners and the failing path groups without changing RTL, template files, or cycle behavior.

The isolated run `runs/chg018-postgrt.tH08eA` finished. Slow setup improved from −4.786 ns to −4.205 ns, but 1,164 endpoints still fail. The candidate was not adopted. EVAL-030 records the extracted timing and physical results.

### TASK-095 — Prototype local control for CHG-019
- Status: done
- Owner: agent
- Works on: CHG-019, EVAL-031, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012
- Blocked by: none
Build and check an isolated candidate without adding a cycle to run or flush control. Compare pin traces, reset evidence, synthesized control paths, and extracted timing before recommending adoption.

The candidate passed the selected functional checks and reset proof. Routed setup improved but still fails at −3.072 ns with 1,116 violating endpoints. No RTL merged.

### TASK-096 — Attribute the remaining deadline timing paths
- Status: done
- Owner: agent
- Works on: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER, SPEC-PHY-001, EVAL-031, EVAL-032
- Blocked by: none
Trace the worst shared-counter and drive-queue paths to the actual compare, issue, and write-enable logic. Identify a small candidate that preserves same-edge deadline, retry, and fault behavior. Report which paths it targets before proposing an RTL change.

884 reported failing paths traverse one drive deadline comparison. The lookahead model preserves the one-slot recurrence. No RTL changed.

### TASK-097 — Prototype drive deadline lookahead
- Status: done
- Owner: agent
- Works on: CHG-020, EVAL-032, EVAL-033, BLK-DRIVE, TEST-UNIT-003, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012
- Blocked by: none
Prototype the lookahead on the CHG-019 candidate. Check exact edges and reroute before recommending any merge.

`7a44efc` passed lint, the formal reset proof, and all 16 selected RTL tests. The top-level comparison found no pin mismatch with the frozen RTL. Routed slow-corner setup failed at −3.178 ns with 1,115 violating endpoints. EVAL-033 attributes the capped failing paths to the two core wait-target comparisons. No RTL merged.

### TASK-098 — Model next-cycle core wait predicates
- Status: done
- Owner: agent
- Works on: EVAL-033, EVAL-034, CHG-021, BLK-CORE, BLK-TIMER, BLK-DRIVE, SPEC-PHY-001
- Blocked by: none
Compare the current scheduler predicates with a one-cycle lookahead model. Check when a wait target first takes effect, same-edge retry, timer wrap, and pad release. Do not edit RTL or start hardening.

The arithmetic checks and all eight directed traces matched. CHG-021 proposes an isolated RTL trial. No RTL changed.

### TASK-099 — Prototype core wait lookahead
- Status: done
- Owner: agent
- Works on: CHG-021, EVAL-034, EVAL-035, BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012
- Blocked by: none
Check the scheduler cut on an isolated branch. Compare exact edges against frozen RTL and compare routed timing against CHG-019 and CHG-020. Do not merge.

Candidate `2cdabb7` passed lint, all 16 selected simulations, and the composed reset proof. All 11 contention scenarios matched the frozen pins. Magic DRC, Netgen LVS, and routing antenna checks passed. Full hardening failed on slow setup at −4.295 ns with 1,120 violating endpoints. The candidate was not adopted.

### TASK-100 — Recheck baseline sign-off prerequisites
- Status: done
- Owner: agent
- Works on: TEST-SYS-001, TEST-SYS-002, EVAL-030, SPEC-PHY-001
- Blocked by: none
Check the IHP 8×4 footprint using both dimensions. Rerun the composed reset proof on the frozen RTL separately from CHG-021.

The corrected footprint check accepts the measured baseline and two candidate footprints and rejects a rotated die or a mismatched tile count. TEST-SYS-001 still fails on setup. The frozen RTL passed both the composed proof (186 s) and the paired reset simulation. TEST-SYS-002 is passing for the frozen RTL.

### TASK-101 — Try post-global-route repair on CHG-019
- Status: done
- Owner: agent
- Works on: EVAL-036, CHG-019, TEST-SYS-001
- Blocked by: none
From the CHG-019 global-route checkpoint, run design and timing repair with a 0.20 ns setup margin. Compare extracted STA without changing production settings.

Worst slow setup improved to −2.372 ns, but 1,106 endpoints still violate setup. The worst path goes through the context 1 wait-target comparison. No candidate adopted.

### TASK-102 — Separate execute operands from retry arbitration
- Status: done
- Owner: agent
- Works on: CHG-022, EVAL-037, BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-SYS-001
- Blocked by: none
Candidate `3236099` passed lint, the focused simulations, and the composed reset proof. All 11 contention cases matched frozen pins. Worst setup improved to −2.232 ns with 842 violating endpoints. The fetch context now dominates the failing paths. No merge.

### TASK-103 — Combine physical repair and core wait lookahead
- Status: done
- Owner: agent
- Works on: EVAL-035, EVAL-036, EVAL-038, CHG-021, TEST-SYS-001
- Blocked by: none
Apply the EVAL-036 repair to CHG-021's own global-route checkpoint. Compare extracted setup, hold, and critical paths against both unrepaired CHG-021 and repaired CHG-019.

Worst slow setup improved to −3.361 ns with 1,106 violating endpoints, still behind repaired CHG-019 and standard CHG-022. No adoption.

### TASK-104 — Select request data before late retry qualification
- Status: done
- Owner: agent
- Works on: CHG-023, EVAL-039, BLK-CORE, TEST-INT-001, TEST-SYS-001
- Blocked by: none
Candidate `c32e04f` passed lint, the three focused simulations, and the composed reset proof. All 11 contention scenarios matched the frozen pins. Worst routed setup improved to −2.090 ns with 552 violating endpoints. The worst path now runs from an opcode bit to a wait-payload flop. Keep the candidate isolated.

### TASK-105 — Apply post-global-route repair to CHG-022
- Status: done
- Owner: agent
- Works on: CHG-022, EVAL-037, EVAL-040, TEST-SYS-001
- Blocked by: none
Apply the EVAL-036 repair to the CHG-022 checkpoint and compare extracted slack and failing paths.

Slow setup regressed to −2.506 ns with 844 violating endpoints. The worst path did not change. Keep standard CHG-022 as the reference.

### TASK-106 — Separate the execute read-bank selector
- Status: done
- Owner: agent
- Works on: CHG-024, EVAL-041, BLK-CORE, TEST-SYS-001, TEST-SYS-002
- Blocked by: none
Candidate `9cee7ed` passed lint, the focused simulations, and the composed reset proof. All 11 contention scenarios matched the frozen pins. The separate flop shortened the selector buffer chains, but worst slow setup regressed to −3.267 ns. The candidate was not adopted.

### TASK-107 — Test ABC buffer fanout on CHG-022
- Status: done
- Owner: agent
- Works on: EVAL-042, CHG-022, TEST-SYS-001
- Blocked by: none
Change only the ABC buffering limit in an isolated physical run. Compare routed setup, hold, electrical checks, and buffer depth with standard CHG-022.

ABC N32 shortened the synthesized selector tree but lengthened it after routing. Worst slow setup fell to −3.832 ns with 1,104 violating endpoints. Do not use this override.

### TASK-108 — Capture wait payload before stall qualification
- Status: done
- Owner: agent
- Works on: CHG-025, EVAL-043, BLK-CORE, TEST-SYS-001, TEST-SYS-002
- Blocked by: none
Candidate `ad992dc` passed lint, focused simulations, reset, and the core proof against CHG-023. Worst routed slow setup regressed to −3.885 ns with 671 violating endpoints. Do not adopt.

### TASK-109 — Add the timing immediate after the target base
- Status: done
- Owner: agent
- Works on: CHG-026, EVAL-044, BLK-CORE, TEST-SYS-001
- Blocked by: none
Candidate `2c308f8` passed lint, core equivalence against CHG-025, all three focused simulations, and the composed reset proof. Worst slow setup improved to −2.701 ns with 458 violating endpoints, but CHG-023 still has better worst slack.

### TASK-110 — Test target arithmetic without the wait-payload change
- Status: done
- Owner: agent
- Works on: CHG-027, EVAL-045, BLK-CORE, TEST-SYS-001
- Blocked by: none
Candidate `d37c56a` passed the focused checks. Routed slow setup reached −2.472 ns with 219 violating endpoints. Worst slack trailed CHG-023, but total negative slack improved. The new worst path ends at the instruction register.

### TASK-111 — Qualify fetch data after the read register
- Status: done
- Owner: agent
- Works on: CHG-028, EVAL-046, BLK-PROGRAM, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012
- Blocked by: none
The focused functional checks passed. Slow setup fell to −2.821 ns with 1,093 failing endpoints. In the capped report, every failure launches from `core.fetch_ctx`, and none reach the read register. Keep the trial isolated and return to CHG-023.

### TASK-112 — Shorten deadline arithmetic on CHG-023
- Status: done
- Owner: agent
- Works on: CHG-029, EVAL-047, BLK-CORE, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012
- Blocked by: none
The functional checks passed. Routed setup improved to −1.650 ns with 306 failing endpoints. CHG-029 is the best measured base by worst slack. The worst path now crosses the program-read mux.

### TASK-113 — Predecode the program read address
- Status: done
- Owner: agent
- Works on: CHG-030, EVAL-048, BLK-PROGRAM, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012
- Blocked by: none
Candidate `6c02296` passed lint, the standalone store proof, the composed reset proof, and all six focused simulations. Both detailed-route runs were stopped at Lingga's request. Neither produced extracted timing. Worktrees, logs, and outputs remain under `runs/`.

### TASK-114 — Repair routed setup on CHG-029
- Status: done
- Owner: agent
- Works on: CHG-029, EVAL-049, SPEC-PHY-001, TEST-SYS-001
- Blocked by: none
The trial finished routing and extracted STA. Slow setup violations fell from 306 to 265, but worst slack fell from −1.650 ns to −1.738 ns. Keep standard CHG-029. The production RTL, constraints, and flow configuration did not change.

### TASK-115 — Compare saved slow-corner timing checkpoints
- Status: done
- Owner: agent
- Works on: EVAL-047, EVAL-048, CHG-029, CHG-030, SPEC-PHY-001
- Blocked by: none
Compared standard CHG-029 and both CHG-030 placements at the same post-global-route stage. The 55% placement improved worst estimated setup slack by 0.174 ns but lost 0.846 ns on the targeted `host.enabled`-to-fetch path. The 60% placement regressed on both. No detailed routing started.

### TASK-116 — Size the CHG-029 fetch-select buffer chain
- Status: done
- Owner: agent
- Works on: CHG-029, EVAL-047, EVAL-050, SPEC-PHY-001, TEST-SYS-001
- Blocked by: none
Upsized seven buffers on an isolated post-CTS checkpoint and finished routing and extracted STA. The original path gained 0.510 ns, but another fetch bit became worst at −1.687 ns. Failing endpoints fell from 306 to 130. Standard CHG-029 remains the baseline by worst slack. CHG-030 stayed stopped.

### TASK-117 — Screen timing changes on extracted CHG-029 wires
- Status: done
- Owner: agent
- Works on: CHG-029, EVAL-050, EVAL-051, SPEC-PHY-001, TEST-SYS-001
- Blocked by: none
The screened 100-buffer variant routed cleanly. Fresh extracted STA at 16.6666 ns gave +0.138 ns worst setup and +0.102 ns worst hold with zero setup or hold violations across three corners. Electrical checks and full candidate sign-off remain open. No tracked RTL or constraints changed.

### TASK-118 — Verify the timing-passing CHG-029 candidate
- Status: done
- Owner: agent
- Works on: CHG-029, EVAL-051, EVAL-052, SPEC-PHY-001, TEST-SYS-001
- Blocked by: none
Check Magic DRC, Netgen LVS, electrical reports, and regression on the exact routed candidate. Lingga subsequently approved adoption for G6 verification only. Do not alter the layout or approve the gate.

The split candidate regression passed all 30 checks. Magic DRC, Netgen LVS, and the binary pad test for three startup seeds passed on the exact route. Canonical timing, reset proof and simulation, and the PS/2 rerun passed after adoption. TASK-119 records the canonical regression and G6 check. The four-state pad failure, electrical violations, and full final-netlist acceptance regression remain open.

### TASK-119 — Check G6 readiness after adoption
- Status: done
- Owner: agent
- Works on: CHG-029, TEST-INT-001, TEST-INT-002, TEST-UNIT-004, SPEC-PHY-001, TEST-SYS-001
- Blocked by: none
Check the canonical regression and run the G6 checker. The fresh Icarus run passed 28 checks. The two preserved Verilator runs account for the remaining checks on the identical RTL. The checker reports `MET` with zero errors and two existing warnings. Lingga's approval is still required.

### TASK-120 — Record G6 approval
- Status: done
- Owner: agent
- Works on: CHG-029, TEST-SYS-001
- Blocked by: none
Lingga approved G6 on the exact 100-buffer EVAL-051 candidate. Record the approval and tag the approved snapshot. G7 remains open.

## Stage G7: Sign-off and submission

### TASK-121 — Run the outstanding checks on the G6 netlist
- Status: doing
- Owner: agent
- Works on: EVAL-052, TEST-ACC-014, TEST-SYS-014
- Blocked by: none
Check the exact archived route and mapped netlist. Rerun the four-state pad test and extracted electrical checks. Exercise the required acceptance scenarios. Record failures and missing coverage separately from passes. Do not alter the layout or waive a check.

### TASK-122 — Close timing on the CHG-031 route
- Status: done
- Owner: agent
- Works on: CHG-031, EVAL-053, TEST-SYS-001, TEST-SYS-002, TEST-SYS-014, TEST-ACC-014
- Blocked by: none
Lingga approved an isolated repair of the CHG-031 route. Score setup and hold with the existing extracted wires. Legalize, reroute and measure with the new wires. Preserve the G6 layout. Check the electrical limits and rerun the pad and acceptance tests on any timing-passing candidate.

Both routes passed fresh extracted timing. The 89-buffer netlist also passed the four-state pad test and all acceptance cases. The relay route cleared slew and capacitance but still has 347 fanout violations per corner. A separate [clock fanout screen](evals/EVAL-053-capture-deadline-reset.md#clock-fanout-screen-before-routing) found zero clock violations before routing with explicit CTS cluster size eight. Extracted timing and electrical checks on a new clock tree remain open.

The isolated size-eight trial `cts8.BNAZHz` eliminated routed clock fanout violations but misses slow setup. `electrical.LloCtT` passed extracted timing, slew, clock fanout, routing DRC, and antenna. Eight different nets violate fanout and up to three violate capacitance. Lingga authorized continued repair. The fresh import preserved the fixed paths and guides before routing. The one-net routing test and a full reroute with diode headroom are separate trials.

The targeted reroute `electrical.m4WYEG` cleared all ten earlier fanout offenders and passed 60 MHz extraction at +0.307 ns slow setup and +0.090 ns fast hold. Routing DRC, antenna and critical disconnected pins are zero. Four new long nets exceed fanout and two buffers exceed capacitance by about 4 %. The current trial `cts8-longnet-headroom` splits 401 long loaded nets to give every branch structural headroom for antenna diodes.

Jumper-only repair leaves 29 antenna violations on the probe. Nominal margin gives the same ODB as default. Eight of the ten residual fanout violations appeared after global-route repair, during detailed routing. The physical-check wrapper verified the input layout and STA hashes and completed diagnostic stream-out. Final physical verification is still open.

Closed on `electrical.cNW8TR`, archived as `runs/adopted/chg031-final`. Extracted timing passes at all three corners with zero capacitance and zero slew violations. Three fanout items are accepted in [DEC-006](04_decisions/DEC-006-accepted-fanout.md). Stream-out, Magic DRC, illegal overlap, Netgen LVS, the four-state pad test and the acceptance replay all pass on the hash-verified views. Six targeted repair passes showed that further splitting only moves the protection cells.

### TASK-123 — Write the submission write-up
- Status: done
- Owner: agent
- Works on: REQ-DEL-002, REQ-DEL-003, REQ-DEL-004, REQ-RULE-008
- Blocked by: none
Write the submission write-up from the design records. Lingga asked for LaTeX, not Markdown, plain technical English, no AI-slop prose, and diagrams that explain the design.

The source is [`writeup/protoemu-writeup.tex`](../writeup/protoemu-writeup.tex), built by [`writeup/build.sh`](../writeup/build.sh) inside a Debian container. The built PDF is committed. [`WRITEUP.md`](../WRITEUP.md) at the repository root points to it, because the trace checker requires that file for G7.

The document covers the problem, the architecture with a block diagram, the timed-I/O model with a time line, the instruction set, the design process, the silicon figures, the two hard parts of the physical work, AI use, limits, reproducibility and pin use. It names the accepted fanout deviation in DEC-006. It does not close G7 on its own: the acceptance tests and the remaining Must requirements are still open.

### TASK-124 — Revise the submission write-up and add a layout snapshot
- Status: done
- Owner: agent
- Works on: REQ-DEL-002, REQ-DEL-003, REQ-DEL-004, REQ-RULE-008
- Blocked by: none
Rewrite the report in first person, covering the requirements, models, architecture decision, RTL verification and physical checks in order. Replace the draft UART example with the schedule used by the checked-in program. Include a KLayout render of the accepted CHG-031 GDS, verified against the stream-out hash. No RTL or sign-off status changes.

### TASK-125 — Show the V-model and document RP2350 loading
- Status: done
- Owner: agent
- Works on: REQ-DEL-002, REQ-DEL-003, SPEC-HOST-001
- Blocked by: none
Add the author's full name, show how the project pairs design stages with test levels, and walk through assembling and loading the UART example from the RP2350. Check the instructions against the assembler output, the implemented loader and the gate-level test sequence.

### TASK-126 — Probe low-speed USB on frozen RTL
- Status: done
- Owner: agent
- Works on: EVAL-054, TEST-SYS-016, REQ-PROTO-006
- Blocked by: none
Measure whether a loaded program can respond to one digital low-speed USB SETUP transaction without an RTL change. Do not change the tapeout layout or acceptance status.

The 58-word image returned a correct ACK after 162 cycles at nominal speed. A fixed sampling schedule failed at both ±1% period offsets. No RTL changes.

### TASK-127 — Put the numbered project records in order
- Status: done
- Owner: agent
- Works on: REQ-GOAL-002
- Blocked by: none
Done when: journal entries are numbered in chronological order, tasks and tests are listed in ID order within their series, and all existing IDs, statuses and evidence remain unchanged.

### TASK-128 — Make the Tiny Tapeout entry points project-specific
- Status: done
- Owner: agent
- Works on: REQ-DEL-001, REQ-DEL-002
- Blocked by: none
Done when: the root README links the standard template paths, the datasheet describes the chip and a reproducible test, and readers can find the numbered design records without moving or renumbering them.

### TASK-129 — Match the Tiny Tapeout docs PDK to the GDS PDK
- Status: done
- Owner: agent
- Works on: REQ-DEL-002
- Blocked by: none
Done when: the docs workflow passes the same IHP PDK as the GDS workflow and the Tiny Tapeout datasheet builds and is checked locally.

### TASK-130 — Verify the archived G7 candidate and run precheck
- Status: done
- Owner: agent
- Works on: TEST-ACC-002, TEST-ACC-003, TEST-ACC-005, TEST-ACC-010, TEST-ACC-014, CHG-031
- Blocked by: none
Done when: the GDS and netlist match the archived evidence, the source revision is identified, and the Tiny Tapeout precheck result for that artifact is recorded. Do not change the layout or promote it to the release branch.

The [candidate report](../reports/precheck/20261205_chg031/README.md) records the hashes and all 10 passing prechecks. The release commit has not been chosen.

### TASK-131 — Bring the verified capture reset onto main
- Status: done
- Owner: agent
- Works on: CHG-031, BLK-CAPTURE, TEST-ACC-005
- Blocked by: none
Done when: `main` matches the prechecked candidate's RTL and build metadata, the affected checks are reviewed against fresh RTL runs or matching archived artifacts, and the G6 tag and archived layout are unchanged.

`main` matches `7dd55ca` in `src/` and `info.yaml`. Lint, nine focused RTL tests and the routed timing evidence check passed. The archived views and G6 tag are unchanged. `TEST-ACC-005` remains planned for the submission build.

### TASK-132 — Prepare and compare the submission build from main
- Status: done
- Owner: agent
- Works on: TEST-ACC-005, TEST-ACC-010, TEST-ACC-014
- Blocked by: none
Done when: the build is pinned to the selected `main` revision, its GDS and netlist are compared with the prechecked archive, and any different GDS is checked separately. Preserve a local bundle of the verified archive without publishing it.

The [comparison report](../reports/submission/20261207_chg031/README.md) records the checked archive bundle and separate clean-build results. The clean GDS passed precheck but failed setup timing and was not adopted.

### TASK-133 — Replay the final CHG-031 physical repair locally
- Status: done
- Owner: agent
- Works on: EVAL-053, CHG-031, TEST-ACC-005, TEST-ACC-014
- Blocked by: none
Done when: a local script checks the saved input checkpoint and tool version, applies the five recorded load splits before routing, streams out the resulting GDS, and records what matches the accepted archive. Do not change GitHub Actions or overwrite the archive.

The [replay report](../reports/harden/20261207_chg031_replay/README.md) records matching timing, layout and netlists. Only date fields differ in the SPEF and GDS. The command still requires the saved pre-route checkpoint.

### TASK-134 — Rebuild the repaired CHG-031 layout from source
- Status: done
- Owner: agent
- Works on: EVAL-053, TEST-ACC-005, TEST-ACC-010
- Blocked by: none
Done when: a local build from the checked `main` source and pinned tools reproduces the original placement and clock-tree views, applies the recorded repairs, and verifies the resulting routed outputs. Stop and record the first mismatch. Do not change GitHub Actions or any accepted layout.

The [rebuild report](../reports/harden/20261207_chg031_rebuild/README.md) records the matching checkpoints, timing, and layout records. The prechecked archive remains the submission candidate.

### TASK-135 — Build the repaired CHG-031 GDS in GitHub Actions
- Status: done
- Owner: agent
- Works on: TEST-ACC-005, TEST-ACC-010, TEST-ACC-014, EVAL-053
- Blocked by: none
Done when: the GDS workflow builds the repaired layout from source, fails on any checkpoint mismatch, packages a Tiny Tapeout artifact, and lets precheck and the gate-level acceptance suite run on that exact artifact. Do not push, tag or submit.

The [CI report](../reports/harden/20261207_chg031_ci/README.md) records the rehearsal artifact and its passing precheck. `TEST-ACC-005` passed; the workflow itself has not run on GitHub.

### TASK-136 — Record the remaining documentation acceptance evidence
- Status: done
- Owner: agent
- Works on: TEST-ACC-001, TEST-ACC-006, TEST-ACC-010, TEST-ACC-011, TEST-ACC-012, TEST-ACC-015, REQ-RULE-001, REQ-RULE-009, REQ-DEL-001, REQ-DEL-002, REQ-DEL-003
- Blocked by: none
Done when: each check that can be evidenced from the repository is recorded against its criteria, and the checks that need a board, a push, or Lingga's review stay planned with the missing step named. Do not pass a check from assumption.

`TEST-ACC-001`, `TEST-ACC-011`, `TEST-ACC-012` and `TEST-ACC-015` passed. The write-up's process name and precheck statement were corrected and the PDF rebuilt. `TEST-ACC-006` and `TEST-ACC-010` stay planned pending a push and a workflow run.

### TASK-137 — Push the repository and start the CI checks
- Status: done
- Owner: agent
- Works on: TEST-ACC-006, TEST-ACC-010
- Blocked by: none
Done when: the reviewed commits are on `origin/main`, the workflows start, and the public repository serves the design files. Do not force-push or delete tags.

`main` was pushed at `f732d76`. Anonymous clone and the docs workflow passed. The GDS job failed immediately in its build step; the fix and re-run are tracked in TASK-138.

### TASK-138 — Add the concurrent UART/SPI acceptance test
- Status: done
- Owner: agent
- Works on: TEST-ACC-008, REQ-PROTO-004
- Blocked by: none
Done when: a dedicated cocotb test runs UART receive and two SPI exchanges concurrently on one image and checks data, timing and overlap.

`test_concurrent_uart_spi` passed: three UART bytes and two 16-bit SPI exchanges, minimum SPI margin 1 clock. `TEST-ACC-008` is passing.

### TASK-139 — Fix the GDS job's immediate build failure
- Status: doing
- Owner: agent
- Works on: TEST-ACC-005, TEST-ACC-010
- Blocked by: none
Done when: the build step gets past its preflight in CI, or the failing line is identified from a recorded log. Do not weaken a check to make the job green.
