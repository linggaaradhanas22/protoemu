"""Compare logical netlists, ignoring physical-only cells and normalizing specified buffer swaps."""

import difflib
import re
import sys
from pathlib import Path


CELL = re.compile(r"(?ms)^\s*(sg13cmos5l_\w+)\s+(\S+)\s*\((.*?)\);")
PIN = re.compile(r"\.(\w+)\(\s*([^\s)]+)\s*\)")


def normalize(text, swaps, candidate):
    cells = {}
    for master, name, connections in CELL.findall(text):
        pins = tuple(sorted(PIN.findall(connections)))
        if PIN.sub("", connections).strip(" ,\n\t\r"):
            raise ValueError(f"Unexpected connection syntax: {name}")
        if (master == "sg13cmos5l_antennanp" and len(pins) == 1 and pins[0][0] == "A") or (
            re.fullmatch(r"sg13cmos5l_(fill|decap)_(1|2|4|8)", master) and not pins
        ):
            continue
        if name in cells:
            raise ValueError(f"Duplicate cell: {name}")
        if name in swaps:
            old, new = swaps[name]
            if master != (new if candidate else old):
                raise ValueError(f"Unexpected cell type: {name} {master}")
            master = old
        cells[name] = master, pins
    if swaps.keys() - cells.keys() or not cells:
        raise ValueError("Missing expected cells")
    return cells, " ".join(CELL.sub("\n", text).split()).replace("; ", ";\n")


def main(reference, candidate, swap_list):
    swaps = {}
    for name, before, after in map(str.split, swap_list.read_text().splitlines()):
        if name in swaps or not all(re.fullmatch(r"sg13cmos5l_buf_(1|2|4|8|16)", master) for master in (before, after)):
            raise ValueError(f"Invalid swap: {name} {before} {after}")
        swaps[name] = before, after
    old, old_other = normalize(reference.read_text(), swaps, False)
    new, new_other = normalize(candidate.read_text(), swaps, True)
    differences = sorted(name for name in old.keys() | new.keys() if old.get(name) != new.get(name))
    for name in differences[:20]:
        print(f"{name}: {old.get(name)} -> {new.get(name)}")
    if old_other != new_other:
        for row in list(difflib.unified_diff(old_other.splitlines(), new_other.splitlines()))[:25]:
            print(row)
    if differences or old_other != new_other:
        raise SystemExit("Unexpected differences in emitted logical netlists")
    print(f"{len(old)} logical instances match after normalizing {len(swaps)} specified buffer swaps.")
    print("Non-instance Verilog also matches.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
