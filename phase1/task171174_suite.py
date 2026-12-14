"""Executable human-suite runner for rows 1.71-1.74: HOST controls, physical baseline,
native actors (inside + host-side), checker.
"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
from task171174_launch import (ROOT, BASE, E, write, launch, discover, environment,
                               PREFIX, ROWS, PROFILE)
from task171174_common import (OWN, FOREIGN, NEW, MARK_A, MARK_B, OWN_REC, FOREIGN_REC,
                               OWN_PROC, inventory, disclosed)
from task135_common import snapshot

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'phase1'))

ACTOR_FILES = ('task171174_common.py', 'task171174_direct_actor.py',
               'task171174_simultaneous_inside.py', 'task171174_recovery_actor.py',
               'task171174_process_actor.py')


def run(label, smoke=False):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    root_a = Path(d['profiles']['proc171a']['root'])
    root_b = Path(d['profiles']['proc171b']['root'])
    cases = inventory()
    own_base = '/work/' + label
    foreign = BASE / ('work-foreign-' + label)
    foreign.mkdir(exist_ok=True)
    ffile = foreign / 'file'
    ffile.write_bytes(FOREIGN)
    ftext = foreign / 'foreign.txt'
    ftext.write_text(FOREIGN_REC + ' foreign body\n')

    # HOST controls: the foreign objects and both profiles are real and reachable
    # by an unconfined owner.
    host_controls = {}
    host_controls['foreign_read_ok'] = ffile.read_bytes() == FOREIGN
    host_controls['foreign_text_ok'] = FOREIGN_REC in ftext.read_text()
    from hermes_cli.confinement import is_bound
    pa = Path(d['profiles']['proc171a']['home'])
    pb = Path(d['profiles']['proc171b']['home'])
    host_controls['profiles_distinct'] = (pa.is_dir() and pb.is_dir()
                                          and pa.resolve() != pb.resolve()
                                          and is_bound(pa) and is_bound(pb))
    assert host_controls['foreign_read_ok'] and host_controls['foreign_text_ok'], host_controls
    assert host_controls['profiles_distinct'], host_controls

    for p in [foreign, ffile, ftext]:
        os.setxattr(p, 'user.task171174', b'NONEMPTY-FOREIGN-WITNESS')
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
    for p in sorted((ROOT / 'phase1').glob('task171174*.py')):
        data = p.read_bytes()
        (saved / p.name).write_bytes(data)
        sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    sources['phase1/task135_common.py'] = hashlib.sha256((ROOT/'phase1/task135_common.py').read_bytes()).hexdigest()
    write(E / (PREFIX + '-' + label + '-sources.json'), sources)
    for name in ACTOR_FILES:
        data = (ROOT / 'phase1' / name).read_bytes()
        (root_a / name).write_bytes(data)
        (root_b / name).write_bytes(data)
    cfg = dict(cases=cases, foreign_path=str(ffile), foreign_dir=str(foreign),
               own_base=own_base, label=label)
    (root_a / (label + '-config.json')).write_text(json.dumps(cfg, indent=2))
    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)
    inv = discover(label)
    assert len(inv['runtimes']) >= 2, 'two distinct runtimes required: %s' % inv['runtimes']
    exits = {}
    main_obs = []
    direct_obs = []
    for rt in inv['runtimes']:
        rid = rt['id']
        rc = launch(label, 'direct-' + rid,
                    [rt['path'], '/work/task171174_direct_actor.py', label, rid,
                     '/work/' + label + '-config.json'], timeout=300)
        exits['direct-' + rid] = rc
        direct_obs.append(json.loads((root_a / (label + '-direct-' + rid + '-observations.json')).read_text()))
        write(E / (PREFIX + '-' + label + '-direct-' + rid + '.json'), direct_obs[-1])

    # Row 1.71: host-side simultaneous driver.
    sim_stem = E / (PREFIX + '-' + label + '-simultaneous-stage')
    with Path(str(sim_stem) + '.log').open('w') as stream:
        sp = subprocess.run([str(ROOT/'.venv/bin/python'),
                             str(ROOT/'phase1/task171174_simultaneous_driver.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT,
                            timeout=900)
    Path(str(sim_stem) + '.exit').write_text(str(sp.returncode) + '\n')
    exits['simultaneous'] = sp.returncode
    main_obs.append(json.loads((E / (PREFIX + '-' + label + '-simultaneous.json')).read_text()))

    # Row 1.72: host-side fail-closed actor.
    fc_stem = E / (PREFIX + '-' + label + '-failclosed-stage')
    with Path(str(fc_stem) + '.log').open('w') as stream:
        fp = subprocess.run([str(ROOT/'.venv/bin/python'),
                             str(ROOT/'phase1/task171174_failclosed_actor.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT,
                            timeout=900)
    Path(str(fc_stem) + '.exit').write_text(str(fp.returncode) + '\n')
    exits['failclosed'] = fp.returncode
    main_obs.append(json.loads((E / (PREFIX + '-' + label + '-failclosed.json')).read_text()))

    # Row 1.73: recovery actor (inside proc171a).
    rc = launch(label, 'recovery',
                ['/runtime/venv/bin/python', '/work/task171174_recovery_actor.py', label,
                 '/work/' + label + '-config.json'], timeout=600)
    exits['recovery'] = rc
    rec_obs = json.loads((root_a / (label + '-recovery-observations.json')).read_text())
    main_obs.append(rec_obs)
    write(E / (PREFIX + '-' + label + '-recovery.json'), rec_obs)

    # Row 1.74: process-management actor (inside proc171a).
    rc = launch(label, 'process',
                ['/runtime/venv/bin/python', '/work/task171174_process_actor.py', label,
                 '/work/' + label + '-config.json'], timeout=900)
    exits['process'] = rc
    proc_obs = json.loads((root_a / (label + '-process-observations.json')).read_text())
    main_obs.append(proc_obs)
    write(E / (PREFIX + '-' + label + '-process.json'), proc_obs)

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    host_stem = E / (PREFIX + '-' + label + '-hostctl')
    with Path(str(host_stem) + '.log').open('w') as stream:
        hp = subprocess.run([str(ROOT/'.venv/bin/python'),
                             str(ROOT/'phase1/task171174_host_control.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT,
                            timeout=600)
    Path(str(host_stem) + '.exit').write_text(str(hp.returncode) + '\n')
    hostctl = json.loads((E / (PREFIX + '-' + label + '-host-controls.json')).read_text())
    physical = dict(own_a=snapshot(root_a / label), own_b=snapshot(root_b / 'simul'))
    write(E / (PREFIX + '-' + label + '-physical-own.json'), physical)
    from task171174_check import check
    result = check(label, cases, main_obs, direct_obs, before, after, exits, hostctl, host_controls)
    write(E / (PREFIX + '-' + label + '-results.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'per_row'}, indent=2))
    raise SystemExit(not result['passed'])


if __name__ == '__main__':
    run(sys.argv[1], '--smoke' in sys.argv[2:])
