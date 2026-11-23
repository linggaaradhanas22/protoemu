# SPDX-License-Identifier: Apache-2.0

from fractions import Fraction

import cocotb
from cocotb.triggers import Timer, ValueChange
from cocotb.utils import get_sim_time

from models.benchmarks.cycle import Pins
from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_suite import FORMATS, execute, pins_for, uart_rx_program, uart_tx_program
from models.benchmarks.spi_uart import UART_RATES, UART_RX, UART_TX, uart_stimulus, uart_tx_check
from test import DONE, EMPTY, OK, START, STOP, WRITE, PinHost, frame, word16


TX_PAD = 5
TX_MASK = 1 << TX_PAD
RX_MASK = 1 << 6
READN = 8
CYCLE_PS = Fraction(50_000, 3)


async def tx_case(dut, baud):
    nominal = Fraction(60_000_000, baud)
    lines = uart_tx_program(nominal, 'lsb')
    # Drive idle high before the first start; the TX pad is released at reset.
    assert lines[1] == ('save_now',)
    lines.insert(2, ('pad', TX_PAD, 1, 1, 16))
    payload = (len(UART_TX), *UART_TX)
    idle = pins_for({TX_PAD: 'uart_tx'}, {'uart_tx': 1})
    reference, *_ = execute(lines, payload, Pins(idle), 0)
    end = reference.run(60 * round(nominal), skip_idle=True)
    reference_edges = {t: level for t, pin, level in reference.bus.edges if pin == 'uart_tx'}
    first, idle_drive = min(reference_edges), min(t for t, side, pin, _ in reference.bus.raw
                                                 if side == 'dut' and pin == 'uart_tx')

    host = PinHost(dut)
    await host.reset()
    code, _ = assemble(lines, formats=FORMATS)
    await host.load_binary(code, (0,), (TX_MASK, 0))
    for word in payload:
        await host.command(WRITE, body=b'\0' + word16(word))
    assert host.pins == (0, 0)
    await host.request(START, close=False)
    await host.step(4, ui_in=1, uio_in=TX_MASK)
    assert host.pins == (0, 0)

    observed = Pins(idle)
    ref_level = 1
    last_drive = None
    for t in range(end + 1):
        await host.step()
        out, oe = host.pins
        ref_level = reference_edges.get(t, ref_level)
        expected = (TX_MASK * ref_level, TX_MASK) if t >= idle_drive else (0, 0)
        assert (out, oe) == expected, (baud, t, (out, oe), expected)
        drive = int(bool(out & TX_MASK)) if oe & TX_MASK else None
        if drive != last_drive:
            observed.apply(t, 'dut', {'uart_tx': drive})
            last_drive = drive

    errors, _ = uart_tx_check(observed, end, baud, first)
    assert not errors, (baud, errors)
    alternating = [t for t, _, _ in observed.edges[:31]]
    periods = [b - a for a, b in zip(alternating, alternating[1:])]
    worst = max(abs(t / nominal - 1) for t in periods)
    assert worst <= Fraction(1, 100)
    dut._log.info('%d baud: %d measured bit periods, %d..%d clocks, max error %.4f%%',
                  baud, len(periods), min(periods), max(periods), float(worst * 100))

    # The START reply waited while all five frames went out. DONE must hold TX high.
    await host.reply()
    assert host.pins == (TX_MASK, TX_MASK)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    assert host.pins == (0, 0)


@cocotb.test()
async def test_uart_tx_framing(dut):
    """TEST-SYS-004: Verify pin-level UART TX framing, bit order, and timing at each baud rate."""
    for baud in UART_RATES:
        await tx_case(dut, baud)


class RxHost(PinHost):
    """Keep the HDL clock running while Python waits for SPI or UART edges."""

    async def begin(self):
        self.epoch = get_sim_time('ps')
        self.dut.clock_enable.value = 1
        await Timer(1, unit='ps')

    def boundary(self, edge):
        return self.epoch + edge * 50_000 // 3 + 1

    async def step(self, n=1, **pins):
        assert n >= 0
        for name, value in pins.items():
            getattr(self.dut, name).value = value
        if n:
            self.edges += n
            await Timer(self.boundary(self.edges) - get_sim_time('ps'), unit='ps')

    async def sync(self):
        elapsed = get_sim_time('ps') - self.epoch
        edge = elapsed * 3 // 50_000 + 1
        await self.step(edge - self.edges)

    async def reset(self):
        await self.step(4, rst_n=0, ena=1, ui_in=1, uio_in=RX_MASK)
        assert self.pins == (0, 0) and not self.ready
        await self.step(120, rst_n=1)

    async def readn(self):
        await self.request(READN, b'\0\x04')
        await self.wait_reply()
        await self.step(self.guard, ui_in=0)

        async def read_bytes(n):
            result = bytearray()
            for _ in range(n):
                byte = 0
                for _ in range(8):
                    await self.step(self.half, ui_in=4)
                    byte = byte << 1 | bool(int(self.dut.uo_out.value) & self.MISO)
                    await self.step(self.half, ui_in=6)
                result.append(byte)
            return bytes(result)

        header = await read_bytes(3)
        size = int.from_bytes(header[1:], 'little')
        assert (header[0] == EMPTY and size == 0) or (header[0] == OK and size in (2, 4, 6, 8)), header
        body = await read_bytes(size)
        crc = await read_bytes(2)
        await self.step(self.guard, ui_in=0)
        await self.step(self.guard, ui_in=1)
        assert not self.ready and header + body + crc == frame(header[0], body)
        return [int.from_bytes(body[i:i + 2], 'little') for i in range(0, size, 2)]


