"""Associate extracted electrical violations with the exact netlist's cells and nets."""

import re
import sys
from collections import Counter
from pathlib import Path


def main(sta, netlist):
    source = netlist.read_text()
    cells = {}
    drivers = {}
    for master, instance, connections in re.findall(r"(?ms)^\s*(sg13cmos5l_\w+)\s+(\S+)\s*\((.*?)\);", source):
        pins = dict(re.findall(r"\.(\w+)\(\s*([^\s)]+)\s*\)", connections))
        cells[instance] = master, pins
        for pin in ("X", "Y", "Q", "Q_N"):
            if pin in pins:
                drivers[pins[pin]] = f"{instance}/{pin} ({master})"

    for report in sorted(sta.glob("*/checks.rpt")):
        print(report.parent.name)
        counts = Counter()
        by_master = Counter()
        first = {}
        kind = None
        previous = ""
        for line in report.read_text().splitlines():
            if line in {"max slew", "max capacitance", "max fanout"}:
                kind = line
            elif line.startswith("===="):
                kind = None
            elif kind and line.endswith("(VIOLATED)"):
                fields = line.split()
                if kind == "max fanout" and len(fields) == 4 and len(previous.split()) != 1:
                    fields.insert(3, str(int(fields[1]) - int(fields[2])))
                if len(fields) == 4 and len(previous.split()) == 1:
                    fields.insert(0, previous.strip())
                if len(fields) != 5:
                    raise ValueError(f"{kind}: {previous!r} followed by {line!r}")
                point, limit, actual, slack, _ = fields
                instance, _, pin = point.partition("/")
                master, pins = cells.get(instance, ("port", {}))
                net = pins.get(pin, "unknown")
                counts[kind] += 1
                by_master[kind, master] += 1
                detail = f"  {point} ({master}), net {net}: {actual} vs {limit}, slack {slack}"
                if kind == "max slew":
                    print(f"{detail}; driver {drivers.get(net, 'unknown')}")
                first.setdefault(kind, detail)
            previous = line
        for kind in ("max slew", "max capacitance", "max fanout"):
            print(f"{kind}: {counts[kind]}")
            if counts[kind]:
                print(first[kind])
        print("  Cap drivers:", ", ".join(f"{master}={n}" for (kind, master), n in by_master.most_common() if kind == "max capacitance"))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
