# G7 candidate: `chg031-final`

This is the archived `electrical.cNW8TR` route from [EVAL-053](../../../design/evals/EVAL-053-capture-deadline-reset.md#accepted-layout-and-verification). Its RTL is `7dd55ca6fe51498eabaf8132c7c27b5e7ae410a1` on `experiment/chg031`. The reviewed `main` revision `794337c` differs in `src/timed_capture.v`: it does not contain the CHG-031 deadline reset. Do not use a build of that `main` revision as evidence for this candidate.

TASK-131 applied the same reset to `main` and verified that `src/` and `info.yaml` match `7dd55ca` byte for byte. The recorded precheck still applies only to the archived GDS below, not to a new build from `main`.

| Artifact | SHA-256 |
|---|---|
| GDS | `6ba49bc6084eb53cb0117c9b2bebaeac49378de5aa9bddae532ed3b73419b8b1` |
| LEF from the same stream-out | `5ed6eedba27e4b01690029c5386ce0d8351981fc078fe32ede0cfb19c2392b2d` |
| Logical netlist | `755126837c2c7dc78f8acbaf7f40e756d328be150c6bb31d831b3bcd369411be` |
| Powered netlist | `7c080b0ae36e78029330272a0ed8641b3775411de40241c538ea63877f25fc1a` |
| `info.yaml` from candidate RTL revision | `793d4c6513e94f199a3690fd1df2edb5c8c547160d843887fe3467eef4e24297` |

All five archived routed views matched the [layout manifest](../../../design/evals/EVAL-053/chg031-final-layout.sha256). The stream-out's DEF and logical netlist are byte-identical to the archived copies. The logical netlist hash also matches the [gate-level replay input](../../../test/gate-acceptance/inputs.sha256), whose [JUnit record](../../../test/gate-acceptance/results.xml) has one passing test with no skip or failure.

The staged GDS, LEF, powered netlist and metadata are local under `runs/task130-precheck/artifact/`. These files are not a new hardening run or a published submission artifact.

## Template interface

`TEST-ACC-003` passed. Compared the candidate and `main` RTL against `src/project.v` at the initial template commit `e740481`: the five 8-bit buses and the three scalar inputs `ena`, `clk`, and `rst_n` match in name, direction and width. The pad adapter, `info.yaml`, and the datasheet agree on the dedicated loader and eight programmable pads. There are no analog ports or metadata entries.

## Precheck

Tiny Tapeout precheck passed on 2026-12-05, with exit status 0 and all 10 checks passing. KLayout SG13CMOS5L DRC took 3,805 s and reported zero markers. See the [JUnit results](results.xml). The staged inputs matched their recorded hashes again after the run.

Ran tt-support-tools `53ac72e`, using the precheck action's IHP PDK revision `e73adb4045731ddec21634146d536380057f6a26`. KLayout 0.30.12 was supplied by `ghcr.io/librelane/librelane:3.1.0.dev4`. This was a local run, not GitHub Actions. From the tool's `precheck/` directory, with `PDK_ROOT` set to the pinned PDK root and `PDK=ihp-sg13cmos5l`:

```sh
python -u precheck.py --gds "$GDS" --tech "$PDK"
```

`$GDS` is the absolute path to the staged GDS, with its matching LEF, powered netlist and `info.yaml` in the same directory. The full log and DRC report are local under `runs/task130-precheck/`.

`TEST-ACC-002` passed on this GDS. The assigned `8x4` slot (`tt_block_8x4_pgvdd.def`) matches the GDS boundary: 1,724.16 × 710.64 µm. There are no SRAM macros in the design. `TEST-ACC-005` remains planned: the precheck is complete for this archived artifact, but a build from the chosen submission commit is still required. No release has been published.
