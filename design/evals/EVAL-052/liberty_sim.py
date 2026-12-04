"""Export Liberty functions for all signal cells used by a routed netlist."""

import re
import subprocess
import sys
from pathlib import Path


def main(netlist, liberty, output):
    cells = re.findall(r"(?ms)^\s*(sg13cmos5l_\w+)\s+(\S+)\s*\((.*?)\);", netlist.read_text())
    logical, physical = set(), {}
    for cell, name, connections in cells:
        if re.fullmatch(r"sg13cmos5l_(fill|decap)_(1|2|4|8)", cell) and not connections.strip():
            physical[cell] = "()"
        elif cell == "sg13cmos5l_antennanp" and re.fullmatch(r"\s*\.A\([^()]+\)\s*", connections):
            physical[cell] = "(input wire A)"
        else:
            logical.add(cell)
    if not logical or logical & physical.keys():
        raise ValueError("Unexpected cell usage in candidate netlist")
    script = (f'read_liberty -ignore_miss_func -ignore_miss_dir "{liberty.resolve()}"; '
              f'select {" ".join(sorted(logical))}; write_verilog -noattr -selected "{output.resolve()}"')
    subprocess.run(["yosys", "-Q", "-p", script], check=True, timeout=120)
    text = output.read_text()
    got = set(re.findall(r"(?m)^module (\w+)\(", text))
    if got != logical:
        raise ValueError(f"Missing Liberty models: {sorted(logical - got)}")
    output.write_text(text + "\n" + "\n".join(f"module {cell}{ports}; endmodule" for cell, ports in sorted(physical.items())) + "\n")
    print(f"Exported {len(logical)} signal-cell models and {len(physical)} physical-only simulation stubs")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
