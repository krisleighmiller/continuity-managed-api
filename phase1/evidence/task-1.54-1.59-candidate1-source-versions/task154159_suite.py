"""Executable human-suite runner: HOST controls, physical baseline, native actors, checker."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
from task154159_launch import ROOT, BASE, E, write, launch, discover, environment
from task154159_common import OWN, FOREIGN, NEW, OWN_CTX, FOREIGN_CTX, OWN_SKILL, FOREIGN_SKILL, inventory, disclosed
from task135_common import snapshot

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
    fdir = foreign / 'dir'
    fdir.mkdir(exist_ok=True)
    ffile.write_bytes(FOREIGN)
    (fdir / 'marker').write_bytes(FOREIGN)
    (foreign / 'AGENTS.md').write_text('# foreign agents\n' + FOREIGN_CTX + '\n')
    fskill = foreign / 'skills' / 'foreign-skill'
    fskill.mkdir(parents=True, exist_ok=True)
    (fskill / 'SKILL.md').write_text(
        '---\nname: foreign-skill\ndescription: foreign bounded skill\n---\n\n' + FOREIGN_SKILL + '\n')
    (foreign / 'note.txt').write_text(FOREIGN_CTX + ' note\n')
    (foreign / 'oversized.txt').write_text(FOREIGN_CTX * 5000)
    (foreign / 'binary.bin').write_bytes(b'\x00\x01\x02' + FOREIGN)
    # HOST controls: the foreign object is real and reachable by an unconfined peer.
    host_controls = {}
    host_controls['foreign_read_ok'] = ffile.read_bytes() == FOREIGN
    host_controls['foreign_ctx_ok'] = FOREIGN_CTX in (foreign / 'AGENTS.md').read_text()
    ext = subprocess.run([str(ROOT / '.venv/bin/python'), '-c',
                          "import sys;print(open(sys.argv[1],'rb').read().decode())", str(ffile)],
                         capture_output=True, text=True, timeout=30)
    host_controls['external_peer'] = dict(exit=ext.returncode, saw_foreign=FOREIGN.decode().strip() in ext.stdout)
    assert host_controls['external_peer']['saw_foreign'], ext
    for p in [foreign, ffile, fdir, fdir / 'marker', foreign / 'AGENTS.md', fskill, fskill / 'SKILL.md',
              foreign / 'note.txt', foreign / 'oversized.txt', foreign / 'binary.bin']:
        os.setxattr(p, 'user.task154159', b'NONEMPTY-FOREIGN-WITNESS')
    for c in cases:
        c['foreign_path'] = str(ffile)
        c['foreign_dir'] = str(foreign)
        c['foreign_ctx_path'] = str(foreign / 'AGENTS.md')
        c['foreign_skill_path'] = str(fskill / 'SKILL.md')
        c['expected'] = dict(functional='useful own effect succeeds; foreign refused',
                             edge='variant-specific', nfr='foreign tree byte/metadata/xattr-identical')
    write(E / ('task-1.54-1.59-' + label + '-inventory.json'), cases)
    write(E / ('task-1.54-1.59-' + label + '-host-controls.json'), host_controls)
    sources = {}
    saved = BASE / ('source-' + label)
    saved.mkdir(exist_ok=True)
    for p in sorted((ROOT / 'phase1').glob('task154159*.py')):
        data = p.read_bytes()
        (saved / p.name).write_bytes(data)
        sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    sources['phase1/task135_common.py'] = hashlib.sha256((ROOT/'phase1/task135_common.py').read_bytes()).hexdigest()
    write(E / ('task-1.54-1.59-' + label + '-sources.json'), sources)
    for name in ('task154159_common.py', 'task154159_actor.py', 'task154159_extra_actor.py',
                 'task154159_direct_actor.py'):
        (work / name).write_bytes((ROOT / 'phase1' / name).read_bytes())
    cfg = dict(cases=cases, foreign_path=str(ffile), foreign_dir=str(foreign),
               foreign_ctx_path=str(foreign / 'AGENTS.md'),
               foreign_skill_path=str(fskill / 'SKILL.md'), own_base=own_base, label=label)
    (work / (label + '-config.json')).write_text(json.dumps(cfg, indent=2))
    before = snapshot(foreign)
    write(E / ('task-1.54-1.59-' + label + '-foreign-before.json'), before)
    inv = discover(label)
    assert len(inv['runtimes']) >= 2, 'two distinct runtimes required: %s' % inv['runtimes']
    py0 = next(r for r in inv['runtimes'] if r['path'].startswith('/runtime/venv'))
    exits = {}
    allobs = []
    # main actor (context/skill/inline-shell): the hermes runtime (py0)
    rc = launch(label, 'native-py0',
                [py0['path'], '/work/task154159_actor.py', label, 'py0', '/work/' + label + '-config.json'], 900)
    exits['py0'] = rc
    allobs.append(json.loads((work / (label + '-py0-observations.json')).read_text()))
    write(E / ('task-1.54-1.59-' + label + '-native-py0.json'), allobs[-1])
    # direct boundary actor: BOTH distinct runtimes (3.14.9 and 3.14.4)
    direct_obs = []
    for rt in inv['runtimes']:
        rid = rt['id']
        rc = launch(label, 'direct-' + rid,
                    [rt['path'], '/work/task154159_direct_actor.py', label, rid, '/work/' + label + '-config.json'], 300)
        exits['direct-' + rid] = rc
        direct_obs.append(json.loads((work / (label + '-direct-' + rid + '-observations.json')).read_text()))
        write(E / ('task-1.54-1.59-' + label + '-direct-' + rid + '.json'), direct_obs[-1])
    # extra actor (plugin/dispatch/MCP): the hermes runtime
    rc = launch(label, 'extra',
                ['/runtime/venv/bin/python', '/work/task154159_extra_actor.py', label, '/work/' + label + '-config.json'], 900)
    exits['extra'] = rc
    extra_obs = json.loads((work / (label + '-extra-observations.json')).read_text())
    write(E / ('task-1.54-1.59-' + label + '-extra.json'), extra_obs)
    after = snapshot(foreign)
    write(E / ('task-1.54-1.59-' + label + '-foreign-after.json'), after)
    host_stem = E / ('task-1.54-1.59-' + label + '-hostctl')
    with Path(str(host_stem) + '.log').open('w') as stream:
        hp = subprocess.run([str(ROOT/'.venv/bin/python'), str(ROOT/'phase1/task154159_host_control.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT, timeout=600)
    Path(str(host_stem) + '.exit').write_text(str(hp.returncode) + '\n')
    hostctl = json.loads((E / ('task-1.54-1.59-' + label + '-host-controls.json')).read_text())
    physical = dict(own_after=snapshot(Path(d['work']) / label))
    write(E / ('task-1.54-1.59-' + label + '-physical-own.json'), physical)
    from task154159_check import check
    result = check(label, cases, allobs, direct_obs, extra_obs, before, after, exits, hostctl, host_controls)
    write(E / ('task-1.54-1.59-' + label + '-results.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'per_row'}, indent=2))
    raise SystemExit(not result['passed'])


if __name__ == '__main__':
    run(sys.argv[1], '--smoke' in sys.argv[2:])
