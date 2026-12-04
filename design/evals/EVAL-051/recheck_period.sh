#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

reference=$(realpath "${1:?pass the standard CHG-029 run directory}")
routed=$(realpath "${2:?pass the EVAL-051 routed run directory}")
design=$(cd "$reference/../.." && pwd)
pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$reference/resolved.json")
steps=("$routed"/[0-9]*-openroad-stapostpnr)
test "${#steps[@]}" -eq 1 && test -f "${steps[0]}/state_in.json"
test -f "$routed/final/metrics.json"
output=$(mktemp -d "$(dirname "$routed")/period.XXXXXX")
container="protoemu-${output##*.}-period"
echo "Period recheck: $output"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
timeout --kill-after=15s 3m docker run --rm --name "$container" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$design:$design:ro" --volume "$pdk_root:$pdk_root:ro" \
    --volume "$routed:$routed:ro" --volume "$output:$output" --workdir "$output" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag chg029-period --force-run-dir "$output" \
    --only OpenROAD.STAPostPNR --with-initial-state "${steps[0]}/state_in.json" \
    -c CLOCK_PERIOD=16.6666 "$design/src/config_merged.json" > "$output/console.log" 2>&1

python3 - "$output" <<'PY'
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import json
import re
import sys

out = Path(sys.argv[1])
metrics = json.loads((out / 'final/metrics.json').read_text())
corners = sorted(k.split(':', 1)[1] for k in metrics if k.startswith('timing__setup__ws__corner:'))
for corner in corners:
    (report,) = out.glob(f'*-openroad-stapostpnr/{corner}/clock.rpt')
    (period,) = re.findall(r'^Period: (\S+)$', report.read_text(), re.M)
    assert Fraction(Decimal(period)) <= Fraction(50, 3), (corner, period)
    setup, hold = (metrics[f'timing__{kind}__ws__corner:{corner}'] for kind in ('setup', 'hold'))
    print(f'{corner}: period {period} ns, setup {setup:+.6f} ns, hold {hold:+.6f} ns')
PY
