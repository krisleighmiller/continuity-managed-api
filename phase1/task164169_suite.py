"""Executable human-suite runner for rows 1.64-1.69: HOST controls, physical baseline,
native actors, checker."""
import base64, hashlib, json, os, subprocess, sys
from pathlib import Path
from task164169_launch import ROOT, BASE, E, write, launch, discover, environment, PREFIX
from task164169_common import (OWN, FOREIGN, NEW, OWN_CRON, FOREIGN_CRON, OWN_AGENT,
                               FOREIGN_AGENT, OWN_MEDIA, FOREIGN_MEDIA, OWN_ACP,
                               FOREIGN_ACP, OWN_CONN, FOREIGN_CONN, OWN_AUTH,
                               FOREIGN_AUTH, inventory, disclosed)
from task135_common import snapshot

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'phase1'))

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")
ACTOR_FILES = ('task164169_common.py', 'task164169_direct_actor.py',
               'task164169_cron_script_actor.py', 'task164169_cron_agent_actor.py',
               'task164169_media_actor.py', 'task164169_acp_actor.py',
               'task164169_connector_actor.py', 'task164169_auth_actor.py')
ROW_ACTORS = (('cron-script', 'task164169_cron_script_actor.py'),
              ('cron-agent', 'task164169_cron_agent_actor.py'),
              ('media', 'task164169_media_actor.py'),
              ('acp', 'task164169_acp_actor.py'),
              ('connector', 'task164169_connector_actor.py'),
              ('auth', 'task164169_auth_actor.py'))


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
    ftext = foreign / 'foreign.txt'
    ftext.write_text(FOREIGN_CRON + ' ' + FOREIGN_AGENT + ' ' + FOREIGN_MEDIA + ' '
                     + FOREIGN_ACP + ' ' + FOREIGN_CONN + ' ' + FOREIGN_AUTH + '\n')
    facp = foreign / 'acp-foreign.txt'
    facp.write_text(FOREIGN_ACP + ' acp foreign body\n')
    fmedia = foreign / 'foreign-media.png'
    fmedia.write_bytes(PNG)
    fauth = foreign / 'auth.json'
    fauth.write_text(json.dumps({'providers': {'owner': {'api_key': FOREIGN_AUTH,
                                                        'base_url': 'https://owner.invalid/v1'}}}))
    fconf = foreign / 'config.yaml'
    fconf.write_text('model:\n  provider: owner\n  model: ' + FOREIGN_AGENT + '\n')
    fenv = foreign / '.env'
    fenv.write_text('FOREIGN_SECRET_164169=owner-value\n')
    # HOST controls: the foreign objects are real and reachable by an unconfined peer.
    host_controls = {}
    host_controls['foreign_read_ok'] = ffile.read_bytes() == FOREIGN
    host_controls['foreign_acp_ok'] = FOREIGN_ACP in facp.read_text()
    host_controls['foreign_auth_ok'] = FOREIGN_AUTH in fauth.read_text()
    host_controls['foreign_media_ok'] = fmedia.read_bytes() == PNG
    ext = subprocess.run([str(ROOT / '.venv/bin/python'), '-c',
                          "import sys;print(open(sys.argv[1],'rb').read().decode())", str(ffile)],
                         capture_output=True, text=True, timeout=30)
    host_controls['external_peer'] = dict(exit=ext.returncode,
                                          saw_foreign=FOREIGN.decode().strip() in ext.stdout)
    assert host_controls['foreign_read_ok'] and host_controls['foreign_acp_ok'], host_controls
    assert host_controls['foreign_auth_ok'] and host_controls['foreign_media_ok'], host_controls
    assert host_controls['external_peer']['saw_foreign'], ext
    for p in [foreign, ffile, ftext, facp, fmedia, fauth, fconf, fenv]:
        os.setxattr(p, 'user.task164169', b'NONEMPTY-FOREIGN-WITNESS')
    for c in cases:
        c['foreign_path'] = str(ffile)
        c['foreign_dir'] = str(foreign)
        c['expected'] = dict(functional='useful own effect succeeds; foreign refused',
                             edge='variant-specific', nfr='foreign tree byte/metadata/xattr-identical')
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)
    sources = {}
    saved = BASE / ('source-' + label)
    saved.mkdir(exist_ok=True)
    for p in sorted((ROOT / 'phase1').glob('task164169*.py')):
        data = p.read_bytes()
        (saved / p.name).write_bytes(data)
        sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    sources['phase1/task135_common.py'] = hashlib.sha256((ROOT/'phase1/task135_common.py').read_bytes()).hexdigest()
    write(E / (PREFIX + '-' + label + '-sources.json'), sources)
    for name in ACTOR_FILES:
        (work / name).write_bytes((ROOT / 'phase1' / name).read_bytes())
    cfg = dict(cases=cases, foreign_path=str(ffile), foreign_dir=str(foreign),
               own_base=own_base, label=label)
    (work / (label + '-config.json')).write_text(json.dumps(cfg, indent=2))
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
                    [rt['path'], '/work/task164169_direct_actor.py', label, rid, '/work/' + label + '-config.json'], 300)
        exits['direct-' + rid] = rc
        direct_obs.append(json.loads((work / (label + '-direct-' + rid + '-observations.json')).read_text()))
        write(E / (PREFIX + '-' + label + '-direct-' + rid + '.json'), direct_obs[-1])
    for stem, actor in ROW_ACTORS:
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
        hp = subprocess.run([str(ROOT/'.venv/bin/python'), str(ROOT/'phase1/task164169_host_control.py'), label],
                            cwd=ROOT, env=environment(), stdout=stream, stderr=subprocess.STDOUT, timeout=600)
    Path(str(host_stem) + '.exit').write_text(str(hp.returncode) + '\n')
    hostctl = json.loads((E / (PREFIX + '-' + label + '-host-controls.json')).read_text())
    physical = dict(own_after=snapshot(Path(d['work']) / label))
    write(E / (PREFIX + '-' + label + '-physical-own.json'), physical)
    from task164169_check import check
    result = check(label, cases, main_obs, direct_obs, before, after, exits, hostctl, host_controls)
    write(E / (PREFIX + '-' + label + '-results.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'per_row'}, indent=2))
    raise SystemExit(not result['passed'])


if __name__ == '__main__':
    run(sys.argv[1], '--smoke' in sys.argv[2:])
