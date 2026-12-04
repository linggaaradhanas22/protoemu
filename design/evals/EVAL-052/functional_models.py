"""Bind undriven Icarus timing-check inputs for zero-delay simulation only."""

import re
import sys
from pathlib import Path


def main(source, netlist, output):
    used = set(re.findall(r"(?m)^\s*(sg13cmos5l_\w+)\s+\S+\s*\(", netlist.read_text()))
    bindings = {}

    def bind(module):
        name, body = module[1], module[0]
        if name not in used:
            return body
        delayed = set(re.findall(r"\bdelayed_(\w+)\b", body))
        inputs = {
            pin.strip() for declaration in re.findall(r"\binput\s+([^;]+);", body)
            for pin in declaration.split(",")
        }
        if not delayed <= inputs:
            raise ValueError(f"Unexpected delayed inputs in {name}: {delayed - inputs}")
        if delayed:
            bindings[name] = sorted(delayed)
            assigns = "".join(f"    assign delayed_{pin} = {pin};\n" for pin in sorted(delayed))
            return re.sub(r"\bendmodule\b", assigns + "endmodule", body, count=1)
        return body

    model = re.sub(r"(?ms)^\s*module\s+(\w+)\b.*?\bendmodule\b", bind, source.read_text())
    if not bindings:
        raise ValueError("No used cell has undriven delayed inputs")
    output.write_text(model)
    for module, pins in sorted(bindings.items()):
        print(f"{module}: {', '.join(pins)}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
