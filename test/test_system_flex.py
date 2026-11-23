# SPDX-License-Identifier: Apache-2.0

"""TEST-SYS-013: WS2812, 1-Wire and RC5 through the real loader at 60 MHz."""

from types import SimpleNamespace

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.flex import (PIXELS, ROM, OneWirePeer, onewire_check, rc5_check,
                                    rc5_stimulus, ws_check)
from models.benchmarks.g4_edges import build as rc5_build, fields
from models.benchmarks.g4_isa import MASK, assemble
from models.benchmarks.g4_suite import FORMATS, onewire_program, pins_for, ws_program
from test import DONE, EMPTY, OK, READ, STOP, PinHost, word16
from test_contention import reference, run_image


CTX0 = b'\0'


def ws_bus():
    return Pins(pins_for({0: 'ws'}, {}))


def wire_bus(delayed):
    return Pins(pins_for({0: 'wire'}, {'wire': 1}), open_drain=('wire',), peer=OneWirePeer(delayed))


def rc5_bus(half):
    pins = {('rc5' if i == 6 else f'unused{i}'): int(i == 6) for i in range(8)}
    bus = Pins(pins)
    return bus, rc5_stimulus(bus, half)


async def ws_case(host):
    pixels = [PIXELS[i] << 8 | PIXELS[i + 1] for i in range(0, len(PIXELS), 2)]
    code, _ = assemble(ws_program(), formats=FORMATS)
    ingress = ((len(pixels), *pixels),)
    model, _ = reference(code, (0,), ws_bus(), (1, 0), ingress, 0, 45_000)
    rtl = await run_image(host, code, (0,), (1, 0), ingress, ws_bus(), 0, limit=45_000)
    assert not rtl.read('core_faulted')
    assert sorted(rtl.captures) == sorted(model.capture_log)
    errors, margin = ws_check(rtl.bus, rtl.end)
    assert not errors, errors
    assert margin[0] >= 0
    await host.command(READ, EMPTY, body=CTX0)
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    host.dut._log.info('WS2812: 48 pulses decoded as %s, minimum margin %s clocks',
                       ' '.join(f'{b:02x}' for b in PIXELS), margin[0])


async def wire_case(host, delayed):
    code, _ = assemble(onewire_program(), formats=FORMATS)
    rtl = await run_image(host, code, (0,), (1, 0), ((),), wire_bus(delayed), 0,
                          limit=700_000, open_drain=1)
    assert not rtl.read('core_faulted')
    presence, *rom = rtl.samples
    assert presence[2] == 0, 'presence pulse was not seen'
    for byte in ROM:
        await host.command(READ, body=CTX0, returned=word16(byte))
    await host.command(READ, EMPTY, body=CTX0)

    report = {'wire_presence': [presence[0]], 'wire_rom': [list(ROM)]}
    view = SimpleNamespace(bus=rtl.bus, samples=rom, report=report)
    errors, margin = onewire_check(view, delayed)
    assert not errors, errors
    host.dut._log.info('1-Wire%s: presence at %d, ROM returned in order, minimum margin %s clocks',
                       ' delayed' if delayed else '', presence[0], margin[0])
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))


async def rc5_case(host, half, wrap):
    image = rc5_build()
    bus, starts = rc5_bus(half)
    epoch = (-(starts[0] + half + 2 + 5) & MASK) if wrap else 0
    rtl = await run_image(host, image.programs[0], image.entries, (0, 0), ((),), bus,
                          epoch, limit=starts[-1] + 129 * half)
    assert not rtl.read('core_faulted')

    expected = [[0x05, 0x35, 0], [0x1A, 0x0C, 1]]
    frames = []
    for _ in expected:
        status, body = await host.read_command(READ, CTX0)
        assert status == OK and len(body) == 2
        frames.append(fields(int.from_bytes(body, 'little')))
    await host.command(READ, EMPTY, body=CTX0)
    assert frames == expected, frames

    view = SimpleNamespace(samples=rtl.samples,
                           report={'rc5_frame': frames, 'rc5_error': False},
                           emits=[(t, 'rc5_frame', frame) for t, frame in zip(rtl.pushes, frames)])
    errors, margin = rc5_check(view, starts, half)
    observed = [entry[0] for entry, mode in zip(rtl.captures, rtl.capture_modes) if mode != 0]
    assert observed == [start + n * half + 2 for start in starts for n in (1, 2)], observed
    observation_end = starts[-1] + 128 * half
    assert rtl.end >= observation_end
    assert not errors, errors
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    host.dut._log.info('RC5%s: both frames reported, minimum margin %s clocks',
                       ' across wrap' if wrap else '', margin[0])


@cocotb.test()
async def test_ws2812_benchmark(dut):
    """TEST-SYS-013: WS2812 pin trace from the loaded image."""
    await ws_case(PinHost(dut))


@cocotb.test()
async def test_onewire_benchmark(dut):
    """TEST-SYS-013: 1-Wire presence and full ROM from the loaded image."""
    await wire_case(PinHost(dut), False)


@cocotb.test()
async def test_rc5_benchmark(dut):
    """TEST-SYS-013: RC5 frames at 60 MHz, including the counter wrapping mid-frame."""
    host = PinHost(dut)
    await rc5_case(host, 53_340, False)
    await rc5_case(host, 53_340, True)
