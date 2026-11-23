# SPDX-License-Identifier: Apache-2.0
"""PS/2 host-to-device stimulus and frame checks (TEST-SYS-012)."""

from .cycle import Peer

PERIOD = 4_800      # 80 us at 60 MHz: 12.5 kHz clock
LOW_AT = 600        # clock falls 10 us after the data change
HIGH_AT = 3_000     # 40 us low, 30 us high
GAP = 9_600         # 160 us between frames


def frame_bits(byte):
    """Start, eight data bits LSB first, odd parity, stop."""
    parity = 1 if bin(byte).count('1') % 2 == 0 else 0
    return [0, *((byte >> i) & 1 for i in range(8)), parity, 1]


def ps2_stimulus(bus, payload, start=2_000):
    """Drive host-to-device frames. Both lines are open-drain with pull-ups."""
    at = start
    for byte in payload:
        for bit in frame_bits(byte):
            bus.external(at, {'data': None if bit else 0})
            bus.external(at + LOW_AT, {'clock': 0})
            bus.external(at + HIGH_AT, {'clock': None})
            at += PERIOD
        at += GAP
    return at


def ps2_check(bus, received, payload):
    """Check the bytes the device reported and that it never drove either line."""
    errors = []
    if received != list(payload):
        errors.append(f'PS/2 decode mismatch: {received!r}')
    driven = [(t, pin, level) for t, side, pin, level in bus.raw
              if side == 'dut' and pin in ('clock', 'data') and level is not None]
    if driven:
        errors.append(f'device drove an open-drain line: {driven[:3]}')
    return errors
