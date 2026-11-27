"""Count mapped control loads and sequential D sinks; this is not timing analysis."""

import argparse
import json
from collections import Counter, defaultdict, deque
from pathlib import Path


def inspect(path):
    design = json.loads(path.read_text())["modules"]["tt_um_linggaaradhanas22_protoemu"]
    nets = design["netnames"]
    loads, arcs, endpoints, names = (defaultdict(set) for _ in range(4))

    for name, net in nets.items():
        if name.startswith(("core.", "drive.", "capture.", "host.")):
            for bit in net["bits"]:
                names[bit].add(name)

    for name, cell in design["cells"].items():
        ports = cell["connections"]
        directions = cell["port_directions"]
        seq = "CLK" in ports
        outputs = [bit for pin, bits in ports.items() if directions[pin] == "output" for bit in bits]
        group = min((alias.split(".")[0] for bit in outputs for alias in names[bit]), default="other")
        for pin, bits in ports.items():
            if directions[pin] != "input":
                continue
            for bit in bits:
                if not isinstance(bit, int):
                    continue
                loads[bit].add((name, pin))
                if not seq:
                    arcs[bit].update(outputs)
                elif pin == "D":
                    endpoints[bit].add((name, group))

    for source in ("host.enabled", "flush", "core.init_regs"):
        if source not in nets:
            print(f"  {source}: not named in this netlist")
            continue
        pending = deque(nets[source]["bits"])
        direct = set().union(*(loads[bit] for bit in pending))
        seen, reached = set(), set()
        while pending:
            bit = pending.popleft()
            if bit in seen:
                continue
            seen.add(bit)
            reached.update(endpoints[bit])
            pending.extend(arcs[bit] - seen)
        by_block = Counter(group for _, group in reached)
        print(f"  {source}: {len(direct)} direct pin loads, {len(reached)} reachable D sinks {dict(sorted(by_block.items()))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlists", type=Path, nargs="+")
    for netlist in parser.parse_args().netlists:
        print(netlist)
        inspect(netlist)
