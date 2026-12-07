# CHG-031 rebuild from source

This trial starts with Git-tracked RTL and `info.yaml`, not a saved OpenROAD database. It uses the recorded LibreLane image and IHP PDK. Both scripts stop if any checked checkpoint differs. There are no changes to GitHub Actions or the prechecked archive.

```sh
TT_VENV="$PWD/runs/task129-datasheet/venv" \
  bash scripts/bootstrap_chg031.sh HEAD runs/task129-datasheet/tt
bash scripts/rebuild_chg031_repairs.sh "$BOOTSTRAP_RUN"
```

`BOOTSTRAP_RUN` is the directory printed by the first command. The Python environment must contain the dependencies of tt-support-tools `53ac72e`. The bootstrap verifies the generated config and 8×4 floorplan, then tests whether detailed placement and the size-eight clock tree match the historical CHG-031 inputs.

The repair script applies eight recorded edits and verifies the legalized database after each. Each historical edit read a pre-route database, not the previous routed output. The jumper-first exploration also had the same pre-route database as its input. The new script therefore skips the intermediate reroutes and routes only the final edited database with jumpers enabled. It compares the final layout, netlists, parasitics and GDS against the accepted archive. The archive is used only for verification.

## Result

The source rebuild passed on `main` commit `2591a786e5c4bb766fa4a40f2bde97262a7d817c`:

| Check | Result |
|---|---|
| Detailed placement and size-eight CTS | ODB, DEF, both netlists and SDC match byte for byte |
| Eight physical repair stages | Each intermediate ODB matches its recorded SHA-256 |
| Final routing and stream-out | Both exited 0; DEF, ODB, both netlists and LEF match byte for byte |
| SPEF and GDS | Only the SPEF `*DATE` and GDS library and structure timestamps differ |
| Extracted timing | All three corners match: worst setup +0.164674 ns, worst hold +0.100439 ns |
| Electrical and routing metrics | No setup, hold, capacitance, slew, routing DRC or antenna violations. Three fanout items match the archive covered by DEC-006. |

Local logs: `runs/task134/bootstrap.log` and `runs/task134/repairs.log`. The run directories were `source-cts.cA8Zl4`, `source-cts.cA8Zl4/repair.mYBeHc` and `stream.ik24xA`. Rebuilt GDS SHA-256: `2da8c7cd52ed5f026e84fc8a54daede1c506f74f5ee9eefc22e71d08f10e838f`.

The source rebuild reproduces the repaired geometry and the tested netlist without reading a saved database as build input. The [existing precheck report](../../precheck/20261205_chg031/README.md) is still for the original `6ba49bc6…` archive. No new precheck was run on the rebuilt file. Do not switch the submission artifact or workflow without recording which file will be delivered and verifying it.
