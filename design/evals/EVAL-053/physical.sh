#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

mode=${1:?pass stream, magic-drc, or netgen-lvs}
run=$(realpath "${2:?pass the completed CHG-031 route run}")
base=$(realpath "${3:?pass the CHG-031 configuration trial directory}")
manifest=$(realpath "${4:?pass the candidate layout SHA-256 manifest}")
root=$(realpath "$BUILD_DIR/chg031")
case "$run:$base" in "$root/"*:"$root/"*) ;; *) echo 'Expected isolated CHG-031 inputs' >&2; exit 2 ;; esac
[[ $(<"$run/../exit-status") == 0 ]]
steps=("$run"/*-openroad-stapostpnr/state_out.json)
[[ ${#steps[@]} -eq 1 && -s ${steps[0]} ]]
sta=${steps[0]}
config="$base/src/config_merged.json"
pdk_root=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$run/resolved.json")
(cd "$run/final" && sha256sum -c "$manifest")

case "$mode" in
    stream)
        checkpoint=$sta
        range=(--from Magic.StreamOut --to Odb.CheckDesignAntennaProperties)
        limit=40m
        ;;
    magic-drc|netgen-lvs)
        checkpoint=$(realpath "${5:?pass the completed stream-out state_out.json}")
        case "$checkpoint" in
            "$root"/stream.*/*-odb-checkdesignantennaproperties/state_out.json) ;;
            *) echo 'Expected a CHG-031 stream-out checkpoint' >&2; exit 2 ;;
        esac
        [[ $(<"$(dirname "$(dirname "$checkpoint")")/exit-status") == 0 ]]
        if [[ $mode == magic-drc ]]; then
            range=(--from Magic.DRC --to Checker.MagicDRC)
            limit=120m
        else
            range=(--from Magic.SpiceExtraction --to Checker.LVS)
            limit=90m
        fi
        ;;
    *) echo "Unknown physical mode: $mode" >&2; exit 2 ;;
esac

trial=$(mktemp -d "$root/$mode.XXXXXX")
echo "CHG-031 $mode: $trial"
cp -- "$manifest" "$trial/layout.sha256"
python3 - "$run/final" "$sta" "$checkpoint" "$mode" <<'PY' > "$trial/inputs.sha256"
import hashlib
import json
from pathlib import Path
import sys

final, sta_path, checkpoint_path = map(Path, sys.argv[1:4])
sta, checkpoint = (json.loads(p.read_text()) for p in (sta_path, checkpoint_path))

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

for view in ('def', 'odb', 'nl', 'pnl', 'spef'):
    saved = sta[view]
    if checkpoint[view] != saved:
        raise SystemExit(f'Checkpoint differs from post-route STA: {view}')
    path = Path(saved['nom_*'] if view == 'spef' else saved)
    folder = final / view / 'nom' if view == 'spef' else final / view
    sha = digest(path)
    if sha != digest(folder / path.name):
        raise SystemExit(f'Checkpoint view differs from archived route: {path}')
    print(f'{sha}  {path}')
if sys.argv[4] != 'stream':
    gds = Path(checkpoint['gds'])
    print(f'{digest(gds)}  {gds}')
PY
sha256sum "$config" "$sta" >> "$trial/inputs.sha256"
if [[ $checkpoint != "$sta" ]]; then sha256sum "$checkpoint" >> "$trial/inputs.sha256"; fi

container="protoemu-${trial##*.}-$mode"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
status=0
timeout --kill-after=15s "$limit" docker run --rm --name "$container" --network none \
    --user "$(id -u):$(id -g)" --env HOME=/tmp \
    --volume "$root:$root:ro" --volume "$trial:$trial" \
    --volume "$pdk_root:$pdk_root:ro" --workdir "$trial" \
    "ghcr.io/librelane/librelane:$LIBRELANE_TAG" librelane \
    --pdk-root "$pdk_root" --manual-pdk -p "$PDK" --condensed -j 8 \
    --run-tag "chg031-$mode" --force-run-dir "$trial" --with-initial-state "$checkpoint" \
    "${range[@]}" -c CLOCK_PERIOD=16.6666 "$config" > "$trial/console.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$trial/exit-status"
tail -18 "$trial/console.log"
exit "$status"
