"""Report slow-corner timing from saved post-global-route databases."""

import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


CORNER = "nom_slow_1p08V_125C"
ROOT = Path(__file__).resolve().parents[3]
TCL = Path(__file__).with_name("checkpoint_sta.tcl")


def run(label, step, remaps):
    state = json.loads((step / "state_out.json").read_text())
    config = json.loads((step / "config.json").read_text())

    def view(key):
        saved = Path(state[key])
        for original, actual in remaps:
            if saved.is_relative_to(original):
                return actual / saved.relative_to(original)
        return saved

    odb, sdc, netlist = map(view, ("odb", "sdc", "nl"))
    if odb.parent != step:
        raise ValueError(f"ODB does not match checkpoint directory: {odb}")
    if any(config[key] for key in ("LAYERS_RC", "VIAS_R", "SIGNAL_WIRE_RC_LAYERS", "CLOCK_WIRE_RC_LAYERS")):
        raise ValueError("This probe expects the default tech LEF wire RC model")
    if (config["RT_MIN_LAYER"], config["RT_MAX_LAYER"]) != ("Metal2", "Metal4"):
        raise ValueError("This probe expects the Metal2–Metal4 signal routing range")
    libs = [
        Path(lib)
        for field in ("CELL_LIBS", "PAD_LIBS")
        for pattern, files in config[field].items()
        if fnmatch.fnmatchcase(CORNER, pattern)
        for lib in files
    ]
    if len(libs) != 2 or config["EXTRA_LIBS"] or config["MACROS"]:
        raise ValueError("Expected only the IHP standard cell and IO libraries")

    outputs = {}
    for cell, pins in re.findall(r"^\s*sg13\w*\s+(\w+)\s*\((.*?)\);", netlist.read_text(), re.M | re.S):
        output = re.search(r"\.Q\(\\?([^\s)]+)\s*\)", pins)
        if output:
            outputs[cell] = output[1]
    launch = [cell for cell, signal in outputs.items() if signal == "host.enabled"]
    capture = [cell for cell, signal in outputs.items() if re.fullmatch(r"core\.fetch_instruction\[\d+\]", signal)]
    if len(launch) != 1 or not capture:
        raise ValueError("Could not map host.enabled or the fetch instruction flops")

    mounts = []
    env = []
    for name, path in {"ODB": odb, "SDC": sdc, "CELL_LIB": libs[0], "PAD_LIB": libs[1]}.items():
        mounts += ["--volume", f"{path.resolve(strict=True)}:/input/{name}:ro"]
        env += ["--env", f"{name}=/input/{name}"]
    for key, value in {
        "CORNER": CORNER, "LAUNCH": launch[0],
        "CAPTURE_PINS": " ".join(f"{cell}/D" for cell in capture),
    }.items():
        env += ["--env", f"{key}={value}"]

    output_root = ROOT / "runs" / "chg030"
    output_root.mkdir(parents=True, exist_ok=True)
    report_dir = Path(tempfile.mkdtemp(prefix=f"sta-compare-{label}.", dir=output_root))
    print(f"{label}: {report_dir.relative_to(ROOT)}", flush=True)
    with (report_dir / "openroad.log").open("w") as log:
        subprocess.run([
            "docker", "run", "--rm", "--network", "none", "--name", report_dir.name,
            "--user", f"{os.getuid()}:{os.getgid()}",
            "--volume", f"{TCL}:/checkpoint_sta.tcl:ro",
            "--volume", f"{report_dir}:/reports", *mounts, *env,
            "ghcr.io/librelane/librelane:" + os.environ.get("LIBRELANE_TAG", "3.1.0.dev4"),
            "openroad", "-exit", "-no_splash", "-threads", "4", "/checkpoint_sta.tcl",
        ], stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
    for name in ("overall", "host-to-fetch"):
        first = (report_dir / f"{name}.rpt").read_text().split("\nStartpoint: ")[0]
        match = re.search(r"^Startpoint: (\S+).*?^Endpoint: (\S+).*?^\s*(-?\d+\.\d+)\s+slack \(", first, re.M | re.S)
        if not match:
            raise ValueError(f"No path in {name}.rpt; see {report_dir}")
        start, end, slack = match.groups()
        print(f"  {name}: {slack} ns ({outputs.get(start, start)} -> {outputs.get(end, end)})")


if __name__ == "__main__":
    archive = ROOT / "runs" / "chg030" / "archive"
    remaps = [(Path.home() / name, archive / name) for name in (
        "protoemu-chg030.fyPLpJ", "protoemu-chg030-congestion.5VNQWg",
    )]
    steps = {
        "029": Path.home() / "protoemu-chg029.gt9ZO0/runs/chg029/39-openroad-globalrouting",
        "030-60": archive / "protoemu-chg030-congestion.5VNQWg/run/01-openroad-globalrouting",
        "030-55": ROOT / "runs/chg030/spread.DbUcMg/run/12-openroad-globalrouting",
    }
    for label in sys.argv[1:] or steps:
        run(label, steps[label], remaps)
