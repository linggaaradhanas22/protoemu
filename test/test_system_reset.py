# SPDX-License-Identifier: Apache-2.0

import cocotb

from models.benchmarks.cycle import Out, Sample
from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_suite import FORMATS
from models.benchmarks.g4_timing import Edge
from models.benchmarks.test_g4_stop import queue_then_halt
from test import DONE, EMPTY, READ, START, STATE, STOP, WRITE, PinHost, bits, frame, word16
from test_system_pins import PinMatrix, reference


CTX0 = b'\0'


class ResetHost(PinHost):
    def __init__(self, dut):
        super().__init__(dut)
        self.record = False
        self.trace = []

    async def step(self, n=1, **pins):
        if not self.record:
            await super().step(n, **pins)
            return
        for i in range(n):
            await super().step(1, **(pins if i == 0 else {}))
            self.trace.append((int(self.dut.uo_out.value), *self.pins))

    async def load_program(self, lines, owners):
        code, _ = assemble(lines, formats=FORMATS)
        await self.load_binary(code, (0,), (owners, 0))

    async def reset_and_replay(self):
        self.record = False
        self.trace.clear()
        self.dut.clk.value = 0
        await self.step(3, rst_n=0, ena=1, ui_in=1, uio_in=0)
        self.record = True
        await self.step()
        assert self.trace == [(0, 0, 0)], 'pins must be known and released at reset edge four'
        await self.step(120, rst_n=1)

        # Reject the old image, then exercise both pads and the host path with a new one.
        await self.command(START, STATE)
        await self.load_program([
            ('edge_save', 3, 1), ('pad', 1, 1, 1, 32), ('host_get', 1), ('host_put', 1), ('halt',),
        ], 2)
        await self.command(START)
        await self.step(34, uio_in=8)
        assert self.pins == (0, 0)
        await self.step()
        assert self.pins == (2, 2)
        await self.command(READ, EMPTY, body=CTX0)
        await self.command(WRITE, body=CTX0 + word16(0xb35a))
        await self.command(READ, body=CTX0, returned=word16(0xb35a))
        await self.command(READ, EMPTY, body=CTX0)
        await self.command(STOP, returned=bytes((DONE, 0, 0, 0)))
        assert self.pins == (0, 0)
        self.record = False
        return self.trace.copy()


async def warm_done(host):
    await host.reset()
    await host.load_program([
        ('save_now',), ('pad', 0, 1, 1, 24), ('set', 1, 0x5555), ('host_put', 1), ('halt',),
    ], 1)
    await host.command(WRITE, body=CTX0 + word16(0x1234))
    await host.command(START)
    await host.request(READ, CTX0)
    await host.wait_reply()
    assert host.pins == (1, 1) and host.ready  # Held output and a reply still pending.


async def warm_running(host):
    await host.reset()
    await host.load_program([
        ('save_now',), ('pad', 2, 0, 1, 24), ('addoff', 12_000), ('pad', 2, 1, 1, 24),
        ('edge_save', 5, 1), ('halt',),
    ], 4)
    await host.command(WRITE, body=CTX0 + word16(0xfedc))
    await host.command(START)
    await host.transfer(bits(frame(READ, CTX0))[:11], close=False)
    assert host.pins == (0, 4) and not host.ready  # Queued drive, armed capture and partial request.


@cocotb.test()
async def test_reset_state_independence(dut):
    """TEST-SYS-002: Compare external behavior after cold and two warm resets."""
    cold = await ResetHost(dut.cold_reset_tb).reset_and_replay()
    warm = ResetHost(dut)
    for prepare in (warm_done, warm_running):
        await prepare(warm)
        replay = await warm.reset_and_replay()
        assert len(replay) == len(cold), f'{prepare.__name__}: different host transaction duration'
        for edge, (before, after) in enumerate(zip(cold, replay), start=4):
            assert before == after, (prepare.__name__, edge, before, after)


@cocotb.test()
async def test_reload_without_retained_state(dut):
    """TEST-SYS-003: Run a different image on an untouched instance after power loss."""
    first = PinMatrix(dut)
    model_a = reference(queue_then_halt([(25, {'p0': 1})]), 1, limit=64)
    await first.start_image([
        ('save_now',), ('pad', 0, 1, 1, 24), ('set', 1, 0xa135), ('host_put', 1), ('halt',),
    ], 1, model_a)
    await first.reply()
    assert first.pins == (0x01, 0x01)
    await first.request(READ, CTX0)
    assert first.ready  # Leave the image, a reply and a driven pad behind.

    fresh = dut.fresh_reload_tb
    assert not fresh.clk.value.is_resolvable and not fresh.rst_n.value.is_resolvable
    second = PinMatrix(fresh)
    rising = 12

    def program_b():
        stamp = yield Edge('p3', 1)
        yield Sample(stamp + 16, 'p3')
        yield Out(stamp + 32, {'p6': 0})
        yield Out(stamp + 64, {'p6': None, 'p5': 1})

    model_b = reference(program_b(), 0x60, pullups=0x40,
                        stimulus=[(rising, {'p3': 1})], limit=128)
    await second.start_image([
        ('edge_save', 3, 1), ('cap', 3, 1, 0, 16), ('pad', 6, 0, 1, 32),
        ('pad2', 6, 1, 1, 5, 1, 1, 64), ('host_put', 1), ('halt',),
    ], 0x60, model_b, pullups=0x40, stimulus={rising: 0x08})
    await second.reply()
    assert second.pins == (0x20, 0x20)
    ((_, _, bit),) = model_b.samples
    assert bit == 1
    await second.command(READ, body=CTX0, returned=word16(bit))
    await second.command(READ, EMPTY, body=CTX0)
    assert first.pins == (0x01, 0x01) and first.ready
