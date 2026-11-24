# SPDX-License-Identifier: Apache-2.0

"""TEST-SYS-011: build the released examples from source and load them."""

import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.i2c_fixture import I2CCase, I2CPeer, i2c_check
from models.benchmarks.run_encoded import words_to_bytes
from models.benchmarks.spi_uart import (RX as SPI_RX, TX as SPI_TX, UART_RX, SPIPeer,
                                        spi_check, uart_stimulus, uart_tx_check)
from test import DONE, EMPTY, OK, READ, START, STOP, WRITE, PinHost, word16
from test_contention import run_image


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'test' / 'sim_build' / 'toolchain'
CTX0, CTX1 = b'\0', b'\1'
SPI_WORD = int.from_bytes(bytes(SPI_TX), 'big')
SPI_REPLY = int.from_bytes(bytes(SPI_RX), 'big')


def image(name):
    manifest = json.loads((OUT / f'{name}.json').read_text())
    words = [int(line, 16) for line in (OUT / f'{name}.hex').read_text().split()]
    assert len(words) == manifest['count']
    code = b''.join(word.to_bytes(3, 'little') for word in words)
    return code, tuple(manifest['entries']), tuple(manifest['owners']), manifest['open_drain']


def pins(names, idle):
    pads = {i: names.get(i, f'unused{i}') for i in range(8)}
    return Pins({pads[i]: idle.get(pads[i], 0) for i in range(8)})


async def uart_tx_case(host):
    code, entries, owners, drain = image('uart_tx_115200')
    payload = (5, 0x55, 0x55, 0x55, 0x80, 0x01)
    bus = pins({5: 'uart_tx'}, {'uart_tx': 1})
    rtl = await run_image(host, code, entries, owners, (payload,), bus, 0, limit=60_000,
                          open_drain=drain)
    assert not rtl.read('core_faulted')
    sample = Pins({'uart_tx': 1})
    level = None
    for t, side, pin, value in bus.raw:
        if side == 'dut' and pin == 'uart_tx':
            sample.apply(t, 'dut', {'uart_tx': value})
    edges = [t for t, name, _ in sample.edges if name == 'uart_tx']
    errors, _ = uart_tx_check(sample, rtl.end, 115200, edges[0] if edges else None)
    assert not errors, errors
    await host.command(READ, EMPTY, body=CTX0)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))


async def uart_rx_case(host):
    code, entries, owners, drain = image('uart_rx_115200')
    bus = pins({6: 'uart_rx'}, {'uart_rx': 1})
    period = Fraction(60_000_000, 115200)
    uart_stimulus(bus, 2000 + Fraction(1, 2), period, UART_RX)
    rtl = await run_image(host, code, entries, owners, ((len(UART_RX),),), bus, 0,
                          limit=int(40 * 10 * period) + 5_000, open_drain=drain)
    assert not rtl.read('core_faulted')
    for byte in UART_RX:
        await host.command(READ, body=CTX0, returned=word16(byte))
    await host.command(READ, EMPTY, body=CTX0)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))


async def spi_case(host):
    code, entries, owners, drain = image('spi_mode0_1mhz')
    bus = pins({0: 'cs', 1: 'mosi', 2: 'miso', 3: 'sclk'}, {'cs': 1})
    bus.peer = SPIPeer(0, 30)
    rtl = await run_image(host, code, entries, owners, ((SPI_WORD,),), bus, 0, limit=3_000,
                          open_drain=drain)
    assert not rtl.read('core_faulted')
    await host.command(READ, body=CTX0, returned=word16(SPI_REPLY))
    await host.command(READ, EMPTY, body=CTX0)
    starts = [t for t, pin, level in bus.edges if pin == 'cs' and level == 0]
    errors, _, _ = spi_check(bus, words_to_bytes([SPI_REPLY]), 0, 30, starts)
    assert not errors, errors
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))


async def i2c_case(host):
    code, entries, owners, drain = image('i2c_fast_combined')
    case = I2CCase('combined', True)
    bus = pins({6: 'scl', 7: 'sda'}, {'scl': 1, 'sda': 1})
    bus.open_drain = {'scl', 'sda'}
    bus.peer = I2CPeer(case)
    rtl = await run_image(host, code, entries, owners, ((0x964B,),), bus, 0, limit=80_000,
                          open_drain=drain)
    assert not rtl.read('core_faulted')
    status, body = await host.read_command(READ, CTX0)
    assert status == OK and int.from_bytes(body, 'little') == 0x3AD2
    await host.command(READ, body=CTX0, returned=word16(0))
    errors, _ = i2c_check(bus, {'i2c_ok': [True], 'i2c_rx': words_to_bytes([0x3AD2])}, case)
    assert not errors, errors
    await host.command(READ, EMPTY, body=CTX0)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))


@cocotb.test()
async def test_baseline_examples_from_source(dut):
    """TEST-SYS-011: Build the released examples and load each one through the loader."""
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.rmtree(ROOT / 'sw' / 'build', ignore_errors=True)
    result = subprocess.run([sys.executable, str(ROOT / 'sw' / 'build.py'), '--out', str(OUT)],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    expected = {'uart_tx_115200', 'uart_rx_115200', 'spi_mode0_1mhz', 'i2c_fast_combined',
                'ws2812', 'onewire', 'rc5', 'ps2_receive'}
    assert {path.stem for path in OUT.glob('*.hex')} == expected

    host = PinHost(dut)
    for case in (uart_tx_case, uart_rx_case, spi_case, i2c_case):
        await case(host)
        dut._log.info('%s: built image ran through the loader', case.__name__)
