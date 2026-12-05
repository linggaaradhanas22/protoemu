# SPDX-License-Identifier: Apache-2.0
"""Digital low-speed USB packet source for EVAL-054."""

from fractions import Fraction

SE0, J, K = 0, 1, 2  # bit 0 is D-, bit 1 is D+
BIT_CYCLES = 40
GET_DEVICE_DESCRIPTOR = bytes.fromhex('80 06 00 01 00 00 08 00')


def lsb_bits(value, width):
    return [(value >> bit) & 1 for bit in range(width)]


def crc(bits, width, reflected_polynomial):
    mask = (1 << width) - 1
    state = mask
    for bit in bits:
        feedback = (state ^ bit) & 1
        state = (state >> 1) ^ (reflected_polynomial if feedback else 0)
    return state ^ mask


def packet(pid, fields=()):
    """Encode SYNC, complemented PID, stuffed NRZI fields and EOP."""
    body = lsb_bits(pid | ((pid ^ 15) << 4), 8) + list(fields)
    state = J
    symbols = []
    for bit in lsb_bits(0x80, 8):
        state = state if bit else state ^ (J | K)
        symbols.append(state)

    ones = 1  # The final bit of SYNC participates in the stuff count.
    for bit in body:
        state = state if bit else state ^ (J | K)
        symbols.append(state)
        ones = ones + 1 if bit else 0
        if ones == 6:
            state ^= J | K
            symbols.append(state)
            ones = 0
    return tuple(symbols + [SE0, SE0, J])


def setup(address=0, endpoint=0):
    fields = lsb_bits(address, 7) + lsb_bits(endpoint, 4)
    return packet(0xd, fields + lsb_bits(crc(fields, 5, 0x14), 5))


def data0(payload=GET_DEVICE_DESCRIPTOR, *, bad_crc=False):
    fields = [bit for byte in payload for bit in lsb_bits(byte, 8)]
    check = crc(fields, 16, 0xa001) ^ int(bad_crc)
    return packet(0x3, fields + lsb_bits(check, 16))


def ack():
    return packet(0x2)


def stimulus(token, data, bit_cycles, phase):
    """Quantize host symbol boundaries to the ASIC clock for the digital test."""
    data_start = len(token) + 4
    symbols = token + (J,) * 4 + data
    boundaries = [64 + round(phase + n * bit_cycles) for n in range(len(symbols) + 1)]
    edges = [(tick, state) for tick, state in zip(boundaries, symbols)]
    host_eop_j = boundaries[data_start + len(data) - 1]
    return edges, host_eop_j, boundaries[-1]


def period(offset_tenths_percent):
    return BIT_CYCLES * Fraction(1000 + offset_tenths_percent, 1000)
