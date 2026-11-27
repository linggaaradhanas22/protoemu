# CHG-016 — Freeze the instruction and host command encodings
- Status: done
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

Lingga approved the encoding freeze on 2026-11-27. The freeze covers the
instruction word and the host command and reply status bytes. It does not
freeze the STOP body, fault cause codes, or host timeout values.

TASK-093 applied the freeze in the documentation only. A clean toolchain
build produced eight images and TEST-SYS-011 ran the four baseline images
through the normal loader. The affected core, program store, loader, payload,
and integration tests passed without a source change.
