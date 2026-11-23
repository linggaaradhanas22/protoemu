# SPDX-License-Identifier: Apache-2.0

"""TEST-SYS-010: RP2350 driver model: load, start, reload and recovery."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import cocotb

from test import (BAD, BEGIN, COMMIT, COMPLETE, DATA, DONE, EMPTY, OK, READ, START, STATE,
                  STOP, WRITE, PinHost, word16)


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'test' / 'sim_build' / 'host_images'
IMAGES = ('uart_tx_115200', 'uart_rx_115200', 'spi_mode0_1mhz', 'i2c_fast_combined', 'ws2812')


class Timeout(Exception):
    pass


def image(name):
    manifest = json.loads((OUT / f'{name}.json').read_text())
    words = [int(line, 16) for line in (OUT / f'{name}.hex').read_text().split()]
    code = b''.join(word.to_bytes(3, 'little') for word in words)
    return code, tuple(manifest['entries']), tuple(manifest['owners']), manifest['open_drain']


class Driver:
    """RP2350 firmware model. Deadlines are the provisional BLK-HOST values."""

    REQUEST_LIMIT = 1_200_000   # 20 ms at 60 MHz
    READY_LIMIT = 300_000       # 5 ms
    LOAD_LIMIT = 60_000_000     # 1 s, the whole load

    def __init__(self, host, *, forced_ready=None):
        self.host = host
        self.forced_ready = forced_ready
        self.aborted = False
        self.load_cycles = None

    @property
    def ready(self):
        return self.host.ready if self.forced_ready is None else self.forced_ready

    async def expect_ready(self, want):
        start = self.host.edges
        while self.ready != want:
            if self.host.edges - start > self.READY_LIMIT:
                self.aborted = True
                raise Timeout('READY')
            await self.host.step()

    async def load(self, name, *, khz=1000):
        code, entries, owners, drain = image(name)
        self.host.half = 30_000 // khz
        start = self.host.edges
        config = bytes((len(code) // 3, (1 << len(entries)) - 1,
                        *(list(entries) + [0])[:2], *owners, drain))
        await self.host.command(BEGIN, body=config)
        await self.host.command(DATA, body=code)
        await self.host.command(COMMIT, COMPLETE)
        await self.expect_ready(False)
        self.load_cycles = self.host.edges - start
        assert self.load_cycles < self.LOAD_LIMIT, f'{name} load took {self.load_cycles} cycles'

    async def start(self):
        await self.host.command(START)
        await self.expect_ready(False)

    async def stop(self, state=DONE):
        await self.host.command(STOP, returned=bytes((state, 0, 0, 0)))
        await self.expect_ready(False)

    async def recover(self):
        """Reset with CS high, then require READY low before a fresh request."""
        await self.host.step(4, rst_n=0, ui_in=1)
        await self.host.step(120, rst_n=1)  # 2 us with CS high
        try:
            await self.expect_ready(False)
        except Timeout:
            raise Timeout('recovery')
        self.aborted = False


async def wait_done(host, limit):
    start = host.edges
    while host.edges - start < limit:
        await host.step()
        if int(host.dut.user_project.core_done.value):
            return host.edges - start
    raise AssertionError('program did not reach DONE')


@cocotb.test()
async def test_host_load_start_reload(dut):
    """TEST-SYS-010: Load each baseline image, run it, and reload after reselection."""
    shutil.rmtree(OUT, ignore_errors=True)
    result = subprocess.run([sys.executable, str(ROOT / 'sw' / 'build.py'), '--out', str(OUT)],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert set(IMAGES) <= {path.stem for path in OUT.glob('*.hex')}

    host = PinHost(dut)
    driver = Driver(host)
    await host.reset()

    await driver.load('uart_tx_115200')
    await host.command(WRITE, body=b'\0' + word16(1))
    await host.command(WRITE, body=b'\0' + word16(0x55))
    await driver.start()
    assert (await wait_done(host, 8_000)) > 0
    await driver.stop()

    # A partial image cannot load or start.
    await host.command(BEGIN, body=bytes((3, 1, 0, 0, 0x20, 0, 0)))
    await host.transfer(b'\x01\x02\x03')
    await host.reply(BAD)
    await host.command(COMMIT, BAD)
    await host.command(START, STATE)
    assert host.pins == (0, 0)
    await host.reset()

    await driver.load('spi_mode0_1mhz')
    await host.command(WRITE, body=b'\0' + word16(0x964B))
    await driver.start()
    await host.step(1_200)
    assert (await wait_done(host, 3_000)) > 0
    await host.read_command(READ, b'\0')
    await host.command(READ, EMPTY, body=b'\0')
    await driver.stop()

    # Cold reload: deselect, reselect and reset, then run a different image.
    await host.step(4, ena=0)
    assert host.pins == (0, 0)
    await host.reset()
    await driver.load('ws2812')
    await host.command(WRITE, body=b'\0' + word16(1))
    await host.command(WRITE, body=b'\0' + word16(0x0102))
    await driver.start()
    await host.step(60)
    assert host.pins[1] & 0x01, 'the second image did not drive pad 0'
    assert (await wait_done(host, 25_000)) > 0
    await driver.stop()

    # 500 kHz fallback host rate.
    await driver.load('uart_tx_115200', khz=500)
    await host.command(WRITE, body=b'\0' + word16(1))
    await host.command(WRITE, body=b'\0' + word16(0x55))
    await driver.start()
    assert (await wait_done(host, 8_000)) > 0
    await driver.stop()


@cocotb.test()
async def test_host_timeouts_and_recovery(dut):
    """TEST-SYS-010: Deadlines abort without replay; recovery requires READY low."""
    host = PinHost(dut)
    await host.reset()
    driver = Driver(host)

    driver.READY_LIMIT = 1
    await host.request(READ, b'\0')
    silent = Driver(host, forced_ready=False)
    silent.READY_LIMIT = 50
    try:
        await silent.expect_ready(True)
        raise AssertionError('expected the driver timeout')
    except Timeout:
        pass
    sent = host.edges
    if not silent.aborted:
        raise AssertionError('the driver did not mark the transfer aborted')
    assert host.edges == sent, 'the driver replayed a command after a timeout'
    await host.reply(STATE)

    stuck = Driver(host, forced_ready=True)
    try:
        await stuck.recover()
        raise AssertionError('expected recovery failure')
    except Timeout as exc:
        assert str(exc) == 'recovery'

    driver.READY_LIMIT = Driver.READY_LIMIT
    await driver.recover()
    await driver.load('ws2812')
    await host.command(WRITE, body=b'\0' + word16(1))
    await host.command(WRITE, body=b'\0' + word16(0x0102))
    await driver.start()
    await host.step(60)
    assert host.pins[1] & 0x01
    await wait_done(host, 25_000)
    await driver.stop()
