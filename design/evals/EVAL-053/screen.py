"""Use fixed, extracted parasitics to rank data-path buffer swaps before rerouting."""

import argparse
import fnmatch
import json
import os
import re
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path


def rank_buffers(report, margin):
    scores = defaultdict(float)
    groups = defaultdict(set)
    for path in re.split(r"(?m)^Startpoint: ", report.read_text())[1:]:
        launch = path.split()[0]
        slack = re.search(r"^\s*(-?\d+\.\d+)\s+slack \((MET|VIOLATED)\)", path, re.M)
        if not slack or float(slack[1]) >= margin or "Path Group: asynchronous" in path:
            continue
        for row in path.split("data arrival time", 1)[0].splitlines():
            swap = re.search(r"([\w]+)/X \(sg13cmos5l_buf_([124])\)$", row)
            if not swap or swap[1].startswith("clk"):
                continue
            delay = float(row[:swap.start()].split()[-3])
            if delay >= 0.2:
                key = (swap[1], int(swap[2]))
                groups[key].add(launch)
                scores[key] += (margin - float(slack[1])) ** 2 * delay ** 2
    return sorted(scores, key=lambda key: (-scores[key], key)), groups


def plan(report, output, names, margin, *, seed=None, refine=None, cap=None):
    ranked, groups = rank_buffers(report, margin)
    cap_rows = {}
    if cap is not None:
        for name in ('nom_fast_1p32V_m40C', 'nom_typ_1p20V_25C', 'nom_slow_1p08V_125C'):
            text = (cap / name / 'checks.rpt').read_text()
            _, found, section = text.partition('\nmax capacitance\n')
            if not found:
                continue
            section = section.split('=====', 1)[0]
            for inst in re.findall(r'(?m)^\s*(\w+)/X\s+[\d.]+\s+[\d.]+\s+-[\d.]+\s+\(VIOLATED\)$', section):
                cap_rows[inst] = (1, 2)
        if not cap_rows:
            raise ValueError('No capacitance offenders found in the CHG-031 reports')
    variants = {}
    for count in (12, 30, 60, 120, 240):
        for strength in (2, 4, 8):
            changes = [(inst, old, max(old, strength)) for inst, old in ranked[:count] if old < strength]
            if changes:
                variants[f"top{count}-buf{strength}"] = changes
    if not margin:
        for launch in sorted(set().union(*groups.values())):
            ranked_group = [key for key in ranked if launch in groups[key]]
            variants[f"launch{launch}-buf4"] = [(inst, old, 4) for inst, old in ranked_group[:60] if old < 4]
    else:
        for count in (120, 240):
            variants[f"top{count}-mixed"] = [
                (inst, old, strength) for idx, (inst, old) in enumerate(ranked[:count])
                if old < (strength := 8 if idx < 40 else 4)
            ]
    if seed is not None:
        seed = {inst: (int(old.rsplit('_', 1)[1]), int(new.rsplit('_', 1)[1]))
                for inst, old, new in (line.split() for line in seed.read_text().splitlines())}
        residual, _ = rank_buffers(refine, margin)
        variants = {}
        for n in (0, 4, 8, 12, 24, 40):
            for target in ((2, 4, 8) if n else (2,)):
                merged = seed.copy()
                for inst, old in residual[:n]:
                    original, current = merged.get(inst, (old, old))
                    if current != old:
                        raise ValueError(f'{inst}: residual report does not match the seed swaps')
                    if target > current:
                        merged[inst] = original, target
                for use_cap in (False, True) if cap_rows else (False,):
                    result = merged.copy()
                    if use_cap:
                        for inst, swap in cap_rows.items():
                            result.setdefault(inst, swap)
                    name = f'refine{n}-buf{target}' + ('-cap' if use_cap else '')
                    variants[name] = [(inst, old, new) for inst, (old, new) in sorted(result.items())]
    elif cap_rows:
        variants['cap-only'] = [(inst, old, new) for inst, (old, new) in sorted(cap_rows.items())]
        for name, swaps in list(variants.items()):
            if name == 'cap-only':
                continue
            merged = cap_rows | {inst: (old, new) for inst, old, new in swaps}
            variants[name + '-cap'] = [(inst, old, new) for inst, (old, new) in sorted(merged.items())]
    selected = {name: swaps for name, swaps in variants.items() if not names or name in names}
    if not selected or (names and set(names) - selected.keys()):
        raise ValueError(f"Requested variant does not exist. Available: {', '.join(variants)}")
    with (output / "plan.tcl").open("w") as out:
        out.write("set variants {\n")
        for name, swaps in selected.items():
            with (output / f"{name}.swaps").open("w") as changes:
                out.write(f"    {{{name} {{\n")
                for inst, old, new in swaps:
                    row = f"{inst} sg13cmos5l_buf_{old} sg13cmos5l_buf_{new}"
                    changes.write(row + "\n")
                    out.write(f"        {row}\n")
                out.write("    }}\n")
        out.write("}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sta", type=Path, help="OpenROAD.STAPostPNR step directory")
    parser.add_argument("--corner", default="nom_slow_1p08V_125C")
    parser.add_argument("--baseline-only", action="store_true")
    parser.add_argument("--variant", action="append")
    parser.add_argument("--margin", type=float, default=0.0, help="Include paths with slack below this margin (ns)")
    parser.add_argument('--seed-swaps', type=Path, help='Swaps applied when producing the residual path report')
    parser.add_argument('--refine-report', type=Path, help='Setup paths after seed swaps')
    parser.add_argument('--cap-repair', action='store_true', help='Also score variants upsizing reported buf_1 cap offenders')
    args = parser.parse_args()
    if bool(args.seed_swaps) != bool(args.refine_report):
        parser.error('--seed-swaps and --refine-report must be used together')
    state = json.loads((args.sta / "state_in.json").read_text())
    config = json.loads((args.sta / "config.json").read_text())
    run_config = json.loads((args.sta.parent / "resolved.json").read_text())
    (spef,) = [path for pattern, path in state["spef"].items() if fnmatch.fnmatchcase(args.corner, pattern)]
    libs = [path for field in ("CELL_LIBS", "PAD_LIBS")
            for pattern, paths in config[field].items() if fnmatch.fnmatchcase(args.corner, pattern) for path in paths]
    assert len(libs) == 2 and not config.get("EXTRA_LIBS") and not config.get("MACROS")

    root = Path(os.environ["BUILD_DIR"]) / "chg029"
    root.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="rc-screen.", dir=root))
    script = Path(__file__).with_name("screen_166666.tcl").resolve()
    print(f"Screen reports: {output}", flush=True)
    cmd = ["docker", "run", "--rm", "--network", "none", "--name", output.name,
           "--user", f"{os.getuid()}:{os.getgid()}", "--env", "HOME=/tmp",
           "--volume", f"{output}:/out", "--volume", f"{script}:/screen.tcl:ro"]
    paths = {"ODB": state["odb"], "SDC": state["sdc"], "SPEF": spef}
    for key, path in paths.items():
        cmd += ["--volume", f"{Path(path).resolve(strict=True)}:/input/{key}:ro", "--env", f"{key}=/input/{key}"]
    pdk_root = run_config["PDK_ROOT"]
    cmd += ["--volume", f"{pdk_root}:{pdk_root}:ro", "--env", f"LIBS={' '.join(libs)}",
            "--env", f"CORNER={args.corner}"]
    if not args.baseline_only:
        plan(args.sta / "nom_slow_1p08V_125C" / "max.rpt", output, args.variant, args.margin,
             seed=args.seed_swaps, refine=args.refine_report, cap=args.sta if args.cap_repair else None)
        cmd += ["--env", "PLAN=/out/plan.tcl"]
    cmd += ["ghcr.io/librelane/librelane:" + os.environ["LIBRELANE_TAG"],
            "openroad", "-exit", "-no_splash", "-threads", "4", "/screen.tcl"]
    with (output / "openroad.log").open("w") as log:
        result = subprocess.run(["timeout", "--kill-after=10s", "10m", *cmd], stdout=log, stderr=subprocess.STDOUT)
    for line in (output / "openroad.log").read_text().splitlines():
        if line.startswith(("RESULT", "Found ", "Error:")):
            print(line)
    if result.returncode in (124, 137):
        subprocess.run(["docker", "stop", "--timeout", "5", output.name], capture_output=True)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
