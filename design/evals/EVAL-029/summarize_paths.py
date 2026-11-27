"""Summarize reported setup paths using signal names from the routed netlist."""

import re
import sys
from collections import Counter
from pathlib import Path


def main(report, netlist):
    flops = {}
    for instance, pins in re.findall(
        r"^\s*sg13\w*\s+(\S+)\s*\((.*?)\);", netlist.read_text(), re.M | re.S
    ):
        output = re.search(r"\.Q\(([^)]+)\)", pins)
        if output:
            flops[instance] = output[1].strip().lstrip("\\")

    def signal(point):
        return flops.get(point, point)

    def group(point):
        return signal(point).split(".", 1)[0]

    counts = Counter()
    worst = {}
    async_slack = []
    for path in re.split(r"(?m)^Startpoint: ", report.read_text())[1:]:
        start = path.split()[0]
        end = re.search(r"^Endpoint: (\S+)", path, re.M)
        slack = re.search(r"^\s*(-?\d+\.\d+)\s+slack \((MET|VIOLATED)\)", path, re.M)
        if not end or not slack:
            continue
        if re.search(r"^Path Group: asynchronous$", path, re.M):
            async_slack.append(float(slack[1]))
            continue
        if slack[2] != "VIOLATED":
            continue
        end = end[1]
        pair = group(start), group(end)
        counts[pair] += 1
        result = float(slack[1]), signal(start), signal(end)
        worst[pair] = min(worst.get(pair, result), result)

    print(f"{sum(counts.values())} violating paths in report (not unique endpoints)")
    for pair in sorted(counts, key=worst.__getitem__):
        slack, start, end = worst[pair]
        print(f"{counts[pair]:4} {pair[0]} -> {pair[1]}: {slack:+.6f} ns ({start} -> {end})")
    if async_slack:
        violations = sum(slack < 0 for slack in async_slack)
        print(f"{len(async_slack)} asynchronous checks, {violations} failing, worst {min(async_slack):+.6f} ns")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
