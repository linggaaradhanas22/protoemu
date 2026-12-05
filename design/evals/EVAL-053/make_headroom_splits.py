"""Generate a fanout split manifest for long, heavily loaded signal nets.

Diodes land on long nets. A net violates the 8-load limit when its loads plus
the diodes inserted during antenna repair exceed 8. Splitting a long net in two
halves both its loads and the metal area that drives diode insertion, so each
branch keeps headroom.

Usage: make_headroom_splits.py <def> <min-loads> <min-hpwl-um> [<manifest>]
"""

import re
import sys
from pathlib import Path

COMPONENT = re.compile(r"^\s*- (\S+) (\S+).*?\( (-?\d+) (-?\d+) \)", re.M)
PIN = re.compile(r"^\s*- (\S+).*?\( (-?\d+) (-?\d+) \)", re.M)
BUFFER = re.compile(r"^sg13cmos5l_buf_(1|2|4|8|16)$")


def read_def(path):
    text = path.read_text()
    components = text.split("\nCOMPONENTS ")[1].split("\nEND COMPONENTS")[0]
    cells = dict(re.findall(r"(?m)^\s*- (\S+) (\S+)", components))
    location = {name: (int(x), int(y)) for name, _, x, y in COMPONENT.findall(text)}
    location.update({"PIN:" + name: (int(x), int(y)) for name, x, y in PIN.findall(text)})
    nets = {}
    for record in text.split("\nNETS ")[1].split("\nEND NETS")[0].partition(";")[2].rstrip().rstrip(";").split(";"):
        if not record.strip():
            continue
        name = record.split()[1]
        connections = record.split(" + ", 1)[0]
        use = re.search(r"\+ USE (\w+)", record)
        nets[name] = {
            "pins": re.findall(r"\( (\S+) (\S+) \)", connections),
            "clock": bool(use and use.group(1) == "CLOCK") or name == "clk"
            or name.startswith(("clknet_", "clkload")),
            "bterms": len(re.findall(r"\( PIN \S+ \)", connections)),
        }
    return cells, location, nets


def pin_net(nets, cell, pin):
    for name, net in nets.items():
        if (cell, pin) in net["pins"]:
            return name
    return None


def hpwl(net, location):
    points = [location[i] for i, _ in net["pins"] if i in location]
    if len(points) < 2:
        return 0.0
    xs, ys = zip(*points)
    return ((max(xs) - min(xs)) + (max(ys) - min(ys))) / 1000.0


def main(argv):
    path, min_loads, min_hpwl = Path(argv[0]), int(argv[1]), float(argv[2])
    cells, location, nets = read_def(path)
    loads = {name: len(net["pins"]) - 1 for name, net in nets.items()}
    candidates = []
    for name, net in nets.items():
        if net["clock"] or net["bterms"] or loads[name] < min_loads:
            continue
        length = hpwl(net, location)
        if length < min_hpwl:
            continue
        drivers = [(cell, pin) for cell, pin in net["pins"] if BUFFER.match(cells.get(cell, ""))]
        if len(drivers) != 1 or drivers[0][1] != "X":
            continue
        cell = drivers[0][0]
        upstream = pin_net(nets, cell, "A")
        if upstream is None or upstream == name:
            continue
        candidates.append((-length, name, cell, upstream))
    candidates.sort()

    rows, skipped = [], []
    for _, name, cell, upstream in candidates:
        count = loads[name]
        if count < 2 or loads[upstream] + 1 > 8:
            skipped.append((name, count, loads[upstream]))
            continue
        rows.append(f"{cell} {upstream} {name} {count}")
        moved = count - count // 2
        loads[name] = count - moved
        loads[upstream] += 1

    if len(argv) > 3:
        Path(argv[3]).write_text("\n".join(rows) + "\n")
    print(f"Candidates {len(candidates)}, rows {len(rows)}, skipped for input headroom {len(skipped)}")
    for name, count, upstream_loads in skipped[:8]:
        print(f"  skipped {name}: {count} loads, input has {upstream_loads}")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
