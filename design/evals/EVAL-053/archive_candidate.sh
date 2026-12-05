#!/usr/bin/env bash
# Copy a completed CHG-031 flow run into runs/adopted and write its layout manifest.
set -euo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"
cd "$PROTOEMU_ROOT"

run=$(realpath "${1:?pass the completed flow run directory}")
name=${2:?pass a lowercase archive name}
if [[ ! "$name" =~ ^[a-z0-9-]+$ ]]; then
    echo "Archive name must be lowercase letters, digits and hyphens" >&2
    exit 2
fi
root=$(realpath "$BUILD_DIR/chg031")
case "$run" in "$root/"*/run) ;; *) echo 'Expected a CHG-031 flow run directory' >&2; exit 2 ;; esac
trial=$(dirname "$run")
[[ $(<"$trial/exit-status") == 0 ]]
archive="runs/adopted/$name"
if [[ -e $archive ]]; then echo "Archive already exists: $archive" >&2; exit 2; fi

shopt -s nullglob
for view in def odb nl pnl; do
    files=("$run"/final/"$view"/*)
    if [[ ${#files[@]} -ne 1 ]]; then echo "Expected one $view view, found ${#files[@]}" >&2; exit 2; fi
done
spefs=("$run"/final/spef/*/*.spef)
corners=("$run"/*-openroad-stapostpnr/nom_*)
if [[ ${#spefs[@]} -ne 1 || ${#corners[@]} -ne 3 ]]; then
    echo "Expected one SPEF and three corner reports, found ${#spefs[@]} and ${#corners[@]}" >&2
    exit 2
fi

mkdir -p "$archive"
cp -a "$run/final" "$archive/"
cp -- "$trial/state.json" "$trial/console.log" "$trial/exit-status" "$archive/"
for extra in buffers.swaps fanout.splits; do
    if [[ -f $trial/$extra ]]; then cp -- "$trial/$extra" "$archive/"; fi
done
for log in "$run"/*-openroad-checkantennas-1/*.log; do cp -- "$log" "$archive/"; done
mkdir "$archive/sta-reports"
for dir in "${corners[@]}"; do cp -a "$dir" "$archive/sta-reports/"; done
(cd "$archive/final" && sha256sum def/*.def odb/*.odb nl/*.nl.v pnl/*.pnl.v spef/*/*.spef) \
    > "design/evals/EVAL-053/$name-layout.sha256"
(cd "$archive/final" && sha256sum -c "../../../../design/evals/EVAL-053/$name-layout.sha256")
echo "Archived $run as $archive"
