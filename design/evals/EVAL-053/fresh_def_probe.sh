#!/usr/bin/env bash
set -euo pipefail
here=$(realpath "$(dirname "$0")")
source "$here/../../../scripts/env.sh"

run=$(realpath "${1:?pass the completed electrical run directory}")
archive=$(realpath "${2:?pass the layout archive to verify}")
manifest=$(realpath "${3:?pass the layout manifest}")
(cd "$archive/final" && sha256sum -c "$manifest")
shopt -s nullglob
defs=("$archive"/final/def/*.def)
test "${#defs[@]}" -eq 1
guides="$run/01-openroad-globalrouting/after_grt.guide"
test -s "$guides"
trial=$(mktemp -d "$BUILD_DIR/chg031/fresh-def-probe.XXXXXX")
echo "Fresh DEF probe: $trial"
mapfile -t lefs < <(python3 - "$run/resolved.json" <<'PY'
import fnmatch
import json
import sys

with open(sys.argv[1]) as f:
    config = json.load(f)
(tech,) = [path for rule, path in config['TECH_LEFS'].items()
           if fnmatch.fnmatchcase(config['DEFAULT_CORNER'], rule)]
for path in [config['PDK_ROOT'], tech, *config['CELL_LEFS'], *(config.get('EXTRA_LEFS') or [])]:
    print(path)
PY
)
test "${#lefs[@]}" -ge 3

python3 "$here/fresh_def_probe.py" mark "${defs[0]}" "$trial/fixed.def"
cp -- "$guides" "$trial/archive.guide"
for lef in "${lefs[@]:1}"; do test -s "$lef"; done
printf '%s\n' "${lefs[@]:1}" > "$trial/lefs.txt"

container="protoemu-${trial##*.}-fresh-def"
trap 'docker stop --timeout 5 "$container" >/dev/null 2>&1 || true' EXIT
docker_args=(docker run --rm --name "$container" --network none
    --user "$(id -u):$(id -g)" --env HOME=/tmp
    --volume "${lefs[0]}:${lefs[0]}:ro" --volume "$trial:/out"
    --volume "$here/fresh_def_probe.tcl:/probe.tcl:ro" --workdir /out)
status=0
: > "$trial/console.log"
phase() {
    timeout --kill-after=15s 12m "${docker_args[@]}" --env "PHASE=$1" \
        "ghcr.io/librelane/librelane:$LIBRELANE_TAG" openroad -no_splash -exit -threads 4 /probe.tcl \
        2>&1 | tee -a "$trial/console.log"
}
phase import || status=$?
if (( status == 0 )); then
    python3 "$here/fresh_def_probe.py" compare "$trial/fixed.def" "$trial/imported.def" \
        2>&1 | tee -a "$trial/console.log" || status=$?
fi
if (( status == 0 )); then
    phase guides || status=$?
fi
if (( status == 0 )); then
    python3 "$here/fresh_def_probe.py" guides "$trial/archive.guide" "$trial/imported.guide" \
        2>&1 | tee -a "$trial/console.log" || status=$?
fi
if (( status == 0 )); then
    phase route || status=$?
fi
if (( status == 0 )); then
    python3 "$here/fresh_def_probe.py" compare "$trial/imported.def" "$trial/routed.def" net253 \
        2>&1 | tee -a "$trial/console.log" || status=$?
fi
if (( status == 0 )) && [[ ! -f "$trial/antenna.rpt" || -s "$trial/antenna.rpt" ]]; then
    echo 'Missing or nonempty antenna report' | tee -a "$trial/console.log"
    status=1
fi
printf '%s\n' "$status" > "$trial/exit-status"
exit "$status"
