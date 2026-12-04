# SPDX-License-Identifier: Apache-2.0

"""TEST-SYS-001: routed 60 MHz timing and tile fit on the adopted layout."""

import json
import re
from fractions import Fraction
from hashlib import sha256
from math import isclose
from pathlib import Path

import cocotb

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / 'reports' / 'harden' / '20261204_eval051'
METRICS = ROOT / 'design' / 'evals' / 'EVAL-051' / 'candidate-metrics.json'
STA_CORNERS = {'nom_fast_1p32V_m40C', 'nom_typ_1p20V_25C', 'nom_slow_1p08V_125C'}
CHECK_SETUP = ('check_setup -verbose -unconstrained_endpoints -multiple_clock '
               '-no_clock -no_input_delay -loops -generated_clocks')
IHP_8X4_DIE_UM = (1724.16, 710.64)  # tt_block_8x4_pgvdd.def


def check_evidence():
    records = dict(line.split(maxsplit=1)[::-1] for line in
                   (REPORT / 'inputs.sha256').read_text(encoding='utf-8').splitlines())
    required = {ROOT / 'info.yaml', ROOT / 'src' / 'config.json', METRICS}
    required.update((ROOT / 'src').rglob('*.v'))
    for corner in STA_CORNERS:
        required.update(REPORT / corner / name for name in ('clock.rpt', 'check_setup.txt'))
    assert {ROOT / name for name in records} == required, 'timing evidence inputs changed'
    for name, expected in records.items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == expected, (
            f'{name} does not match the adopted timing evidence')


def check_clock(corner):
    clock = (REPORT / corner / 'clock.rpt').read_text(encoding='utf-8')
    assert re.findall(r'^Clock: (\S+)$', clock, re.M) == ['clk'], corner
    periods = re.findall(r'^Period: (\d+(?:\.\d+)?)$', clock, re.M)
    assert len(periods) == 1 and 0 < Fraction(periods[0]) <= Fraction(50, 3), (corner, periods)
    checks = (REPORT / corner / 'check_setup.txt').read_text(encoding='utf-8').splitlines()
    assert (len(checks) == 3 and checks[1] == CHECK_SETUP
            and all(re.fullmatch(r'=+', checks[i]) for i in (0, 2))), (corner, checks)


def check_footprint(info, metrics):
    assert re.search(r'^\s*tiles:\s*["\']?8x4["\']?\s*(?:#.*)?$', info, re.M), 'expected 8x4 tiles'
    x0, y0, x1, y1 = map(float, metrics['design__die__bbox'].split())
    dimensions = (x1 - x0, y1 - y0)
    assert all(isclose(got, expected, rel_tol=0, abs_tol=0.001)
               for got, expected in zip(dimensions, IHP_8X4_DIE_UM)), dimensions


@cocotb.test()
async def test_routed_timing(dut):
    """TEST-SYS-001: Check the clock constraint, corner slack, and tile fit."""
    check_evidence()
    info = (ROOT / 'info.yaml').read_text(encoding='utf-8')
    assert 'clock_hz:     60000000' in info or 'clock_hz: 60000000' in info

    metrics = json.loads(METRICS.read_text(encoding='utf-8'))
    check_footprint(info, metrics)
    setup = {key.split('__corner:')[-1]: value for key, value in metrics.items()
             if key.startswith('timing__setup__ws__corner:')}
    hold = {key.split('__corner:')[-1]: value for key, value in metrics.items()
            if key.startswith('timing__hold__ws__corner:')}
    assert set(setup) == set(hold) == STA_CORNERS, 'expected all three STA corners'
    for corner in sorted(STA_CORNERS):
        check_clock(corner)
        assert setup[corner] >= 0, (corner, setup[corner])
        assert hold[corner] >= 0, (corner, hold[corner])
    for kind in ('setup', 'hold'):
        assert metrics[f'timing__{kind}__wns'] >= 0
        for suffix in ('', *(f'__corner:{corner}' for corner in sorted(STA_CORNERS))):
            assert metrics[f'timing__{kind}_vio__count{suffix}'] == 0, (kind, suffix)
            assert metrics[f'timing__{kind}_r2r_vio__count{suffix}'] == 0, (kind, suffix)
    dut._log.info('routed timing: %s, worst setup %.3f ns, worst hold %.3f ns, die %.0f um2',
                  ', '.join(sorted(setup)), min(setup.values()), min(hold.values()),
                  metrics['design__die__area'])
