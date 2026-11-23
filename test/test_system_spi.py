# SPDX-License-Identifier: Apache-2.0

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.g4_isa import assemble
from models.benchmarks.g4_suite import FORMATS, SPI_PADS, pins_for, spi_program
from models.benchmarks.run_encoded import words_to_bytes
from models.benchmarks.spi_uart import RX, TX, SPIPeer, spi_check
from test import DONE, EMPTY, READ, STOP, PinHost, word16
from test_contention import reference, run_image, spi_starts


SPI_WORD = int.from_bytes(bytes(TX), 'big')
SPI_REPLY = int.from_bytes(bytes(RX), 'big')
OWNERS = 0x0b  # CS, MOSI and SCLK; MISO belongs to the peer.
RATES = (100, 1000)


def dut_trace(bus):
    # Simultaneous writes to different pads have no ordering within an edge.
    return sorted((t, pin, level) for t, side, pin, level in bus.raw if side == 'dut')


async def mode_case(host, mode, khz):
    half = 30_000 // khz
    code, _ = assemble(spi_program(mode, half), formats=FORMATS)

    def make_bus():
        return Pins(pins_for(SPI_PADS, {'cs': 1, 'sclk': mode // 2}), peer=SPIPeer(mode, half))

    limit = 20 * 2 * half + 5_000
    model, results = reference(code, (0,), make_bus(), (OWNERS, 0), ((SPI_WORD,),), 0, limit)
    rtl = await run_image(host, code, (0,), (OWNERS, 0), ((SPI_WORD,),), make_bus(), 0, limit=limit)
    assert not rtl.read('core_faulted')
    assert sorted(rtl.captures) == sorted(model.capture_log), 'sample edge or time differs'
    assert dut_trace(rtl.bus) == dut_trace(model.bus), 'pad trace differs'
    assert results == [[SPI_REPLY], []], 'the run did not return the peer word exactly once'

    errors, margin, _ = spi_check(rtl.bus, words_to_bytes(results[0]), mode, half, spi_starts(rtl.bus))
    assert not errors, (mode, khz, errors)
    assert margin is not None and margin[0] >= 0

    await host.command(READ, body=b'\0', returned=word16(SPI_REPLY))
    await host.command(READ, EMPTY, body=b'\0')
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    assert host.pins == (0, 0)
    host.dut._log.info('mode %d at %d kHz: 16 samples, minimum half-period margin %s clocks',
                       mode, khz, margin[0])


@cocotb.test()
async def test_spi_mode_matrix(dut):
    """TEST-SYS-006: Four SPI modes at 100 kHz and 1 MHz against an independent target."""
    host = PinHost(dut)
    for mode in range(4):
        for khz in RATES:
            await mode_case(host, mode, khz)
