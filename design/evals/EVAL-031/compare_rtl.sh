#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/../../../scripts/env.sh"

worktree=$(realpath "${1:?pass candidate worktree path}")
shift
revision=$(git -C "$worktree" rev-parse HEAD)
git -C "$worktree" diff --exit-code HEAD -- src test
sim_rel="sim_build/chg019-compare-${revision:0:12}"
sim="$worktree/test/$sim_rel"
mkdir -p "$sim"
python3 - "$sim/frozen.v" <<'PY'
import re
import subprocess
import sys
from pathlib import Path

revision = "1ad975f"
sources = subprocess.check_output(
    ["git", "ls-tree", "-r", "--name-only", revision, "src"], text=True
).splitlines()
verilog = "\n".join(subprocess.check_output(["git", "show", f"{revision}:{name}"], text=True)
                    for name in sources if name.endswith(".v"))
names = re.findall(r"^module\s+(\w+)", verilog, re.M)
renamed = re.sub(r"\b(?:" + "|".join(map(re.escape, names)) + r")\b",
                 lambda match: "ref_" + match[0], verilog)
Path(sys.argv[1]).write_text(renamed, encoding="utf-8")
PY

echo "Cycle-by-cycle pin comparison: $revision versus 1ad975f"
cd "$worktree"
bash scripts/sim.sh \
    COCOTB_TEST_MODULES=test,test_integration,test_contention,test_system_pins,test_system_reset,test_system_spi,test_system_i2c,test_system_toolchain,test_system_ps2,test_issue_core,test_timed_capture,test_timed_drive \
    "SIM_BUILD=$sim_rel" "COCOTB_RESULTS_FILE=$sim_rel/results.xml" \
    COCOTB_PLUSARGS=+NO_WAVES \
    "COMPILE_ARGS=-I$worktree/src -DCHG019_COMPARE $sim/frozen.v" "$@"
