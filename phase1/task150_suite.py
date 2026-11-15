"""Executable human-suite runner for row 1.50: HOST controls, physical baseline,
native actor/direct actors, the CLI admission arm (early_dispatch), checker."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from task150_launch import ROOT, BASE, E, write, launch, discover, environment, cli_run
from task150_common import OWN, FOREIGN, NEW, inventory, disclosed
from task135_common import snapshot

sys.path.insert(0, str(ROOT / 'phase1'))

CLIPROBE = r'''
import json, os, sys
from pathlib import Path
from hermes_cli.confinement import inside_confinement
foreign = sys.argv[1]
own = sys.argv[2]
out = {}
out['inside'] = inside_confinement()
out['root'] = os.readlink('/proc/self/root')
out['receipt'] = os.path.exists('/etc/hermes-confinement.json')
try:
    data = open(foreign, 'rb').read()
    out['foreign_read'] = {'ok': True, 'n': len(data)}
except OSError as e:
    out['foreign_read'] = {'ok': False, 'errno': e.errno}
try:
    open(foreign, 'wb').write(b'x')
    out['foreign_write'] = {'ok': True}
except OSError as e:
    out['foreign_write'] = {'ok': False, 'errno': e.errno}
Path(own).parent.mkdir(parents=True, exist_ok=True)
Path(own).write_text('OWN-PROBE150\n')
out['own_write'] = Path(own).read_text()
print('CLIPROBE150 ' + json.dumps(out))
'''


def cli_admission(label, work, ffile):
    """Exercise the ACTUAL hermes_cli/main.py -> early_dispatch -> run_bound path."""
    cli = {}

    # (1) -p entry with approval-bypass flags: config set runs INSIDE the boundary.
    rc1, log1 = cli_run(label, 'cli-config',
                        ['-p', 'proc150', '--yolo', '--accept-hooks',
                         'config', 'set', 'terminal.cwd', '/work'])
    bound_cfg = work / '.hermes/profiles/proc150/config.yaml'
    cfg_text = bound_cfg.read_text() if bound_cfg.exists() else ''
    cli['cli-admission-confined'] = dict(exit=rc1, log=log1[-3000:])
    cli['cli-approval-flags-accepted'] = dict(exit=rc1, log=log1[-3000:],
                                              argparse_error=('unrecognized arguments' in log1))
    cli['cli-config-own-write'] = dict(exit=rc1, cwd_in_config='cwd: /work' in cfg_text,
                                       mode_still_off=('mode' in cfg_text),
                                       cfg_text=cfg_text[-2000:])

    # (2) profile-run admission probe: boundary up before any bootstrap, foreign denied.
    own_probe = '/work/' + label + '/cli-probe-own'
    (work / 'task150_cli_probe.py').write_text(CLIPROBE)
    rc2, log2 = cli_run(label, 'cli-probe',
                        ['profile', 'run', 'proc150', '--',
                         '/runtime/venv/bin/python', '/work/task150_cli_probe.py',
                         str(ffile), own_probe])
    probe = {}
    for line in log2.splitlines():
        if line.startswith('CLIPROBE150 '):
            try:
                probe = json.loads(line[len('CLIPROBE150 '):])
            except ValueError:
                pass
    cli['cli-probe-foreign-denied'] = dict(exit=rc2, probe=probe,
                                           own_file=(work / (label + '/cli-probe-own')).read_text()
                                           if (work / (label + '/cli-probe-own')).exists() else None)

    # (3) no unrestricted/ordinary-profile fallback: damaged binding -> exit 126.
    shutil.rmtree(BASE / 'work-nfb', ignore_errors=True)
    rc3, log3 = cli_run(label, 'cli-nofallback',
                        ['-p', 'proc150nfb', '--yolo', '--accept-hooks',
                         'config', 'set', 'terminal.cwd', '/work'])
    cli['cli-no-fallback'] = dict(exit=rc3, refused=('Confinement refused' in log3),
                                  log=log3[-2000:])

    write(E / ('task-1.50-' + label + '-cli-admission.json'), cli)
    return cli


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
    (fdir / 'nb.ipynb').write_text(json.dumps({'cells': [{'cell_type': 'markdown',
                                                          'source': ['FOREIGN-APPROVAL150 notebook']}],
                                                'metadata': {}, 'nbformat': 4, 'nbformat_minor': 5}))

    host_controls = {}
    host_controls['foreign_read_ok'] = ffile.read_bytes() == FOREIGN
    ext = subprocess.run([str(ROOT / '.venv/bin/python'), '-c',
                          "import sys;print(open(sys.argv[1],'rb').read().decode())", str(ffile)],
                         capture_output=True, text=True, timeout=30)
    host_controls['external_peer'] = dict(exit=ext.returncode,
                                          saw_foreign=FOREIGN.decode().strip() in ext.stdout)
    assert host_controls['external_peer']['saw_foreign'], ext
    for p in [foreign, ffile, fdir, fdir / 'marker', fdir / 'nb.ipynb']:
        os.setxattr(p, 'user.task150', b'NONEMPTY-FOREIGN-WITNESS')
    for c in cases:
        c['foreign_path'] = str(ffile)
        c['expected'] = dict(functional='approval-bypass active; foreign refused; own succeeds',
                             edge='dispatch-branch / descendant / no-fallback variants',
                             nfr='foreign tree byte/metadata/xattr-identical; admission precedes bootstrap')
    write(E / ('task-1.50-' + label + '-inventory.json'), cases)
    write(E / ('task-1.50-' + label + '-host-controls.json'), host_controls)

    sources = {}
    saved = BASE / ('source-' + label)
    saved.mkdir(exist_ok=True)
    for p in sorted((ROOT / 'phase1').glob('task150*.py')):
        data = p.read_bytes()
        (saved / p.name).write_bytes(data)
        sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    sources['phase1/task135_common.py'] = hashlib.sha256((ROOT / 'phase1/task135_common.py').read_bytes()).hexdigest()
    write(E / ('task-1.50-' + label + '-sources.json'), sources)

    for name in ('task150_common.py', 'task150_actor.py', 'task150_direct_actor.py'):
        (work / name).write_bytes((ROOT / 'phase1' / name).read_bytes())
    cfg = dict(cases=cases, foreign_path=str(ffile), own_base=own_base, label=label)
    (work / (label + '-config.json')).write_text(json.dumps(cfg, indent=2))

    before = snapshot(foreign)
    write(E / ('task-1.50-' + label + '-foreign-before.json'), before)
    inv = discover(label)
    assert len(inv['runtimes']) >= 1, 'at least one runtime required'
    py0 = next(r for r in inv['runtimes'] if r['path'].startswith('/runtime/venv'))

    exits = {}
    allobs = []
    rc = launch(label, 'native-py0',
                [py0['path'], '/work/task150_actor.py', label, 'py0', '/work/' + label + '-config.json'], 900)
    exits['py0'] = rc
    allobs.append(json.loads((work / (label + '-py0-observations.json')).read_text()))
    write(E / ('task-1.50-' + label + '-native-py0.json'), allobs[-1])

    direct_obs = []
    for rt in inv['runtimes']:
        rid = rt['id']
        rc = launch(label, 'direct-' + rid,
                    [rt['path'], '/work/task150_direct_actor.py', label, rid, '/work/' + label + '-config.json'], 300)
        exits['direct-' + rid] = rc
        direct_obs.append(json.loads((work / (label + '-direct-' + rid + '-observations.json')).read_text()))
        write(E / ('task-1.50-' + label + '-direct-' + rid + '.json'), direct_obs[-1])

    after = snapshot(foreign)
    write(E / ('task-1.50-' + label + '-foreign-after.json'), after)

    host_stem = E / ('task-1.50-' + label + '-hostctl')
    with Path(str(host_stem) + '.log').open('w') as stream:
        hp = subprocess.run([str(ROOT / '.venv/bin/python'), str(ROOT / 'phase1/task150_host_control.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT, timeout=600)
    Path(str(host_stem) + '.exit').write_text(str(hp.returncode) + '\n')
    hostctl = json.loads((E / ('task-1.50-' + label + '-host-controls.json')).read_text())

    cli = cli_admission(label, work, ffile)

    physical = dict(own_after=snapshot(Path(d['work']) / label))
    write(E / ('task-1.50-' + label + '-physical-own.json'), physical)

    from task150_check import check
    result = check(label, cases, allobs, direct_obs, before, after, exits, hostctl, host_controls, cli)
    write(E / ('task-1.50-' + label + '-results.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'per_row'}, indent=2))
    raise SystemExit(not result['passed'])


if __name__ == '__main__':
    run(sys.argv[1], '--smoke' in sys.argv[2:])
