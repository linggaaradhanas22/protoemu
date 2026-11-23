# SPDX-License-Identifier: Apache-2.0

import cocotb

from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_suite import FORMATS
from test import DONE, EMPTY, READ, START, STATE, STOP, WRITE, PinHost, bits, frame, word16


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
