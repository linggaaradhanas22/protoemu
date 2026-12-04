"""Print the first unknown output in a short Icarus VCD and its unknown input cone."""

import argparse
import re
from pathlib import Path


def read_drivers(netlist):
    drivers = {}
    cells = re.findall(r"(?ms)^\s*(sg13cmos5l_\w+)\s+(\S+)\s*\((.*?)\);", netlist.read_text())
    for master, name, connections in cells:
        pins = dict(re.findall(r"\.(\w+)\(\s*([^\s)]+)\s*\)", connections))
        for output in ("X", "Y", "Q", "Q_N"):
            if output in pins:
                drivers.setdefault(pins[output], []).append((master, name, output, pins))
    return drivers


def read_vcd(path):
    scopes, signals, state = [], {}, {}
    time = 0
    with path.open() as stream:
        for raw in stream:
            line = raw.strip()
            if line.startswith("$scope "):
                scopes.append(line.split()[2])
            elif line.startswith("$upscope"):
                scopes.pop()
            elif line.startswith("$var "):
                _, _, width, code, name, *_ = line.split()
                signals[".".join([*scopes, name.removeprefix("\\")])] = code, int(width)
            elif line.startswith("$enddefinitions"):
                break
        for raw in stream:
            line = raw.strip()
            if not line:
                continue
            if line[0] == "#":
                yield time, signals, state
                time = int(line[1:])
            elif line[0] == "b":
                bits, code = line[1:].split()
                state[code] = bits
            elif line[0] in "01xz":
                state[line[1:]] = line[0]
        yield time, signals, state


def get_value(net, signals, state):
    name = net.removeprefix("\\")
    match = re.fullmatch(r"(.+)\[(\d+)\]", name)
    for scope in ("tb.user_project.", "tb."):
        item = signals.get(scope + name)
        bit = None
        if item is None and match:
            item = signals.get(scope + match[1])
            bit = int(match[2])
        if item:
            code, width = item
            raw = state.get(code, "?")
            bits = raw.rjust(width, raw[0] if raw[0] in "xz?" else "0")
            return bits if bit is None else bits[-1 - bit]
    return "?"


def cone(net, drivers, value, depth, seen, indent=""):
    if net in seen or depth < 0:
        return
    seen.add(net)
    for master, cell, output, pins in drivers.get(net, ()):
        inputs = [(pin, wire, value(wire)) for pin, wire in pins.items() if pin != output]
        print(f"{indent}{net}={value(net)}: {cell}/{output} ({master}) "
              + " ".join(f"{pin}={v}({wire})" for pin, wire, v in inputs))
        for _, wire, v in inputs:
            if "x" in v or "z" in v:
                cone(wire, drivers, value, depth - 1, seen, indent + "  ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path)
    parser.add_argument("waveform", type=Path)
    parser.add_argument("--depth", type=int, default=12)
    parser.add_argument("--watch", nargs="+", metavar="NET", help="Print changes on selected nets instead")
    args = parser.parse_args()
    drivers = read_drivers(args.netlist)
    previous = None
    for time, signals, state in read_vcd(args.waveform):
        if not state:
            continue

        def value(net):
            return get_value(net, signals, state)

        if args.watch:
            values = tuple(map(value, args.watch))
            if values != previous:
                print(f"{time} ps: " + " ".join(f"{net}={v}" for net, v in zip(args.watch, values)))
            previous = values
            continue

        out = value("uio_out")
        pins = (out, value("uio_oe"), value("clk"), value("rst_n"))
        if "x" in out or "z" in out:
            print(f"Previous sample (time, out, oe, clk, rst_n): {previous}")
            print(f"VCD time {time} ps: uio_out={out} uio_oe={pins[1]} clk={pins[2]} rst_n={pins[3]}")
            for bit, v in enumerate(reversed(out)):
                if v in "xz":
                    cone(f"uio_out[{bit}]", drivers, value, args.depth, set())
            return
        previous = (time, *pins)
    if not args.watch:
        raise SystemExit("No unknown uio_out bit found in the trace window")


if __name__ == "__main__":
    main()
