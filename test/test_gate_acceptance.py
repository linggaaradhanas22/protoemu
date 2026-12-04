# SPDX-License-Identifier: Apache-2.0

"""TEST-ACC-014: final gate-level acceptance through the external pins only."""

import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.i2c_fixture import I2CCase, I2CPeer, i2c_check
from models.benchmarks.run_encoded import words_to_bytes
from models.benchmarks.spi_uart import (RX as SPI_RX, TX as SPI_TX, UART_RX, UART_TX,
                                        SPIPeer, spi_check, uart_stimulus, uart_tx_check)
from test import DONE, EMPTY, OK, READ, START, STOP, WRITE, PinHost, word16


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'test' / 'sim_build' / 'acceptance'
SPI_WORD = int.from_bytes(bytes(SPI_TX), 'big')
SPI_REPLY = int.from_bytes(bytes(SPI_RX), 'big')
CTX0 = b'\0'


def image(name):
    manifest = json.loads((OUT / f'{name}.json').read_text())
    words = [int(line, 16) for line in (OUT / f'{name}.hex').read_text().split()]
    assert len(words) == manifest['count']
    code = b''.join(word.to_bytes(3, 'little') for word in words)
    return code, tuple(manifest['entries']), tuple(manifest['owners']), manifest['open_drain']


def pins(names, idle):
    pads = {i: names.get(i, f'unused{i}') for i in range(8)}
    return Pins({pads[i]: idle.get(pads[i], 0) for i in range(8)})


class Bench:
    """Apply peer stimuli and record the pads without reading internal state."""

    def __init__(self, host, bus):
        self.host, self.bus = host, bus
        self.prev = (0, 0)

    async def step(self, t):
        self.bus.advance(t)
        levels = sum(self.bus.level[pin] << i for i, pin in enumerate(self.bus.idle))
        await self.host.step(uio_in=levels)
        value, oe = self.host.pins
        changed = (self.prev[1] ^ oe) | ((self.prev[0] ^ value) & oe)
        if changed:
            self.bus.apply(t, 'dut', {pin: ((value >> i) & 1) if oe & (1 << i) else None
                                      for i, pin in enumerate(self.bus.idle) if changed & (1 << i)})
        self.prev = value, oe

    async def run(self, limit, start=0):
        for t in range(start, limit):
            await self.step(t)


async def begin(host, name, bus, *, ingress=(), open_drain=None):
    code, entries, owners, drain = image(name)
    await host.reset()
    await host.load_binary(code, entries, owners, drain if open_drain is None else open_drain)
    for word in ingress:
        await host.command(WRITE, body=CTX0 + word16(word))
    await host.request(START, close=False)
    bench = Bench(host, bus)
    # Raise the deselect line to close the START frame, then run the launch edges.
    host.dut.ui_in.value = 1
    await bench.run(4)
    return bench


async def uart_tx(host):
    bound = 60_000
    bus = pins({5: 'uart_tx'}, {'uart_tx': 1})
    bench = await begin(host, 'uart_tx_115200', bus, ingress=(len(UART_TX), *UART_TX))
    await bench.run(bound, start=4)
    await host.reply()
    assert host.pins == (1 << 5, 1 << 5), 'DONE did not hold the last UART level'

    sample = Pins({'uart_tx': 1})
    for t, side, pin, value in bus.raw:
        if side == 'dut' and pin == 'uart_tx':
            sample.apply(t, 'dut', {'uart_tx': value})
    first = min(t for t, side, pin, _ in bus.raw if side == 'dut' and pin == 'uart_tx')
    errors, _ = uart_tx_check(sample, bound, 115200, first)
    assert not errors, errors
    await host.command(READ, EMPTY, body=CTX0)
    return bus


async def spi(host):
    bus = pins({0: 'cs', 1: 'mosi', 2: 'miso', 3: 'sclk'}, {'cs': 1})
    bus.peer = SPIPeer(0, 30)
    bench = await begin(host, 'spi_mode0_1mhz', bus, ingress=(SPI_WORD,))
    await bench.run(3_000, start=4)
    await host.reply()
    await host.command(READ, body=CTX0, returned=word16(SPI_REPLY))
    await host.command(READ, EMPTY, body=CTX0)
    starts = [t for t, pin, level in bus.edges if pin == 'cs' and level == 0]
    errors, _, _ = spi_check(bus, words_to_bytes([SPI_REPLY]), 0, 30, starts)
    assert not errors, errors
    return bus


async def i2c(host):
    case = I2CCase('combined', True)
    bus = pins({6: 'scl', 7: 'sda'}, {'scl': 1, 'sda': 1})
    bus.open_drain = {'scl', 'sda'}
    bus.peer = I2CPeer(case)
    bench = await begin(host, 'i2c_fast_combined', bus, ingress=(0x964B,), open_drain=0xC0)
    await bench.run(80_000, start=4)
    await host.reply()
    status, body = await host.read_command(READ, CTX0)
    assert status == OK and int.from_bytes(body, 'little') == 0x3AD2
    await host.command(READ, body=CTX0, returned=word16(0))
    errors, _ = i2c_check(bus, {'i2c_ok': [True], 'i2c_rx': words_to_bytes([0x3AD2])}, case)
    assert not errors, errors
    assert all(level in (0, None) for t, side, pin, level in bus.raw
               if side == 'dut' and pin in ('scl', 'sda')), 'the chip drove a line high'
    await host.command(READ, EMPTY, body=CTX0)
    return bus


async def uart_rx(host):
    period = Fraction(60_000_000, 115200)
    bus = pins({6: 'uart_rx'}, {'uart_rx': 1})
    end, _ = uart_stimulus(bus, 2_000 + Fraction(1, 2), period, UART_RX)
    bench = await begin(host, 'uart_rx_115200', bus, ingress=(len(UART_RX),))
    await bench.run(int(end) + 20_000, start=4)
    await host.reply()
    for byte in UART_RX:
        await host.command(READ, body=CTX0, returned=word16(byte))
    await host.command(READ, EMPTY, body=CTX0)
    return bus


@cocotb.test()
async def test_final_gate_level_regression(dut):
    """TEST-ACC-014: load, run and reload released images on the final netlist."""
    shutil.rmtree(OUT, ignore_errors=True)
    result = subprocess.run([sys.executable, str(ROOT / 'sw' / 'build.py'), '--out', str(OUT)],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    expected = {'uart_tx_115200', 'uart_rx_115200', 'spi_mode0_1mhz', 'i2c_fast_combined'}
    assert expected <= {path.stem for path in OUT.glob('*.hex')}

    host = PinHost(dut)
    # Power-up reset: every output must be known and released.
    await host.reset()
    await uart_tx(host)
    dut._log.info('UART TX case passed; resetting with the transmit pad held')
    # Reset with a pad held at DONE, then load a different image on the same instance.
    await host.reset()
    await spi(host)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    dut._log.info('SPI case passed')
    await i2c(host)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    dut._log.info('I2C case passed')
    await uart_rx(host)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    dut._log.info('UART RX case passed')
    assert host.pins == (0, 0)
