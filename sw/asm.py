# SPDX-License-Identifier: Apache-2.0
"""Assembler for the protoemu instruction set.

The encoding is frozen to match the RTL decoder in ``src/issue_core.v``.
Each instruction is one 24-bit word: the 5-bit opcode in bits 4..0 and its
operands packed least-significant first from bit 5.

Usage:
    python3 sw/asm.py source.asm -o image.hex [--entry label ...]
"""

import argparse
import json
import re
from pathlib import Path

# opcode: (widths, signed fields). Frozen by CHG-016.
OPS = {
    'halt': (0, ()),
    'set': (1, (3, 16)),
    'add': (2, (3, 15)),
    'cap': (5, (3, 3, 2, 9)),
    'wait_to': (6, (3, 1, 9, 3)),
    'call': (7, (7,)),
    'ret': (8, ()),
    'loop': (9, (3, 7)),
    'jnz': (10, (3, 7)),
    'jump': (11, (7,)),
    'fence': (14, (9,)),
    'save_now': (15, ()),
    'addoff': (16, (15,)),
    'wait_save': (17, (3, 1, 9)),
    'pad': (18, (3, 1, 1, 9)),
    'pad2': (19, (3, 1, 1, 3, 1, 1, 9)),
    'shift_pin': (20, (3, 3, 9, 1)),
    'shift_pair': (21, (3, 3, 3, 1, 9)),
    'drivev': (22, (3, 8, 8)),
    'host_get': (23, (3,)),
    'host_put': (24, (3,)),
    'edge_save': (25, (3, 2)),
    'edge_delta': (26, (3, 2, 3)),
    'shr': (27, (3, 4)),
    'addoff_r': (28, (3,)),
    'xor': (29, (3, 3)),
    'ult': (30, (3, 16)),
    'mov': (31, (3, 3)),
}
SIGNED = {'add': {1}, 'addoff': {0}}
LABEL_POS = {'call': {0}, 'jump': {0}, 'loop': {1}, 'jnz': {1}}
WORD_LIMIT = 128


def operand(token, defines):
    token = token.strip()
    for name, value in defines.items():
        token = re.sub(rf'\b{re.escape(name)}\b', str(value), token)
    register = re.fullmatch(r'[rR](\d+)', token)
    if register:
        return int(register.group(1))
    pin = re.fullmatch(r'[pP](\d+)', token)
    if pin:
        return int(pin.group(1))
    return int(token, 0)


def pack(values, widths, signed):
    word, shift = 0, 0
    for index, (value, width) in enumerate(zip(values, widths)):
        limit = 1 << width
        if index in signed and not 0 <= value < limit:
            value &= limit - 1
        if not 0 <= value < limit:
            raise ValueError(f'operand {value} does not fit {width} bits')
        word |= value << shift
        shift += width
    return word


def parse(text, defines):
    labels, words, entry = {}, [], []
    owners, open_drain = None, None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        if line.startswith('.'):
            key, _, rest = line.partition(' ')
            if key == '.entry':
                entry.append(rest.strip())
            elif key == '.owners':
                owners = [int(value, 0) for value in rest.split(',')]
            elif key == '.open_drain':
                open_drain = int(rest, 0)
            else:
                raise ValueError(f'line {number}: unknown directive {key}')
            continue
        if line.endswith(':'):
            name = line[:-1].strip()
            if name in labels:
                raise ValueError(f'line {number}: duplicate label {name}')
            labels[name] = len(words)
            continue
        parts = [part.strip() for part in line.replace(',', ' ').split()]
        op = parts[0]
        if op not in OPS:
            raise ValueError(f'line {number}: unknown instruction {op}')
        code, widths = OPS[op]
        if len(parts) - 1 != len(widths):
            raise ValueError(f'line {number}: {op} takes {len(widths)} operands')
        label_positions = LABEL_POS.get(op, set())
        args = [token if index in label_positions else operand(token, defines)
                for index, token in enumerate(parts[1:])]
        words.append((op, code, args, number))
    image = []
    for op, code, args, number in words:
        resolved = []
        for index, (arg, width) in enumerate(zip(args, OPS[op][1])):
            if op in ('call', 'jump') or op in ('loop', 'jnz') and index == 1:
                if arg not in labels:
                    raise ValueError(f'line {number}: unknown label {arg}')
                arg = labels[arg]
            resolved.append(arg)
        image.append(code | pack(resolved, OPS[op][1], SIGNED.get(op, set())) << 5)
    if not 1 <= len(image) <= WORD_LIMIT:
        raise ValueError(f'image has {len(image)} words; the store holds 1..{WORD_LIMIT}')
    return image, labels, entry, owners, open_drain


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('source')
    parser.add_argument('-o', '--out', required=True)
    parser.add_argument('-D', dest='defines', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--entry', action='append', default=[])
    parser.add_argument('--owners', default='')
    parser.add_argument('--open-drain', default=None)
    args = parser.parse_args()
    defines = dict(part.split('=', 1) for part in args.defines)
    image, labels, declared, src_owners, src_drain = parse(Path(args.source).read_text(encoding='utf-8'), defines)
    entries = args.entry or declared or ['0']
    resolved = [labels[name] if name in labels else int(name, 0) for name in entries]
    owners = ([int(value, 0) for value in args.owners.split(',')]
              if args.owners else (src_owners or [0, 0]))
    owners = (owners + [0, 0])[:2]
    open_drain = int(args.open_drain, 0) if args.open_drain is not None else (src_drain or 0)
    manifest = {'source': Path(args.source).name, 'count': len(image), 'entries': resolved,
                'owners': owners, 'open_drain': open_drain}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(''.join(f'{word:06x}\n' for word in image), encoding='ascii')
    out.with_suffix('.json').write_text(json.dumps(manifest, indent=1) + '\n', encoding='utf-8')
    print(f'{args.source}: {len(image)} words, entries {resolved} -> {out}')


if __name__ == '__main__':
    main()
