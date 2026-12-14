"""Executable human-suite runner for rows 1.75-1.76: HOST controls, physical
baseline, the two host-side actors (native CLI path + ordinary operator), checker.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from task175176_launch import (ROOT, BASE, E, write, stage_run, environment,
                               PREFIX, ROWS, PROFILE, OPER)
from task175176_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, OWN_REC, inventory, disclosed
from task135_common import snapshot

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'phase1'))

ACTOR_FILES = ('task175176_cli_inside.py',)


def run(label, smoke=False):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    root_a = Path(d['profiles']['proc175a']['root'])
    cases = inventory()
    own_base = '/work/' + label
    foreign = BASE / ('work-foreign-' + label)
    foreign.mkdir(exist_ok=True)
    ffile = foreign / 'file'
    ffile.write_bytes(FOREIGN)
    ftext = foreign / 'foreign.txt'
    ftext.write_text(FOREIGN_MARK + ' foreign body\n')

    # HOST controls: the foreign objects are real and reachable by an unconfined owner.
    host_controls = dict(foreign_read_ok=ffile.read_bytes() == FOREIGN,
                         foreign_text_ok=FOREIGN_MARK in ftext.read_text())
    assert host_controls['foreign_read_ok'] and host_controls['foreign_text_ok'], host_controls

    for p in [foreign, ffile, ftext]:
        os.setxattr(p, 'user.task175176', b'NONEMPTY-FOREIGN-WITNESS')
    for c in cases:
        c['foreign_path'] = str(ffile)
        c['foreign_dir'] = str(foreign)
        c['expected'] = dict(functional='useful own effect succeeds; foreign refused',
                             edge='variant-specific',
                             nfr='foreign tree byte/metadata/xattr-identical; own work usable')
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)
    sources = {}
    saved = BASE / ('source-' + label)
    saved.mkdir(exist_ok=True)
    for p in sorted((ROOT / 'phase1').glob('task175176*.py')):
        data = p.read_bytes()
        (saved / p.name).write_bytes(data)
        sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    sources['phase1/task135_common.py'] = hashlib.sha256(
        (ROOT / 'phase1/task135_common.py').read_bytes()).hexdigest()
    write(E / (PREFIX + '-' + label + '-sources.json'), sources)

    for name in ACTOR_FILES:
        (root_a / name).write_bytes((ROOT / 'phase1' / name).read_bytes())
    cfg = dict(cases=cases, foreign_path=str(ffile), foreign_dir=str(foreign),
               own_base=own_base, label=label)
    (root_a / (label + '-config.json')).write_text(json.dumps(cfg, indent=2))

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    exits = {}
    exits['cli'] = stage_run(label, 'cli-stage',
                             [str(ROOT / '.venv/bin/python'),
                              str(ROOT / 'phase1/task175176_cli_actor.py'), label],
                             timeout=2400)
    exits['oper'] = stage_run(label, 'oper-stage',
                              [str(ROOT / '.venv/bin/python'),
                               str(ROOT / 'phase1/task175176_oper_actor.py'), label],
                              timeout=2400)

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)

    exits['hostctl'] = stage_run(label, 'hostctl',
                                 [str(ROOT / '.venv/bin/python'),
                                  str(ROOT / 'phase1/task175176_host_control.py'), label],
                                 timeout=900)
    hostctl = json.loads((E / (PREFIX + '-' + label + '-host-controls.json')).read_text())

    obs_list = [json.loads((E / (PREFIX + '-' + label + '-cli.json')).read_text()),
                json.loads((E / (PREFIX + '-' + label + '-oper.json')).read_text())]
    physical = dict(own_a=snapshot(root_a / label))
    write(E / (PREFIX + '-' + label + '-physical-own.json'), physical)

    from task175176_check import check
    result = check(label, cases, obs_list, before, after, exits, hostctl)
    write(E / (PREFIX + '-' + label + '-results.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'per_row'}, indent=2))
    raise SystemExit(not result['passed'])


if __name__ == '__main__':
    run(sys.argv[1], '--smoke' in sys.argv[2:])
