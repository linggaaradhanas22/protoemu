"""Compare GDSII files while distinguishing timestamps from layout records."""

import argparse
import hashlib
import struct
from pathlib import Path


def hashes(path: Path) -> tuple[str, str]:
    raw, without_dates = hashlib.sha256(), hashlib.sha256()
    saw_end = False
    with path.open('rb') as stream:
        while header := stream.read(4):
            if len(header) != 4:
                raise ValueError(f'{path}: truncated record header')
            size, record, dtype = struct.unpack('>HBB', header)
            if size < 4 or size % 2:
                raise ValueError(f'{path}: invalid record length {size}')
            data = stream.read(size - 4)
            if len(data) != size - 4:
                raise ValueError(f'{path}: truncated record payload')
            if saw_end:
                raise ValueError(f'{path}: data after ENDLIB')
            raw.update(header + data)
            if record in (0x01, 0x05):  # BGNLIB and BGNSTR each contain two six-field dates.
                if dtype != 0x02 or len(data) != 24:
                    raise ValueError(f'{path}: invalid date record')
                data = bytes(24)
            without_dates.update(header + data)
            saw_end = record == 0x04 and dtype == 0 and size == 4
    if not saw_end:
        raise ValueError(f'{path}: missing ENDLIB')
    return raw.hexdigest(), without_dates.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('replay', type=Path)
    args = parser.parse_args()
    a, ad = hashes(args.reference)
    b, bd = hashes(args.replay)
    print(f'Reference SHA-256: {a}')
    print(f'Replay SHA-256:    {b}')
    if a == b:
        print('GDSII files match byte for byte.')
    elif ad == bd:
        print('Only BGNLIB/BGNSTR timestamps differ.')
    else:
        print('GDSII records differ beyond timestamps.')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
