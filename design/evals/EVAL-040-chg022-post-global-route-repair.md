# EVAL-040 — Repair timing after global route on CHG-022
- Status: running
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Compares: Standard CHG-022 `3236099` versus CHG-022 with EVAL-036 physical repair
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA only

CHG-022 has the best measured worst setup slack at the start of this trial. Apply the EVAL-036 repair from its own global-route checkpoint. Keep RTL and timing constraints unchanged.

```sh
bash design/evals/EVAL-036/post_grt.sh "$HOME/protoemu-chg022.hO3jhO/runs/chg022"
```

Compare all corners and trace the remaining paths from `core.fetch_ctx`. A clean timing result would still need the remaining physical checks and sign-off review.
