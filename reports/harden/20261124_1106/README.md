# Hardening run 2026-11-24 11:06

Asynchronous reset with `rst_n` removed from the combinational enables
(CHG-017). Source commit `d16b941` plus the CHG-017 commits.

Result: **timing failed on setup only**. DRC, LVS and antenna passed.

| Corner | Setup WNS (ns) | Hold WNS (ns) |
|---|---:|---:|
| nom_fast_1p32V_m40C | +7.673 | +0.105 |
| nom_typ_1p20V_25C | +3.052 | +0.284 |
| nom_slow_1p08V_125C | −4.786 | +0.603 |

1167 setup endpoints fail at the slow corner, none at the other corners.
Worst path is register to register; 996 further reports are reset recovery.
See [EVAL-028](../../../design/evals/EVAL-028-async-reset-timing.md).
