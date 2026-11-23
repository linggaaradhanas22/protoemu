# SPDX-License-Identifier: Apache-2.0

"""TEST-SYS-012: PS/2 receive on the frozen RTL revision."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import cocotb

from models.benchmarks.cycle import Pins
from models.benchmarks.ps2 import ps2_check, ps2_stimulus
from test import DONE, EMPTY, OK, READ, STOP, PinHost, word16
from test_contention import run_image


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'test' / 'sim_build' / 'ps2_image'
PAYLOAD = (0x1C, 0x53, 0xA6)


def image(name):
    manifest = json.loads((OUT / f'{name}.json').read_text())
    words = [int(line, 16) for line in (OUT / f'{name}.hex').read_text().split()]
    code = b''.join(word.to_bytes(3, 'little') for word in words)
    return code, tuple(manifest['entries']), tuple(manifest['owners']), manifest['open_drain']


@cocotb.test()
async def test_post_freeze_protocol(dut):
    """TEST-SYS-012: A PS/2 host-to-device receiver on the frozen revision."""
    shutil.rmtree(OUT, ignore_errors=True)
    result = subprocess.run([sys.executable, str(ROOT / 'sw' / 'build.py'), '--out', str(OUT)],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr

    host = PinHost(dut)
    code, entries, owners, drain = image('ps2_receive')
    names = {6: 'clock', 7: 'data'}
    bus = Pins({names.get(i, f'unused{i}'): (1 if i in names else 0) for i in range(8)},
               open_drain=('clock', 'data'))
    end = ps2_stimulus(bus, PAYLOAD)
    rtl = await run_image(host, code, entries, owners, ((),), bus, 0,
                          limit=end + 5_000, open_drain=drain)
    assert not rtl.read('core_faulted')

    received = []
    for _ in PAYLOAD:
        status, body = await host.read_command(READ, b'\0')
        assert status == OK and len(body) == 2
        received.append(int.from_bytes(body, 'little'))
    await host.command(READ, EMPTY, body=b'\0')
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))

    errors = ps2_check(rtl.bus, received, PAYLOAD)
    assert not errors, errors
    host.dut._log.info('PS/2: %d frames decoded with odd parity, no line driven, %.1f kHz clock',
                       len(PAYLOAD), 60_000_000 / 4_800 / 1_000)
