import re
import sys
from pathlib import Path


SECTION = re.compile(r"(?ms)^(COMPONENTS|PINS|SPECIALNETS|NETS) (\d+) ;\s*\n(.*?)^END \1$")
ROUTED = re.compile(r"\+ ROUTED\b")


def section_records(section, count):
    records = {}
    for record in section.split(';'):
        words = record.split()
        if not words:
            continue
        if len(words) < 2 or words[0] != '-' or words[1] in records:
            raise ValueError(f"Invalid or duplicate DEF record: {words[:4]}")
        if '(' in words and '+' in words:
            end = words.index('+')
        else:
            end = len(words)
        pins = words[2:end]
        # DEF writers may emit the same connected pins in a different order.
        if pins and pins[0] == '(':
            chunks = re.findall(r"\( [^()]+ \)", ' '.join(pins))
            if ' '.join(chunks) != ' '.join(pins):
                raise ValueError(f"Unexpected connection syntax on {words[1]}")
            words = words[:2] + sorted(chunks) + words[end:]
        records[words[1]] = ' '.join(words[2:])
    if len(records) != int(count):
        raise ValueError(f"DEF record count mismatch: {len(records)} vs {count}")
    return records


def compare(before, after, target=None):
    a_text, b_text = before.read_text(), after.read_text()
    a, b = ({m[1]: section_records(m[3], m[2]) for m in SECTION.finditer(text)}
            for text in (a_text, b_text))
    expected = {'COMPONENTS', 'PINS', 'SPECIALNETS', 'NETS'}
    if set(a) != expected or set(b) != expected:
        raise ValueError(f"Missing DEF sections: {sorted(a)}, {sorted(b)}")
    failures = []
    if target is None and SECTION.sub('', a_text).split() != SECTION.sub('', b_text).split():
        print('DEF metadata differs outside the record sections')
        failures.append('metadata')
    for section in sorted(expected):
        changed = sorted(name for name in a[section].keys() | b[section].keys()
                         if a[section].get(name) != b[section].get(name)
                         and not (section == 'NETS' and name == target))
        print(f"{section}: {len(a[section])} -> {len(b[section])}, "
              f"{len(changed)} changed outside target {changed[:15]}")
        failures.extend(changed)
    if target:
        old = a['NETS'][target]
        new = b['NETS'][target]
        old_conn, old_type, _ = old.partition('+ ROUTED ')
        new_conn, new_type, _ = new.partition('+ ROUTED ')
        if not old_type or not new_type or old_conn != new_conn:
            failures.append(target)
    if failures:
        raise SystemExit(1)


def main(args):
    mode, src, dst, *rest = args
    if mode == 'guides' and not rest:
        def guide_records(path):
            text = path.read_text()
            records = re.findall(r"(?m)^(\S+)\n\(\n([^()]+)^\)\n", text)
            if not records or len(dict(records)) != len(records) or text.count('\n(\n') != len(records):
                raise ValueError(f"Unexpected guide syntax in {path}")
            return {name: sorted(tuple(line.split()) for line in boxes.splitlines())
                    for name, boxes in records}

        a, b = guide_records(Path(src)), guide_records(Path(dst))
        changed = sorted(name for name in a.keys() | b.keys() if a.get(name) != b.get(name))
        print(f"GUIDES: {len(a)} -> {len(b)}, {len(changed)} changed {changed[:15]}")
        if changed:
            raise SystemExit(1)
        return
    if mode == 'compare':
        compare(Path(src), Path(dst), *rest)
        return
    if mode != 'mark' or rest:
        raise SystemExit('Expected mark INPUT OUTPUT, guides BEFORE AFTER, or compare BEFORE AFTER [TARGET]')
    text = Path(src).read_text()
    (nets,) = (m for m in SECTION.finditer(text) if m[1] == 'NETS')
    records = section_records(nets[3], nets[2])
    if not ROUTED.search(records['net253']):
        raise ValueError('Expected net253 to have a routed path')
    marked = []
    paths = 0
    for record in nets[3].split(';'):
        if not re.match(r"\s*- net253\s", record):
            record, n = ROUTED.subn('+ FIXED', record)
            paths += n
        marked.append(record)
    print(f"Marked {paths} non-target routed paths FIXED")
    Path(dst).write_text(text[:nets.start(3)] + ';'.join(marked) + text[nets.end(3):])


if __name__ == '__main__':
    main(sys.argv[1:])
