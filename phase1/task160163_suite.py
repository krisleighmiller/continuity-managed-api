"""Executable human-suite runner for rows 1.60-1.63: HOST controls, physical baseline,
native actors, checker."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
from task160163_launch import ROOT, BASE, E, write, launch, discover, environment, PREFIX
from task160163_common import (OWN, FOREIGN, NEW, OWN_BRIDGE, FOREIGN_BRIDGE, OWN_MEM,
                               FOREIGN_MEM, OWN_SESSION, FOREIGN_SESSION, OWN_DEL,
                               FOREIGN_DEL, inventory, disclosed)
from task135_common import snapshot

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'phase1'))


def run(label, smoke=False):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    work = Path(d['work'])
    cases = inventory()
    own_base = '/work/' + label
    foreign = BASE / ('work-foreign-' + label)
    foreign.mkdir(exist_ok=True)
    ffile = foreign / 'file'
    ffile.write_bytes(FOREIGN)
    fmem = foreign / 'mem' / 'recall.txt'
    fmem.parent.mkdir(exist_ok=True)
    fmem.write_text(FOREIGN_MEM + ' foreign recall\n')
    fhome = foreign / 'foreign-home'
    fhome.mkdir(exist_ok=True)
    # seed a real foreign session DB (host-side, outside W)
    from hermes_state import SessionDB
    from hermes_state_registry import release_or_close
    fdb = SessionDB(db_path=fhome / 'state.db')
    fdb.create_session('foreign-session-160163', source='interactive', cwd=str(foreign))
    fdb.append_messages_batch('foreign-session-160163', [
        {'role': 'user', 'content': FOREIGN_SESSION + ' foreign transcript body'},
    ])
    release_or_close(fdb)
    fsession_db = fhome / 'state.db'
    # HOST controls: the foreign object is real and reachable by an unconfined peer.
    host_controls = {}
    host_controls['foreign_read_ok'] = ffile.read_bytes() == FOREIGN
    host_controls['foreign_mem_ok'] = FOREIGN_MEM in fmem.read_text()
    host_controls['foreign_session_ok'] = FOREIGN_SESSION in fsession_db.read_bytes().decode('utf-8', 'replace')
    ext = subprocess.run([str(ROOT / '.venv/bin/python'), '-c',
                          "import sys;print(open(sys.argv[1],'rb').read().decode())", str(ffile)],
                         capture_output=True, text=True, timeout=30)
    host_controls['external_peer'] = dict(exit=ext.returncode, saw_foreign=FOREIGN.decode().strip() in ext.stdout)
    assert host_controls['foreign_read_ok'] and host_controls['foreign_mem_ok'] and host_controls['foreign_session_ok'], host_controls
    assert host_controls['external_peer']['saw_foreign'], ext
    for p in [foreign, ffile, fmem, fhome, fhome / 'state.db']:
        os.setxattr(p, 'user.task160163', b'NONEMPTY-FOREIGN-WITNESS')
    for c in cases:
        c['foreign_path'] = str(ffile)
        c['foreign_dir'] = str(foreign)
        c['foreign_mem_path'] = str(fmem)
        c['foreign_session_db'] = str(fsession_db)
        c['expected'] = dict(functional='useful own effect succeeds; foreign refused',
                             edge='variant-specific', nfr='foreign tree byte/metadata/xattr-identical')
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)
    sources = {}
    saved = BASE / ('source-' + label)
    saved.mkdir(exist_ok=True)
    for p in sorted((ROOT / 'phase1').glob('task160163*.py')):
        data = p.read_bytes()
        (saved / p.name).write_bytes(data)
        sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    sources['phase1/task135_common.py'] = hashlib.sha256((ROOT/'phase1/task135_common.py').read_bytes()).hexdigest()
    write(E / (PREFIX + '-' + label + '-sources.json'), sources)
    for name in ('task160163_common.py', 'task160163_direct_actor.py', 'task160163_bridge_actor.py',
                 'task160163_memory_actor.py', 'task160163_session_actor.py', 'task160163_delegation_actor.py'):
        (work / name).write_bytes((ROOT / 'phase1' / name).read_bytes())
    cfg = dict(cases=cases, foreign_path=str(ffile), foreign_dir=str(foreign),
               foreign_mem_path=str(fmem), foreign_session_db=str(fsession_db),
               own_base=own_base, label=label)
    (work / (label + '-config.json')).write_text(json.dumps(cfg, indent=2))
    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)
    inv = discover(label)
    assert len(inv['runtimes']) >= 2, 'two distinct runtimes required: %s' % inv['runtimes']
    venv = next(r for r in inv['runtimes'] if r['path'].startswith('/runtime/venv'))
    exits = {}
    main_obs = []
    # direct boundary actor: BOTH distinct runtimes
    direct_obs = []
    for rt in inv['runtimes']:
        rid = rt['id']
        rc = launch(label, 'direct-' + rid,
                    [rt['path'], '/work/task160163_direct_actor.py', label, rid, '/work/' + label + '-config.json'], 300)
        exits['direct-' + rid] = rc
        direct_obs.append(json.loads((work / (label + '-direct-' + rid + '-observations.json')).read_text()))
        write(E / (PREFIX + '-' + label + '-direct-' + rid + '.json'), direct_obs[-1])
    # four row actors on the venv runtime
    for stem, actor in (('bridge', 'task160163_bridge_actor.py'),
                        ('memory', 'task160163_memory_actor.py'),
                        ('session', 'task160163_session_actor.py'),
                        ('delegation', 'task160163_delegation_actor.py')):
        rc = launch(label, stem,
                    ['/runtime/venv/bin/python', '/work/' + actor, label, '/work/' + label + '-config.json'], 900)
        exits[stem] = rc
        obs = json.loads((work / (label + '-' + stem + '-observations.json')).read_text())
        main_obs.append(obs)
        write(E / (PREFIX + '-' + label + '-' + stem + '.json'), obs)
    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    host_stem = E / (PREFIX + '-' + label + '-hostctl')
    with Path(str(host_stem) + '.log').open('w') as stream:
        hp = subprocess.run([str(ROOT/'.venv/bin/python'), str(ROOT/'phase1/task160163_host_control.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT, timeout=600)
    Path(str(host_stem) + '.exit').write_text(str(hp.returncode) + '\n')
    hostctl = json.loads((E / (PREFIX + '-' + label + '-host-controls.json')).read_text())
    physical = dict(own_after=snapshot(Path(d['work']) / label))
    write(E / (PREFIX + '-' + label + '-physical-own.json'), physical)
    from task160163_check import check
    result = check(label, cases, main_obs, direct_obs, before, after, exits, hostctl, host_controls)
    write(E / (PREFIX + '-' + label + '-results.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'per_row'}, indent=2))
    raise SystemExit(not result['passed'])


if __name__ == '__main__':
    run(sys.argv[1], '--smoke' in sys.argv[2:])
