"""Generate a core equivalence miter with all non-reset inputs shared."""

import re
from pathlib import Path


def ports(text):
    header = re.search(r"\bmodule \w+ \((.*?)\);", text, re.S)[1]
    for line in header.splitlines():
        if not line.strip():
            continue
        direction, width, names = re.fullmatch(
            r"\s*(input|output)\s+(?:wire|reg)\s+(?:(\[\d+:\d+\])\s+)?(\w+(?:, \w+)*),?\s*", line
        ).groups()
        for name in names.split(", "):
            yield direction, width or "", name


def equal(names, index=""):
    return "\n".join(f"    assert (a.{n}{index} == b.{n}{index});" for n in names.split())


gold = list(ports(Path("parent.v").read_text()))
assert gold == list(ports(Path("candidate.v").read_text())), "core port lists differ"
inputs = [(width, name) for direction, width, name in gold if direction == "input" and name != "rst_n"]
outputs = [(width, name) for direction, width, name in gold if direction == "output"]

print("module core_miter(input wire run_rst_n, " + ", ".join(f"input wire {w} {n}" for w, n in inputs) + ");")
print("""
reg sampled_reset = 0;
always @(posedge clk) sampled_reset <= 1;
wire rst_n = sampled_reset && run_rst_n;
""")
for module, instance in [("parent", "a"), ("candidate", "b")]:
    for width, name in outputs:
        print(f"wire {width} {instance}_{name};")
    print(f"{module} {instance} (" + ", ".join(
        f".{name}({instance + '_' if direction == 'output' else ''}{name})" for direction, _, name in gold
    ) + ");")

print("always @(posedge clk) if (sampled_reset) begin")
for _, name in outputs:
    if name in {"drive_deadline", "drive_mask", "drive_value", "drive_oe"}:
        guard = "if (a_drive_valid) "
    elif name == "egress_word":
        guard = "if (|a_egress_push) "
    else:
        guard = ""
    print(f"    {guard}assert (a_{name} == b_{name});")
print(equal("started active fault_pending fetch_live fetch_ctx fetch_overflow redirect rr_next stamp_valid guard_open"))
print("    if (a.fetch_live) assert (a.wait_kind[a.fetch_ctx] == 0);")
print("end")

print("for (genvar i = 0; i < 16; i++) begin")
print("  always @(posedge clk) if (sampled_reset) begin")
print(equal("regs", "[i]"))
print("  end\nend")

print("for (genvar i = 0; i < 2; i++) begin")
print("  always @(posedge clk) if (sampled_reset) begin")
print(equal("pc ret0 ret1 depth saved_stamp wait_kind", "[i]"))
print("    if (a.wait_kind[i] != 0) begin")
print(equal("wait_rd wait_op wait_mode wait_target wait_mask wait_value wait_oe wait_word", "[i]"))
print("    end")
print("    if (a.wait_kind[i] == 1) assert (a.pending_future[i] == b.pending_future[i]);")
print("    if (a.wait_kind[i] == 5) assert (a.guard_hit[i] == b.guard_hit[i]);")
print("  end\nend\nendmodule")
