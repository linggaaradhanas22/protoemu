# SPDX-License-Identifier: Apache-2.0
"""EVAL-054: isolated pin-level feasibility probe; not USB sign-off."""

import json
from fractions import Fraction
from pathlib import Path

import cocotb

from models.benchmarks import usb_ls
from sw.asm import parse
from test import DONE, START, STOP, PinHost, image


ROOT = Path(__file__).resolve().parent.parent
ASM = ROOT / 'sw' / 'experiments' / 'usb_ls_fixed_setup.asm'


async def transact(host, code, entries, owners, drain, token, data, rate, phase):
    await host.reset()
    await host.load_binary(code, entries, owners, drain)
    await host.step(uio_in=usb_ls.J)
    await host.command(START)

    bit_cycles = usb_ls.period(rate)
    changes, eop_j, release = usb_ls.stimulus(token, data, bit_cycles, phase)
    host_line = usb_ls.J
    outputs = []
    next_change = iter(changes)
    scheduled = next(next_change, None)
    for tick in range(release + 30 * usb_ls.BIT_CYCLES):
        if scheduled and scheduled[0] == tick:
            host_line = scheduled[1]
            scheduled = next(next_change, None)
        await host.step(uio_in=host_line)
        value, oe = host.pins
        outputs.append((value & oe, oe))

    # Read run status from the external host interface, not from internal RTL.
    status, body = await host.read_command(STOP, b'')
    assert status == 0 and len(body) == 4
    first = next((i for i, (_, oe) in enumerate(outputs) if oe), None)
    if first is None:
        return None, False, body[0]
    assert first >= release, 'device drove while host still owned the bus'
    expected = [(v, 3) for v in usb_ls.ack() for _ in range(usb_ls.BIT_CYCLES)]
    assert outputs[first:first + len(expected)] == expected, 'ACK pin waveform mismatch'
    assert not any(oe for _, oe in outputs[first + len(expected):]), 'pads not released'
    delay = first - eop_j
    assert 2 * bit_cycles <= delay <= Fraction(13, 2) * bit_cycles, delay
    return delay, True, body[0]


@cocotb.test()
async def test_usb_ls_fixed_setup(dut):
    """TEST-SYS-016: fixed SETUP/DATA0 and USB low-speed ACK at the pins."""
    words, labels, entry, owners, drain = parse(ASM.read_text(), {})
    entries = [labels[e] if e in labels else int(e, 0) for e in entry]
    code = image(words)
    host = PinHost(dut)
    cases = []

    # Offset is in tenths of a percent. Phase varies the rounded host edges.
    for rate in (0, -2, 2, -5, 5, -10, 10, -15, 15):
        for phase in (Fraction(0), Fraction(1, 2)):
            delay, ack, end = await transact(host, code, entries, owners, drain,
                                             usb_ls.setup(), usb_ls.data0(), rate, phase)
            assert end == DONE, (rate, phase, end)
            if rate == 0:
                assert ack, f'no ACK at nominal speed, phase {phase}'
            cases.append(dict(case='fixed', offset_tenths_percent=rate, phase=str(phase),
                              ack=ack, delay_cycles=delay))

    for name, token, data in (
        ('bad_crc', usb_ls.setup(), usb_ls.data0(bad_crc=True)),
        ('wrong_address', usb_ls.setup(address=1), usb_ls.data0()),
        ('other_valid_data', usb_ls.setup(), usb_ls.data0(bytes(8))),
        ('bad_eop', usb_ls.setup(), usb_ls.data0()[:-2] + (usb_ls.J, usb_ls.J)),
    ):
        delay, ack, end = await transact(host, code, entries, owners, drain, token, data, 0, 0)
        assert not ack and end == DONE, (name, delay, end)
        cases.append(dict(case=name, ack=ack, delay_cycles=delay))

    result = dict(instruction_words=len(words), cases=cases)
    out = ROOT / 'test' / 'sim_build' / 'usb_ls_measurements.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + '\n')
    dut._log.info('USB probe: %s', json.dumps(result))
