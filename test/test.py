# SPDX-License-Identifier: Apache-2.0

from binascii import crc_hqx

import cocotb
from cocotb.triggers import Timer


# Draft transport and ISA values. These fixtures do not freeze either encoding.
BEGIN, DATA, COMMIT, START, STOP, WRITE, READ = range(1, 8)
OK, COMPLETE, BAD, STATE, FULL, EMPTY = range(6)
HALTED, RUNNING, DONE, FAULTED = range(4)
HALT, RET, SAVE_NOW = 0, 8, 15


def frame(code, body=b''):
    payload = bytes([code]) + len(body).to_bytes(2, 'little') + body
    return payload + word16(crc_hqx(payload, 0xffff))


def bits(data):
    return [byte >> bit & 1 for byte in data for bit in range(7, -1, -1)]


def word16(value):
    return value.to_bytes(2, 'little')


def image(words):
    return b''.join(word.to_bytes(3, 'little') for word in words)


def pad(pin, delay, value=1):
    return 18 | pin << 5 | value << 8 | 1 << 9 | delay << 10


def edge_save(pin):
    return 25 | pin << 5 | 1 << 8  # rising edge


class PinHost:
    READY = 0x10
    MISO = 0x08

    def __init__(self, dut, half=30, guard=120):
        self.dut = dut
        self.half = half
        self.guard = guard
        self.edges = 0

    @property
    def pins(self):
        return int(self.dut.uio_out.value), int(self.dut.uio_oe.value)

    @property
    def ready(self):
        return bool(int(self.dut.uo_out.value) & self.READY)

    async def step(self, n=1, **pins):
        assert n >= 0
        for pin, value in pins.items():
            getattr(self.dut, pin).value = value
        for _ in range(n):
            # Average period is 16.6667 ns, with 1 ps simulation resolution.
            await Timer(8333, unit='ps')
            self.dut.clk.value = 1
            await Timer(8333 + (self.edges % 3 != 0), unit='ps')
            self.dut.clk.value = 0
            self.edges += 1

    async def reset(self):
        self.dut.clk.value = 0
        await self.step(4, rst_n=0, ena=1, ui_in=1, uio_in=0)
        assert self.pins == (0, 0) and not self.ready
        await self.step(120, rst_n=1)

    async def transfer(self, stream, *, close=True):
        await self.step(self.guard, ui_in=0)
        incoming = []
        for bit in stream:
            await self.step(self.half, ui_in=bit << 2)
            incoming.append(int(bool(int(self.dut.uo_out.value) & self.MISO)))
            await self.step(self.half, ui_in=2 | bit << 2)
        await self.step(self.guard, ui_in=0)
        if close:
            await self.step(self.guard, ui_in=1)
        return incoming

    async def request(self, op, body=b'', *, close=True):
        assert not self.ready
        incoming = await self.transfer(bits(frame(op, body)), close=close)
        assert not any(incoming), 'MISO drove data during a request'

    async def wait_reply(self):
        for _ in range(24):
            if self.ready:
                return
            await self.step()
        raise AssertionError('READY did not assert')

    async def reply(self, code=OK, body=b''):
        await self.wait_reply()
        expected = bits(frame(code, body))
        assert await self.transfer([1] * len(expected)) == expected
        assert not self.ready, 'READY did not clear after an exact reply'

    async def command(self, op, response=OK, *, body=b'', returned=b''):
        await self.request(op, body)
        await self.reply(response, returned)

    async def read_command(self, op=READ, body=b''):
        """Return (status, body) for a command whose reply content is not known in advance."""
        await self.request(op, body)
        await self.wait_reply()
        await self.step(self.guard, ui_in=0)

        async def read_byte():
            value = 0
            for _ in range(8):
                await self.step(self.half, ui_in=4)
                value = value << 1 | bool(int(self.dut.uo_out.value) & self.MISO)
                await self.step(self.half, ui_in=6)
            return value

        status = await read_byte()
        low, high = await read_byte(), await read_byte()
        payload = bytes([await read_byte() for _ in range(low | high << 8)])
        crc = bytes([await read_byte(), await read_byte()])
        await self.step(self.guard, ui_in=0)
        await self.step(self.guard, ui_in=1)
        assert not self.ready
        assert bytes([status, low, high]) + payload + crc == frame(status, payload)
        return status, payload

    async def load(self, words, *, entry1=0, owner0=1, owner1=0):
        await self.load_binary(image(words), (0, entry1) if entry1 else (0,), (owner0, owner1))

    async def load_binary(self, code, entries, owners, open_drain=0):
        assert len(code) % 3 == 0 and 1 <= len(entries) <= 2
        entry0, entry1 = (*entries, 0)[:2]
        cfg = bytes((len(code) // 3, (1 << len(entries)) - 1, entry0, entry1, *owners, open_drain))
        await self.command(BEGIN, body=cfg)
        await self.command(DATA, body=code)
        await self.command(COMMIT, COMPLETE)


@cocotb.test()
async def test_pin_load_run_smoke(dut):
    """TEST-INT-002: Pin-only load, capture, payload echo and stop at nominal SPI rate."""
    host = PinHost(dut)
    await host.reset()
    await host.load([edge_save(1), pad(0, 12), 23 | 1 << 5, 24 | 1 << 5, HALT])
    await host.command(WRITE, body=b'\0' + word16(0x926b))
    assert host.pins == (0, 0)
    await host.command(START)
    assert host.pins == (0, 0)

    # Two synchronizer edges and one observation edge, then the programmed offset.
    await host.step(14, uio_in=2)
    assert host.pins == (0, 0)
    await host.step()
    assert host.pins == (1, 1)
    await host.command(READ, body=b'\0', returned=word16(0x926b))
    assert host.pins == (1, 1), 'DONE did not hold the last pad drive'
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    assert host.pins == (0, 0)
