# SPDX-License-Identifier: Apache-2.0

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_suite import FORMATS, i2c_program, pins_for
from models.benchmarks.i2c_fixture import I2CCase, I2CPeer, i2c_check
from models.benchmarks.run_encoded import words_to_bytes
from test import DONE, EMPTY, READ, STOP, PinHost, word16
from test_contention import reference, run_image


SCL, SDA = 6, 7
OWNERS = (1 << SCL) | (1 << SDA)
DATA = (0x96 << 8) | 0x4B
TIMING_CASES = (
    I2CCase('separate', False),
    I2CCase('separate', True),
    I2CCase('combined', False),
    I2CCase('combined', True),
)
TRANSFER_CASES = (
    I2CCase('separate', False),
    I2CCase('separate', True),
    I2CCase('combined', False),
    I2CCase('combined', True),
    I2CCase('nack-address', False),
    I2CCase('nack-address', True),
    I2CCase('nack-data', False),
    I2CCase('nack-data', True),
)


def make_bus(case):
    return Pins(pins_for({SCL: 'scl', SDA: 'sda'}, {'scl': 1, 'sda': 1}),
                open_drain=('scl', 'sda'), peer=I2CPeer(case))


def dut_trace(bus):
    return sorted((t, pin, level) for t, side, pin, level in bus.raw if side == 'dut')


def measure(bus):
    """Median SCL bit period and the shortest low and high phases, in clocks."""
    scl = [(t, level) for t, pin, level in sorted(bus.edges) if pin == 'scl']
    rises = [t for t, level in scl if level == 1]
    falls = [t for t, level in scl if level == 0]
    periods = sorted(b - a for a, b in zip(rises, rises[1:]))

    def following(times, t):
        return next((u for u in times if u > t), None)

    low = min(u - f for f in falls if (u := following(rises, f)) is not None)
    high = min(u - r for r in rises if (u := following(falls, r)) is not None)
    return periods[len(periods) // 2], low, high


async def exchange(host, case):
    """Run one case in the model and the wrapper, and compare the bus."""
    code, _ = assemble(i2c_program(case.fast, case.variant), formats=FORMATS)
    model, results = reference(code, (0,), make_bus(case), (OWNERS, 0), ((DATA,),), 0, 80_000)
    rtl = await run_image(host, code, (0,), (OWNERS, 0), ((DATA,),), make_bus(case), 0,
                          limit=80_000, open_drain=OWNERS)
    assert not rtl.read('core_faulted')
    assert sorted(rtl.captures) == sorted(model.capture_log), 'sample times differ'
    assert dut_trace(rtl.bus) == dut_trace(model.bus), 'pad trace differs'
    assert all(level in (0, None) for t, side, pin, level in rtl.bus.raw
               if side == 'dut' and pin in ('scl', 'sda')), 'the chip drove a line high'
    return rtl, results[0]


async def drain(host, words):
    for word in words:
        await host.command(READ, body=b'\0', returned=word16(word))
    await host.command(READ, EMPTY, body=b'\0')
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    assert host.pins == (0, 0)


async def case_run(host, case):
    rtl, words = await exchange(host, case)
    assert len(words) == 2 and words[-1] == 0, (case.name, words)

    errors, margin = i2c_check(rtl.bus, {'i2c_ok': [True], 'i2c_rx': words_to_bytes(words[:-1])}, case)
    assert not errors, (case.name, errors)
    assert margin is None or margin[0] >= 0

    period, low, high = measure(rtl.bus)
    rate = 60_000_000 / period
    band = (380_000, 400_000) if case.fast else (95_000, 100_000)
    assert band[0] <= rate <= band[1], (case.name, rate)

    await drain(host, words)
    host.dut._log.info('%s: %.1f kHz, SCL low/high %d/%d clocks, minimum table margin %s clocks',
                       case.name, rate / 1000, low, high, None if margin is None else margin[0])


async def transfer_run(host, case):
    rtl, words = await exchange(host, case)
    assert words, case.name
    ok = words[-1] == 0
    assert ok == (case.variant in ('separate', 'combined')), (case.name, words)
    rx = words_to_bytes(words[:-1]) if ok else []
    errors, _ = i2c_check(rtl.bus, {'i2c_ok': [ok], 'i2c_rx': rx}, case)
    assert not errors, (case.name, errors)
    await drain(host, words)
    host.dut._log.info('%s: %s, %d result words', case.name,
                       'success' if ok else 'reported failure', len(words))


@cocotb.test()
async def test_i2c_bus_timing(dut):
    """TEST-SYS-007: Standard and Fast mode timing with ideal pull-ups in both transaction shapes."""
    host = PinHost(dut)
    for case in TIMING_CASES:
        await case_run(host, case)


@cocotb.test()
async def test_i2c_transfers(dut):
    """TEST-SYS-008: Addressed write and read, ACK/NACK, and two injected target NACKs."""
    host = PinHost(dut)
    for case in TRANSFER_CASES:
        await transfer_run(host, case)
