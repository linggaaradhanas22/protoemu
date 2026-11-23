# SPDX-License-Identifier: Apache-2.0

import cocotb

from models.benchmarks.cycle import Out, Pins, Sample
from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_stop import stop_class
from models.benchmarks.g4_suite import FORMATS
from models.benchmarks.g4_timing import Edge, TimingProbe
from models.benchmarks.test_g4_stop import queue_then_fault, queue_then_halt
from test import DONE, EMPTY, FAULTED, READ, RUNNING, START, STOP, PinHost, word16


PADS = tuple(f'p{i}' for i in range(8))
BAD_STACK, BAD_DRIVE = 3, 5
CTX0 = b'\0'


def reference(program, owners, *, pullups=0, stimulus=(), safe=None, limit):
    idle = {pad: pullups >> i & 1 for i, pad in enumerate(PADS)}
    bus = Pins(idle, open_drain=[pad for pad, bit in idle.items() if bit])
    for at, changes in stimulus:
        bus.external(at, changes)
    model = stop_class(TimingProbe)([program], bus, [{pad for i, pad in enumerate(PADS) if owners >> i & 1}])
    model.safe_at = safe
    model.run(limit)
    return model


class PinMatrix(PinHost):
    """Drive and observe only the top-level ports. Released test outputs write zero."""

    def __init__(self, dut, **kwargs):
        super().__init__(dut, **kwargs)
        self.spi = 1
        self.pullups = self.peer = 0
        self.origin = None
        self.reference_writes = {}
        self.stimulus = {}
        self.observed = (0, 0)
        self.expected = (0, 0)

    async def step(self, n=1, **pins):
        assert n >= 0
        self.spi = pins.pop('ui_in', self.spi)
        idle = pins.pop('uio_in', 0)  # PinHost.reset passes the default idle level.
        assert idle == 0
        for signal, value in pins.items():
            getattr(self.dut, signal).value = value
        for _ in range(n):
            # Change every unused input, also during SPI setup, clocks and replies.
            noise = (self.edges & 0x1f) << 3
            t = self.edges + 1 - self.origin if self.origin is not None else None
            if t in self.stimulus:
                self.peer = self.stimulus[t]
            out, oe = self.observed
            levels = (out & oe) | ((self.peer | self.pullups) & ~oe)
            await super().step(ui_in=self.spi | noise, uio_in=levels)
            if t in self.reference_writes:
                self.expected = self.reference_writes[t]
            self.observed = self.pins
            assert self.observed == self.expected, (self.edges, t, self.observed, self.expected)
            assert not int(self.dut.uo_out.value) & 0xe7, 'unused dedicated output went high'

    async def start_image(self, lines, owners, model, *, pullups=0, stimulus=None):
        await self.reset()
        self.pullups = pullups
        code, _ = assemble(lines, formats=FORMATS)
        await self.load_binary(code, (0,), (owners, 0), pullups)
        assert self.pins == (0, 0)
        await self.request(START, close=False)
        await self.step(4, ui_in=1)
        # External CS closes at the third edge; the fourth edge launches the core.
        self.origin = self.edges + 1
        self.stimulus = {} if stimulus is None else stimulus
        out = oe = 0
        for t, source, pad, level in model.bus.raw:
            if source != 'dut':
                continue
            bit = 1 << PADS.index(pad)
            out = (out & ~bit) | (bit if level == 1 else 0)
            oe = (oe & ~bit) | (bit if level is not None else 0)
            self.reference_writes[t] = (out, oe)

    async def until(self, t):
        await self.step(self.origin + t - self.edges)

    async def close_stop(self, safe):
        await self.request(STOP, close=False)
        await self.until(safe - 4)
        await self.step(3, ui_in=1)
        assert not self.ready, 'STOP acknowledged before its safe edge'
        await self.step()


