#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build every released example image with the documented assembler.

Usage:
    python3 sw/build.py                 # writes sw/build/<name>.hex and .json
    python3 sw/build.py --out DIR       # writes to DIR instead
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXAMPLES = ('uart_tx_115200', 'uart_rx_115200', 'spi_mode0_1mhz',
            'i2c_fast_combined', 'ws2812', 'onewire', 'rc5', 'ps2_receive')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out', type=Path, default=ROOT / 'build')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in EXAMPLES:
        subprocess.run([sys.executable, str(ROOT / 'asm.py'), str(ROOT / 'examples' / f'{name}.asm'),
                        '-o', str(args.out / f'{name}.hex')], check=True)
    print(f'built {len(EXAMPLES)} images in {args.out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
