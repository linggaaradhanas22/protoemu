# SPDX-License-Identifier: Apache-2.0

from fractions import Fraction

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_suite import FORMATS, execute, pins_for, uart_tx_program
from models.benchmarks.spi_uart import UART_RATES, UART_TX, uart_tx_check
from test import DONE, START, STOP, WRITE, PinHost, word16


TX_PAD = 5
TX_MASK = 1 << TX_PAD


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
