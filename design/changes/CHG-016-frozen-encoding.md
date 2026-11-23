# CHG-016 — Freeze the instruction and host command encodings
- Status: proposed
- Size: medium
- Affects: BLK-CORE, BLK-HOST, BLK-PROGRAM, design/05_microarch/isa-draft.md, TEST-SYS-011

## Reason

The ISA map and host command values have been provisional since DEC-002, DEC-004 and
the G4 block records. The assembler and the RTL decoder now exist and agree
on every instruction used by the released examples, so the numbers can be frozen.

## Proposed change

Record the opcode table in `sw/README.md` as the frozen instruction encoding, and
freeze the host command and status values `BEGIN`..`WRITEN` (1-9) and
`OK`..`EMPTY` (0-5) as the loader contract. No RTL, pin or timing change.

Evidence: `sw/asm.py` assembles the seven released examples to the same words
as the model assembler used by the G4 evaluations. TEST-SYS-011 loads those
images through the real loader.

## Impact and approval

Lingga approved building the toolchain on 2026-11-24. This record asks for the
encoding freeze itself. Until it is approved, the block records keep their
provisional wording.
