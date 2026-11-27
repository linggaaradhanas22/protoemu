#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."

reference=$(realpath "${1:?pass the standard CHG-022 run directory}")
cmp design/evals/EVAL-037/candidate-metrics.json "$reference/final/metrics.json"
strategy="$reference/06-yosys-synthesis/DELAY_4.abc"
grep -qx 'buffer -c -N 10' "$strategy"
script=$(mktemp)
trap 'rm -f -- "$script"' EXIT
sed 's/^buffer -c -N 10$/buffer -c -N 32/' "$strategy" > "$script"
bash design/evals/EVAL-031/harden.sh 3236099 chg022 --sta-only "$script"