async def rotate_pads(dut, sampled):
    push, drain = (sampled + 1) % 8, (sampled + 2) % 8
    s, p, d = (PADS[i] for i in (sampled, push, drain))
    owners, pullups = (1 << push) | (1 << drain), 1 << drain
    first, fall, second = 12, 29, 182

    def program():
        stamp = yield Edge(s, 1)
        yield Sample(stamp + 16, s)
        yield Sample(stamp + 32, s)
        yield Out(stamp + 48, {p: 0, d: 0})
        yield Out(stamp + 72, {p: 1, d: None})
        yield Out(stamp + 96, {p: None, d: 0})
        yield Out(stamp + 128, {d: None})
        stamp = yield Edge(s, 1)
        yield Out(stamp + 32, {s: 1})  # This pair of owners does not include s.

    model = reference(program(), owners, pullups=pullups, limit=240,
                      stimulus=[(first, {s: 1}), (fall, {s: 0}), (second, {s: 1})])
    assert model.fault is not None and 'mask' in model.fault[2]
    assert model.samples == [(first + 18, s, 1), (first + 34, s, 0)]
    sample_word = sum(bit << (1 - i) for i, (_, _, bit) in enumerate(model.samples))
    lines = [
        ('edge_save', sampled, 1), ('cap', sampled, 1, 1, 16), ('cap', sampled, 1, 1, 32),
        ('pad2', push, 0, 1, drain, 0, 1, 48), ('pad2', push, 1, 1, drain, 1, 1, 72),
        ('pad2', push, 0, 0, drain, 0, 1, 96), ('pad', drain, 0, 0, 128),
        ('host_put', 1), ('edge_save', sampled, 1), ('pad', sampled, 1, 1, 32), ('halt',),
    ]
    host = PinMatrix(dut)  # Nominal 1 MHz host SPI throughout the matrix.
    await host.start_image(lines, owners, model, pullups=pullups,
                           stimulus={first: 1 << sampled, fall: 0, second: 1 << sampled})
    await host.until(second + 40)
    await host.reply()
    await host.command(READ, body=CTX0, returned=word16(sample_word))
    await host.command(READ, EMPTY, body=CTX0)
    await host.command(STOP, returned=bytes((FAULTED, 0, len(lines) - 2, BAD_DRIVE)))


async def release_edge(dut, event):
    f = 1025
    drives = [(25, {'p0': 1}), (f, {'p1': 1}), (f + 1, {'p2': 1})]
    program = queue_then_fault(f, drives) if event == 'fault' else queue_then_halt(drives)
    model = reference(program, 7, safe=None if event == 'fault' else f, limit=f + 4)
    assert model.stopped_at == f + (event == 'fault')
    assert [t for t, _ in model.retired] == ([25, f] if event == 'fault' else [25])
    lines = [('save_now',), ('pad', 0, 1, 1, 24), ('addoff', f - 1 - 128),
             ('pad', 1, 1, 1, 128), ('pad', 2, 1, 1, 129)]
    lines += [('fence', 126), ('ret',)] if event == 'fault' else [('halt',)]
    host = PinMatrix(dut, half=4, guard=5)
    await host.start_image(lines, 7, model)
    await host.reply()
    if event == 'stop':
        await host.close_stop(f)
    elif event == 'reset':
        await host.until(f - 1)
        await host.step(rst_n=0)
    elif event == 'deselect':
        await host.until(f - 3)
        await host.step(3, ena=0)
    await host.until(f + 6)
    if event == 'stop':
        await host.reply(body=bytes((RUNNING, 0, 0, 0)))
    elif event == 'fault':
        await host.command(STOP, returned=bytes((FAULTED, 0, len(lines) - 1, BAD_STACK)))
    else:
        assert not host.ready


async def done_hold(dut):
    stop_at = 1600
    value, pullups = 0xa5, 0x18
    levels = {pin: value >> i & 1 for i, pin in enumerate(PADS)}
    model = reference(queue_then_halt([(25, levels)]), 0xff, pullups=pullups, safe=stop_at, limit=stop_at)
    host = PinMatrix(dut, half=4, guard=5)
    await host.start_image([('save_now',), ('set', 1, value << 8 | 0xff), ('drivev', 1, 0xff, 24), ('halt',)],
                           0xff, model, pullups=pullups)
    await host.reply()
    await host.command(READ, EMPTY, body=CTX0)
    assert host.pins == (value, 0xff)
    await host.close_stop(stop_at)
    await host.reply(body=bytes((DONE, 0, 0, 0)))


@cocotb.test()
async def test_external_pin_interface(dut):
    """TEST-SYS-014: Check the dedicated link, all eight pads, and pin release timing."""
    for pin in range(8):
        await rotate_pads(dut, pin)
    for event in ('reset', 'deselect', 'stop', 'fault'):
        await release_edge(dut, event)
    await done_hold(dut)
