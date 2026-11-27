import argparse
import re
from collections import Counter
from pathlib import Path


def main(report, netlist, full):
    cell_re = r"^\s*(sg13\w*)\s+(\S+)\s*\((.*?)\);"
    cells = {
        name: (kind, {pin: net.strip().lstrip("\\") for pin, net in re.findall(r"\.(\w+)\(([^)]+)\)", ports)})
        for kind, name, ports in re.findall(cell_re, netlist.read_text(), re.M | re.S)
    }
    buffers = {
        pins["X"]: pins["A"] for kind, pins in cells.values()
        if kind.startswith(("sg13cmos5l_buf_", "sg13cmos5l_dlygate")) and {"A", "X"} <= pins.keys()
    }

    def root(net):
        while net in buffers:
            net = buffers[net]
        return net

    for name in ("_35839_", "_35881_"):
        _, ports = cells[name]
        print(f"{name} comparator inputs: {root(ports['A'])}, {root(ports['B'])}")

    seen = set()
    compare_paths = Counter()
    for path in re.split(r"(?m)^Startpoint: ", report.read_text())[1:]:
        start = path.split()[0]
        endpoint = re.search(r"^Endpoint: (\S+)", path, re.M)
        slack = re.search(r"^\s*(-?\d+\.\d+)\s+slack \(VIOLATED\)", path, re.M)
        if not endpoint or not slack or start not in cells or endpoint[1] not in cells:
            continue
        end = endpoint[1]
        src, dst = cells[start][1].get("Q", start), cells[end][1].get("Q", end)
        if not src.startswith(("capture.cycle[", "drive.due_at[")):
            continue
        pair = src.split(".")[0], dst.split(".")[0]
        if "_35888_/X" in path:
            compare_paths[pair] += 1
        if pair in seen:
            continue
        seen.add(pair)
        print(f"{src} -> {dst}: {slack[1]} ns")
        if not full:
            continue
        in_data = False
        for time, cell, pin in re.findall(r"(?m)^[ \t]*[\d. ]+\s+([\d.]+)\s+[\^v]\s+(\S+)/(\w+) \(sg13", path):
            if cell == start and pin == "Q":
                in_data = True
            if in_data:
                kind, ports = cells[cell]
                print(f" {float(time):6.3f} {cell}/{pin} {kind} {ports}")
            if cell == end and pin == "D":
                break
    print(f"Through _35888_/X: {sum(compare_paths.values())} paths {dict(compare_paths)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trace the worst data path per timer/drive block pair.")
    parser.add_argument("report", type=Path)
    parser.add_argument("netlist", type=Path)
    parser.add_argument("--full", action="store_true", help="also show the cell pins on the worst path in each group")
    args = parser.parse_args()
    main(args.report, args.netlist, args.full)
