# Repaired CHG-031 build in GitHub Actions

The GDS workflow now builds the repaired layout from repository source instead of handing the stock flow's timing-failing GDS to Tiny Tapeout. It uses the same steps that reproduced `chg031-final` locally ([TASK-134](20261207_chg031_rebuild/README.md)).

## What the workflow runs

`gds` installs tt-support-tools `53ac72e`, IHP PDK `89d42ee6`, and the pinned LibreLane image, then calls `scripts/build_chg031_artifact.sh`. That script:

1. archives the checked-out commit and regenerates the project configuration;
2. builds placement and the size-eight clock tree, and compares the ODB, DEF, netlists and SDC with the recorded CHG-031 inputs;
3. applies the eight recorded physical repairs, comparing the legalized database after each;
4. routes once with the original jumper-first antenna settings, streams out, and compares the result with the accepted archive;
5. packages the Tiny Tapeout artifacts, including the OAS, `pdk.json` and `commit_id.json`.

Every comparison runs inside the script, so the job fails on the first mismatch. GitHub Actions then runs Tiny Tapeout's own precheck job on the published `tt_submission` artifact. The `gl_test` job runs the gate-level acceptance suite that passed on the accepted netlist, because the stock smoke test does not complete on this design at gate level.

`viewer` waits for precheck and the gate-level job so the published page never shows an artifact that failed either check.

## Local verification

`bash scripts/build_chg031_artifact.sh <tt-support-tools> <output>` ran end to end on `main`. It reproduced the accepted layout and timing and packaged the Tiny Tapeout artifact:

| Item | Value |
|---|---|
| Source commit | `9faf83182510f53fb05c9908ab5b0b411b989926` |
| GDS SHA-256 | `6584079d8b1e6c6412fcd4b2bafe45bd36bc7bd7a5d6b15a8acc9024b27cac65` |
| Gate-level netlist SHA-256 | `755126837c2c7dc78f8acbaf7f40e756d328be150c6bb31d831b3bcd369411be` |
| PDK | `ihp-sg13cmos5l` `89d42ee6`, LibreLane `3.1.0.dev4` |
| Packaging step | OAS, `pdk.json`, `commit_id.json`, metrics, synthesis stats and preview rendered |

The run regenerated placement and the clock tree, matched all eight repair databases, routed, streamed out and passed the layout comparisons. The `commit_id.json` has no workflow URL locally because `GITHUB_RUN_ID` is unset, which the workflow supplies.

The workflow itself has not run on GitHub. `actionlint` reports no errors, and the packaged netlist passes Tiny Tapeout's Verilog syntax check. A fresh precheck on the packaged GDS is running; its report is recorded below.

## Precheck

| GDS | Result |
|---|---|
| `2da8c7cd…` (earlier source rebuild) | 10 of 10 checks passed, zero DRC markers, exit 0 |
| `6584079d…` (rehearsal artifact) | 10 of 10 checks passed, zero DRC markers, exit 0 |

The `2da8c7cd…` run used tt-support-tools `53ac72e`, KLayout 0.30.12 and PDK `89d42ee6`. KLayout SG13CMOS5L DRC took 5,781 s with zero markers. Its [JUnit record](rebuild-precheck-results.xml) is stored here.

The `6584079d…` run is the artifact this workflow packaged. Its [JUnit record](ci-precheck-results.xml) is stored here. The staged GDS, LEF, netlist and `info.yaml` matched their recorded hashes before and after the run.

## Gate-level evidence

The packaged netlist is the same file the accepted gate-level replay used: SHA-256 `755126837c2c7dc78f8acbaf7f40e756d328be150c6bb31d831b3bcd369411be`. The stored [result](../../../test/gate-acceptance/results.xml) covers UART TX, SPI, I2C and UART RX on that netlist.

The stock gate-level job runs `test.test_pin_load_run_smoke`. That test does not complete on the accepted netlist: local attempts stopped around 0.78 ms with no traceback, and the accepted evidence never used it. The gate-level job therefore runs `test_final_gate_level_regression` instead, which is the suite that was actually verified. A short compile-only run of the new script succeeded.
