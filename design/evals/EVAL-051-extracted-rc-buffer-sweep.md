# EVAL-051 — Screen buffer sizing with extracted wire parasitics
- Status: running
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-PROGRAM
- Compares: Standard CHG-029 `c4779f4` versus candidate buffer swaps
- Model: OpenROAD and IHP Liberty with fixed routed SPEF for screening; reroute and re-extract for measured timing

Global-route estimates missed the failing paths. Instead, reload the real extracted parasitics and check that the unmodified database reproduces routed slack. Rank data-path buffers across all reported failing paths by delay and deficit, rather than following one endpoint. Score each combination on whole-design setup and hold without moving or rewiring cells. This screen ignores the physical consequences of changing cell size; only a legalized, freshly routed result can establish improvement.

```sh
bash design/evals/EVAL-051/screen.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029/55-openroad-stapostpnr"
```

The fixed-RC screen reproduced standard CHG-029's extracted slow setup, hold, and setup TNS to six decimal places. Restoring the original cells recovered the baseline after each variant. Screening the two launch families separately left at least 0.916 ns of failing setup slack. Combining them was more effective. The highest slow setup slack in the failing-path sweep was +0.162341 ns, with zero setup TNS and +0.595359 ns hold. Its 100 changes are recorded in [the swap list](EVAL-051/standard-top120-buf4.swaps). The [slow](EVAL-051/standard-slow-screen.txt) and [fast](EVAL-051/standard-fast-screen.txt) screen logs list setup slack, setup TNS, and hold slack in ns. Fast hold remained +0.087519 ns with the old wires.

```sh
BUFFER_SWAPS="$PWD/design/evals/EVAL-051/standard-top120-buf4.swaps" \
  bash design/evals/EVAL-050/resize_fetch.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
```

The physical trial is at `$BUILD_DIR/chg029/fetch-resize.Pl3oz4/`. It starts with the original post-CTS checkpoint, not the routed database used for screening. It legalizes the changed cells and repeats the unchanged routing settings. Do not use the fixed-wire results as timing sign-off.

A second screen included near-critical paths with up to +0.8 ns of baseline slack. Its best fixed-wire result was +0.218451 ns, only 0.056 ns better than the variant already selected for routing. See the [near-critical screen](EVAL-051/near-critical-slow-screen.txt). Wait for a fresh extraction before choosing another swap list.