async def receive_only(dut):
    while True:
        assert int(dut.uio_oe.value) == 0
        await ValueChange(dut.uio_oe)


async def uart_peer(dut, words, period_ps, delay_ps):
    bus = Pins({'uart_rx': 1})
    end, _ = uart_stimulus(bus, delay_ps, period_ps, words)
    elapsed = 0
    while bus.events:
        at = bus.events[0][0]
        tick = round(at)
        await Timer(tick - elapsed, unit='ps')
        bus.advance(at)
        dut.uio_in.value = RX_MASK * bus.level['uart_rx']
        elapsed = tick
    await Timer(round(end) - elapsed, unit='ps')


async def start_rx(host, baud, *, repeat=False):
    await host.reset()
    lines = uart_rx_program(Fraction(60_000_000, baud))
    if repeat:
        # Reload the next case's frame count after a successful group, not after a framing error.
        assert lines[-1] == ('halt',)
        lines = ['request_count', *lines[:-1], ('jump', 'request_count')]
    code, _ = assemble(lines, formats=FORMATS)
    await host.load_binary(code, (0,), (0, 0))
    await host.command(START)


@cocotb.test()
async def test_uart_rx_tolerance(dut):
    """TEST-SYS-005: Receive six consecutive frames at each baud, error and start phase."""
    fixture = dut.uart_rx_tb
    host = RxHost(fixture, half=4, guard=5)
    await host.begin()
    await host.reset()
    quiet = cocotb.start_soon(receive_only(fixture))
    phases = [round(CYCLE_PS * i / 16) for i in range(16)] + [-1, 1]
    for baud in UART_RATES:
        await start_rx(host, baud, repeat=True)
        for error in range(-4, 5):  # half-percentage-point units
            peer_period = Fraction(10**12 * 200, baud * (200 + error))
            for phase in phases:
                await host.command(WRITE, body=b'\0' + word16(len(UART_RX)))
                await uart_peer(fixture, UART_RX, peer_period, 8332 + phase)
                await host.sync()
                actual = await host.readn() + await host.readn()
                assert actual == list(UART_RX), (baud, error / 2, phase, actual)
                assert await host.readn() == []
        dut._log.info('%d baud: %d error/phase combinations passed', baud, 9 * len(phases))
    fixture.clock_enable.value = 0
    quiet.cancel()


@cocotb.test()
async def test_uart_rx_readn_stream(dut):
    """TEST-SYS-005: Drain a continuous 64-byte UART RX stream over 1 MHz SPI."""
    fixture = dut.uart_stream_tb
    host = RxHost(fixture)
    await host.begin()
    await start_rx(host, 115200)
    quiet = cocotb.start_soon(receive_only(fixture))
    payload = [(i * 73 + 37) & 0xff for i in range(64)]
    await host.command(WRITE, body=b'\0' + word16(len(payload)))

    async def watch_room():
        ready = fixture.chip.egress_ready
        while True:
            assert int(ready.value) & 1, 'context 0 egress filled while receiving'
            await ValueChange(ready)

    room = cocotb.start_soon(watch_room())
    source = cocotb.start_soon(uart_peer(fixture, payload, Fraction(10**12, 115200), 8333))
    await host.step(4 * 10 * 521)
    actual = []
    batches = []
    for _ in range(96):
        words = await host.readn()
        batches.append(len(words))
        actual.extend(words)
        assert actual == payload[:len(actual)], actual
        if len(actual) == len(payload):
            break
    await source
    await host.sync()
    assert actual == payload and 4 in batches
    assert await host.readn() == []
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    fixture.clock_enable.value = 0
    room.cancel()
    quiet.cancel()
    dut._log.info('Received 64 bytes without a full egress FIFO; READN batches: %s', batches)
