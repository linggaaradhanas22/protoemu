# Local replay of the final CHG-031 repair

This replay starts at `electrical.d2Tzy3`, the saved pre-route checkpoint before the five final load splits in [EVAL-053](../../../design/evals/EVAL-053-capture-deadline-reset.md#second-targeted-fix). That checkpoint already includes the earlier timing and electrical repairs. This is not a build from Verilog alone.

From the repository root in WSL, with the original CHG-031 checkpoints and pinned LibreLane image available:

```sh
bash scripts/replay_chg031.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
```

The script checks the current RTL and build metadata against `7dd55ca`, the input ODB and state files against recorded SHA-256 values, and the installed Docker image against its recorded ID. It applies [the five recorded splits](../../../design/evals/EVAL-053/cts8-final-fix2.splits), reroutes with the original jumper-first and antenna repair settings, extracts timing at the original 16.6666 ns clock target, and streams out to a new directory. Its logs and output hashes go under `runs/replay-chg031/`. The checked source checkpoints and verified archive are not overwritten.

## Replay result

`electrical.itWHfz` and `stream.bv7c4V` both exited 0. The verification log is `runs/replay-chg031/run.Q18Tbt/verification.log`.

| View or check | Result against `chg031-final` |
|---|---|
| DEF, ODB, logical netlist, powered netlist, LEF | Byte-for-byte match |
| SPEF | Only the `*DATE` header differs |
| GDS | Only the `BGNLIB` and `BGNSTR` timestamps differ |
| Worst setup and hold slack | Identical: +0.164674 ns and +0.100439 ns |
| Setup, hold, slew, capacitance, route DRC, antenna violations | Identical: zero |
| Fanout violations | Identical: three, covered on the accepted archive by DEC-006 |

Replay GDS SHA-256: `5ffc255f628f1fc544ba43227199b110d265ad849afbb28b36d5943b8bbc7bd7`. The comparison checks all GDS records and ignores only the timestamp payloads. The original `6ba49bc6…` GDS stays in the [prechecked bundle](../../submission/20261207_chg031/README.md); no new precheck was claimed for the replay hash. The archive and GitHub Actions are unchanged.

The replay command now runs the same comparisons automatically and fails on a substantive mismatch. To recheck existing outputs without rerouting:

```sh
source scripts/env.sh
bash scripts/replay_chg031.sh --verify \
  "$BUILD_DIR/chg031/electrical.itWHfz/run/final" \
  "$BUILD_DIR/chg031/stream.bv7c4V/final"
```

The finishing repair is reproducible from the saved checkpoint. A build started from `main` alone still needs to reconstruct or explicitly obtain that checkpoint before applying these five splits.
