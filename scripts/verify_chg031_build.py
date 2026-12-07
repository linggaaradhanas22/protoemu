"""Check the rebuilt CHG-031 timing and views without requiring the local archive."""

import argparse
from hashlib import file_digest, sha256
import json
import math
from pathlib import Path
import re

from compare_gds import hashes

ROOT = Path(__file__).resolve().parent.parent
TOP = 'tt_um_linggaaradhanas22_protoemu'
PDK_VERSION = '89d42ee6d2fd9b50b86a1aada6fee6673c3e6008'


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(route, stream):
    manifest = ROOT / 'design/evals/EVAL-053/chg031-final-layout.sha256'
    for line in manifest.read_text().splitlines():
        expected, rel = line.split()
        if rel.startswith('spef/'):
            spef = (route / rel).read_bytes()
            require(spef == (stream / rel).read_bytes(), 'Stream-out SPEF differs from routed SPEF')
            lines = spef.splitlines(keepends=True)
            require(len(lines) > 3 and re.fullmatch(rb'\*DATE "[^"\r\n]+"\r?\n', lines[2]),
                    'Unexpected SPEF date field')
            actual = sha256(b''.join(lines[:2] + lines[3:])).hexdigest()
            require(actual == '72491c7dc4fd8b3b68e19a9ef6a127f32b9fbb8af6dac3f582fbba6f3dd48ee1',
                    'SPEF differs beyond its date field')
        else:
            for base in (route, stream):
                require(digest(base / rel) == expected, f'{base / rel} differs from CHG-031')
    require(digest(stream / 'lef' / f'{TOP}.lef') ==
            '5ed6eedba27e4b01690029c5386ce0d8351981fc078fe32ede0cfb19c2392b2d', 'LEF differs from CHG-031')
    raw, normalized = hashes(stream / 'gds' / f'{TOP}.gds')
    require(normalized == 'db8b9f194da6c5648ef939c4b2c2a251311a1eb3d468d29b65dbafb41d32bd52',
            'GDS differs beyond its timestamps')

    metrics = json.loads((route / 'metrics.json').read_text())
    expected = json.loads((ROOT / 'reports/harden/20261205_chg031/timing-metrics.json').read_text())
    for key, value in expected.items():
        actual = metrics[key]
        match = math.isclose(actual, value, rel_tol=0, abs_tol=1e-8) if isinstance(value, float) else actual == value
        require(match, f'{key}: expected {value}, got {actual}')
    for key, value in {'design__max_cap_violation__count': 0, 'design__max_slew_violation__count': 0,
                       'design__max_fanout_violation__count': 3, 'route__drc_errors': 0,
                       'antenna__violating__nets': 0}.items():
        require(metrics[key] == value, f'{key}: expected {value}, got {metrics[key]}')
    print(f'CHG-031 timing and layout match; rebuilt GDS SHA-256: {raw}')
    return raw


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route', type=Path)
    parser.add_argument('stream', type=Path)
    args = parser.parse_args()
    verify(args.route, args.stream)
