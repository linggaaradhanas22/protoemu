"""Package a verified rebuild for the Tiny Tapeout downstream jobs."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from verify_chg031_build import PDK_VERSION, TOP, digest, require, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('bootstrap', 'route', 'stream', 'tools', 'output'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('revision')
    args = parser.parse_args()
    raw = verify(args.route, args.stream)
    rev = subprocess.check_output(['git', 'rev-parse', '--verify', f'{args.revision}^{{commit}}'], text=True).strip()
    for path in ['info.yaml', 'src/config.json', *(str(p) for p in sorted(Path('src').glob('*.v')))]:
        source = subprocess.check_output(['git', 'show', f'{rev}:{path}'])
        require(source == (args.bootstrap / path).read_bytes() == Path(path).read_bytes(),
                f'{path}: packaging inputs do not match the stated revision')
    sys.path.insert(0, str(args.tools.resolve()))
    from librelane_utils import write_oas, write_pdk_json
    from tech import tech_map

    resolved = args.stream.parent / 'resolved.json'
    config = json.loads(resolved.read_text())
    pdk = config['PDK']
    require(pdk == 'ihp-sg13cmos5l' and config['meta']['librelane_version'] == '3.1.0.dev4',
            'Unexpected PDK or LibreLane version')
    tech = tech_map[pdk]
    require(tech.read_pdk_version(config['PDK_ROOT'])['version'] == PDK_VERSION, 'Unexpected build PDK revision')

    out = args.output
    stage = out / 'tt_submission'
    stats = stage / 'stats'
    stats.mkdir(parents=True, exist_ok=False)
    files = {
        args.stream / 'gds' / f'{TOP}.gds': stage / f'{TOP}.gds',
        args.stream / 'lef' / f'{TOP}.lef': stage / f'{TOP}.lef',
        args.route / tech.netlist_type / f'{TOP}.{tech.netlist_type}.v': stage / f'{TOP}.v',
        args.route / 'spef/nom' / f'{TOP}.nom.spef': stage / f'{TOP}.nom.spef',
        resolved: stage / 'resolved.json',
        args.route / 'metrics.csv': stats / 'metrics.csv',
        args.stream / 'render' / f'{TOP}.png': out / 'gds_render.png',
    }
    (synthesis,) = (args.bootstrap / 'place').glob('*-yosys-synthesis/reports/stat.rpt')
    files[synthesis] = stats / 'synthesis-stats.txt'
    for src, dst in files.items():
        shutil.copyfile(src, dst)
    gds = stage / f'{TOP}.gds'
    require(digest(gds) == raw, 'Packaged GDS hash changed')
    write_oas(str(gds), str(stage / f'{TOP}.oas'), pdk)
    write_pdk_json(tech, config, str(stage / 'pdk.json'))

    import os
    repo = subprocess.check_output(['git', 'remote', 'get-url', 'origin'], text=True).strip()
    server, slug, run = (os.environ.get(k) for k in ('GITHUB_SERVER_URL', 'GITHUB_REPOSITORY', 'GITHUB_RUN_ID'))
    meta = {
        'app': 'Tiny Tapeout 53ac72e + Protoemu CHG-031 repair',
        'repo': f'{server}/{slug}' if server and slug else repo,
        'commit': rev,
        'workflow_url': f'{server}/{slug}/actions/runs/{run}' if server and slug and run else None,
        'gds_sha256': raw,
    }
    (stage / 'commit_id.json').write_text(json.dumps(meta, indent=2) + '\n')
    require(digest(stage / f'{TOP}.v') == digest(args.stream / tech.netlist_type / f'{TOP}.{tech.netlist_type}.v'),
            'Packaged netlist does not match stream-out')
    payload = sorted(p for p in stage.rglob('*') if p.is_file())
    (stage / 'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.relative_to(stage)}\n' for p in payload))
    print(f'Tiny Tapeout artifact ready: {stage} ({raw})')


if __name__ == '__main__':
    main()
