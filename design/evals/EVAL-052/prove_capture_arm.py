"""Check an exact mapped capture arm against the matching RTL waveform."""

import argparse
import re
import subprocess
from pathlib import Path

from compare_netlists import normalize
from trace_pad import get_value, read_drivers, read_vcd


ARM = 642_424_999
PRE = 642_416_666
BUFFER = re.compile(r"sg13cmos5l_buf_(1|2|4|8|16)")


def snapshot(path, at):
    for time, signals, values in read_vcd(path):
        if time == at:
            return signals, values
        if time > at:
            break
    raise ValueError(f"No sample at {at} ps in {path}")


def rtl_capture(path):
    scope = "tb.user_project.capture."

    def sample(sig, at):
        signals, values = snapshot(path, at)
        matches = [key for key in signals if key == scope + sig or key.replace("slot\\[0\\]", "slot[0]") == scope + sig]
        (key,) = matches
        code, _ = signals[key]
        return int(values[code], 2)

    for name, expected in {"capture_arm": 1, "capture_arm_reject": 0, "capture_ctx": 0,
                           "capture_mode": 0, "slot[0].state": 0}.items():
        if sample(name, PRE) != expected:
            raise ValueError(f"Not the expected slot-0 SAMPLE arm: {name}")
    expected = sample("capture_target", PRE)
    if sample("slot[0].state", ARM) != 1 or sample("slot[0].deadline", ARM) != expected:
        raise ValueError("RTL did not accept and load that deadline")
    return expected


def build_miter(netlist, wave, deadline, output):
    drivers = read_drivers(netlist)
    signals, values = snapshot(wave, PRE)
    old_deadline = {f"\\capture.slot[0].deadline[{i}]" for i in range(24)}
    state = [f"\\capture.slot[0].state[{i}]" for i in range(2)]
    roots = sorted(old_deadline, key=lambda net: int(net.rsplit("[", 1)[1][:-1])) + state
    leaves, gates, active, wire_names = {}, {}, set(), {}

    reset_fields = [f"\\capture.slot[{slot}].{field}"
                    for slot in range(2) for field in ("state[0]", "state[1]", "guard_open")]
    reset_fields += [f"\\capture.previous[{bit}]" for bit in range(8)]
    for net in reset_fields:
        ((master, _, port, pins),) = drivers[net]
        if (master, port) != ("sg13cmos5l_dfrbpq_1", "Q"):
            raise ValueError(f"Unexpected reset flop {master}/{port} for {net}")
        reset = pins["RESET_B"]
        seen = set()
        while reset != "rst_n":
            if reset in seen:
                raise ValueError(f"Loop in reset tree for {net}")
            seen.add(reset)
            ((master, _, port, pins),) = drivers[reset]
            if not BUFFER.fullmatch(master) or port != "X" or set(pins) != {"A", "X"}:
                raise ValueError(f"Expected a non-inverting reset buffer at {reset}")
            reset = pins["A"]
    print(f"Reset connectivity: {len(reset_fields)} slot control and previous-sample flops on buffered rst_n")

    def wire(net):
        return wire_names.setdefault(net, f"w{len(wire_names)}")

    def walk(net):
        if net in active:
            raise ValueError(f"Combinational cycle at {net}")
        name = wire(net)
        if net in leaves or net in gates:
            return name
        info = drivers.get(net, ())
        if len(info) > 1:
            raise ValueError(f"Multiple drivers on {net}")
        if not info or "CLK" in info[0][3]:
            observed = get_value(net, signals, values)
            if not info and observed not in {"0", "1"}:
                raise ValueError(f"Undriven or unresolved boundary net: {net}")
            if observed not in {"0", "1", "x", "z"}:
                raise ValueError(f"No single-bit value in waveform for {net}: {observed}")
            inactive = (net.startswith(("\\capture.slot[0].", "\\capture.result_stamp[0]["))
                        and net not in reset_fields)
            leaves[net] = observed if not inactive and observed in {"0", "1"} else None
            return name
        master, instance, out, pins = info[0]
        active.add(net)
        ports = [f".{pin}({name if pin == out else walk(other)})" for pin, other in pins.items()]
        active.remove(net)
        gates[net] = f"{master} {instance} ({', '.join(ports)});"
        return name

    next_state = []
    for net in roots:
        ((master, _, port, pins),) = drivers[net]
        if (master, port) != ("sg13cmos5l_dfrbpq_1", "Q"):
            raise ValueError(f"Unexpected mapped flop {master}/{port} for {net}")
        if get_value(pins["RESET_B"], signals, values) != "1" or get_value(pins["CLK"], signals, values) != "0":
            raise ValueError(f"Expected a released reset and low clock before the arm: {net}")
        next_state.append(walk(pins["D"]))

    free = {net for net, value in leaves.items() if value is None}
    if not old_deadline <= free:
        raise ValueError("Not all deadline feedback bits reached the mapped cone")
    inputs = [f"input {wire(net)}" for net in sorted(free)]
    lines = ["module capture_arm_miter(" + ", ".join(inputs + ["output ok", "output wrong"]) + ");"]
    lines += [f"wire {wire(net)} = 1'b{value};" for net, value in leaves.items() if value is not None]
    lines += [f"wire {wire(net)};" for net in gates]
    lines += gates.values()
    bundle = "{" + ", ".join(reversed(next_state)) + "}"
    expected = (1 << 24) | deadline
    lines += [f"assign ok = {bundle} == 26'h{expected:x};",
              f"assign wrong = {bundle} == 26'h{expected ^ 1:x};", "endmodule"]
    output.write_text("\n".join(lines) + "\n")
    print(f"{len(gates)} mapped gates; {len(free)} free inputs (24 deadline bits, {len(free - old_deadline)} other bits)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "candidate", "swaps", "gate_vcd", "rtl_vcd", "liberty", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    swaps = {name: (old, new) for name, old, new in map(str.split, args.swaps.read_text().splitlines())}
    if normalize(args.baseline.read_text(), swaps, False) != normalize(args.candidate.read_text(), swaps, True):
        raise ValueError("Cannot transfer the baseline snapshot to a differently connected candidate")
    if any(not BUFFER.fullmatch(cell) for pair in swaps.values() for cell in pair):
        raise ValueError("Expected buffer-only substitutions")
    deadline = rtl_capture(args.rtl_vcd)
    print(f"RTL: slot 0 accepts SAMPLE and loads deadline {deadline} at {ARM} ps")
    args.output.mkdir()
    miter = (args.output / "miter.v").resolve()
    build_miter(args.candidate, args.gate_vcd, deadline, miter)
    commands = [f'read_liberty -ignore_miss_func -ignore_miss_dir "{args.liberty.resolve()}"',
                'read_verilog miter.v', 'hierarchy -check -top capture_arm_miter',
                'proc', 'flatten', 'opt_clean', 'check -assert',
                'sat -verify -prove ok 1', 'sat -prove wrong 1']
    with (args.output / "proof.log").open("w") as log:
        subprocess.run(["yosys", "-p", "; ".join(commands)], cwd=args.output, stdout=log,
                       stderr=subprocess.STDOUT, timeout=120, check=True)
    log = (args.output / "proof.log").read_text()
    if "no model found: SUCCESS" not in log or "model found: FAIL" not in log:
        raise ValueError("Missing proof success or expected negative-control failure")
    print("SAT proof PASS; deliberately incorrect RTL deadline rejected.")


if __name__ == "__main__":
    main()
