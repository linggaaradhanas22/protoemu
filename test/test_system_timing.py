# SPDX-License-Identifier: Apache-2.0

"""TEST-SYS-001: routed 60 MHz timing and tile fit from the latest hardening run."""

import json
import re
from math import isclose
from pathlib import Path

import cocotb

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / 'reports' / 'harden'
IHP_8X4_DIE_UM = (1724.16, 710.64)  # tt_block_8x4_pgvdd.def


def latest_report():
    runs = sorted(path for path in REPORTS.glob('*/metrics.json') if path.parent.name >= '20261124')
    assert runs, 'no hardening report from this revision; run bash scripts/harden.sh'
    return max(runs, key=lambda path: path.parent.name)


def check_footprint(info, metrics):
    assert re.search(r'^\s*tiles:\s*["\']?8x4["\']?\s*(?:#.*)?$', info, re.M), 'expected 8x4 tiles'
    x0, y0, x1, y1 = map(float, metrics['design__die__bbox'].split())
    dimensions = (x1 - x0, y1 - y0)
    assert all(isclose(got, expected, rel_tol=0, abs_tol=0.001)
               for got, expected in zip(dimensions, IHP_8X4_DIE_UM)), dimensions


@cocotb.test()
async def test_routed_timing(dut):
    """TEST-SYS-001: Check the clock constraint, corner slack, and tile fit."""
    info = (ROOT / 'info.yaml').read_text(encoding='utf-8')
    assert 'clock_hz:     60000000' in info or 'clock_hz: 60000000' in info
    config = json.loads((ROOT / 'src' / 'config.json').read_text(encoding='utf-8'))
    # 50/3 ns is 16.6667; the file carries three decimals of the 60 MHz period.
    assert float(config['CLOCK_PERIOD']) <= 16.667, config['CLOCK_PERIOD']

    metrics = json.loads(latest_report().read_text(encoding='utf-8'))
    check_footprint(info, metrics)
    setup = {key.split('__corner:')[-1]: value for key, value in metrics.items()
             if key.startswith('timing__setup__ws__corner:')}
    hold = {key.split('__corner:')[-1]: value for key, value in metrics.items()
            if key.startswith('timing__hold__ws__corner:')}
    assert setup and hold, 'missing per-corner timing metrics'
    assert set(setup) == set(hold)
    for corner in setup:
        assert setup[corner] > 0, (corner, setup[corner])
        assert hold[corner] > 0, (corner, hold[corner])
    for kind in ('setup', 'hold'):
        assert metrics[f'timing__{kind}__wns'] >= 0
        assert metrics[f'timing__{kind}_vio__count'] == 0, kind
        assert metrics[f'timing__{kind}_r2r_vio__count'] == 0, kind
    dut._log.info('routed timing: %s, worst setup %.3f ns, worst hold %.3f ns, die %.0f um2',
                  ', '.join(sorted(setup)), min(setup.values()), min(hold.values()),
                  metrics['design__die__area'])
