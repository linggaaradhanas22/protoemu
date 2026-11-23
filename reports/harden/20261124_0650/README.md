# Hardening run 2026-11-24 06:50

First full-chip run of the prototype on the 8×4 template with a 60 MHz
(`CLOCK_PERIOD` 16.667 ns) constraint. Source commit `d16b941`.

```sh
bash scripts/harden.sh
```

Result: **timing failed**. DRC, LVS and antenna passed; the flow stopped on
setup and hold violations. See `metrics.json`, `warnings.txt` and
[EVAL-027](../../../design/evals/EVAL-027-routed-timing.md).

| Corner | Setup WNS (ns) | Hold WNS (ns) |
|---|---:|---:|
| nom_fast_1p32V_m40C | +6.119 | −0.0097 |
| nom_typ_1p20V_25C | +2.396 | +0.112 |
| nom_slow_1p08V_125C | −4.054 | +0.325 |

1177 setup endpoints fail at the slow corner; one hold endpoint fails at the
fast corner. 42,458 standard cells, 56.8% utilization, die 1724 × 711 µm.

`pnl/` (power, noise) and the final GDS are present in `$BUILD_DIR/runs`.
