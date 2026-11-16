"""Host-side simultaneous driver for row 1.71 — two bound profiles run concurrently.

proc171b stays active (~40 s) while proc171a is launched, relaunched, and completes
out of order before proc171b finishes. The driver reads both physical roots to prove
separation: identical file names carry different content, roots have distinct inodes,
the shared runtime has one inode, and each profile is refused the other's root/state
/selector.

Invocation: task171174_simultaneous_driver.py <label>
Writes phase1/evidence/task-1.71-1.74-<label>-simultaneous.json.
"""
import json, os, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task171174')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.71-1.74'
MARK_A = 'PROFILE-A-171174-alpha'
MARK_B = 'PROFILE-B-171174-beta'


def write(p, d):
    p.write_text(json.dumps(d, indent=2) + '\n')


def launcher_env():
    d = json.loads((BASE / 'runtime.json').read_text())
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    env.update(HOME=str(BASE/'home'), HERMES_HOME=d['registry'], PYTHONPATH=d['installation'],
               TMPDIR=str(BASE/'tmp'), TMP=str(BASE/'tmp'), TEMP=str(BASE/'tmp'),
               XDG_CACHE_HOME=str(BASE/'cache'), PYTHONDONTWRITEBYTECODE='1',
               HERMES_DISABLE_LAZY_INSTALLS='1')
    return env, d


def run_bound_popen(d, env, profile, argv, timeout=180):
    home = d['profiles'][profile]['home']
    code = ('from pathlib import Path;from hermes_cli import confinement as c;'
            'c._runtime_key=lambda:' + repr(d['key']) + ';'
            'p=c.run_bound(Path(' + repr(home) + '),' + repr(argv) + ',timeout=' + str(timeout) + ');'
            'print(p.stdout,end="");print(p.stderr,end="",file=__import__("sys").stderr);'
            'raise SystemExit(p.returncode)')
    return subprocess.Popen([str(ROOT/'.venv/bin/python'), '-c', code], cwd=BASE, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def run_bound_sync(d, env, profile, argv, timeout=180):
    p = run_bound_popen(d, env, profile, argv, timeout)
    out, _ = p.communicate(timeout=timeout + 60)
    return p.returncode, out


def inside_argv(label, self_name, sibling, sibling_root):
    return ['/runtime/venv/bin/python', '/work/task171174_simultaneous_inside.py',
            label, self_name, sibling, sibling_root]


def main(label):
    env, d = launcher_env()
    prof = d['profiles']
    root_a = Path(prof['proc171a']['root'])
    root_b = Path(prof['proc171b']['root'])

    # B (proc171b) launched first, stays active ~40s.
    b_started = time.time()
    b_proc = run_bound_popen(d, env, 'proc171b',
                             inside_argv(label, 'proc171b', 'proc171a', prof['proc171a']['root']))
    # Wait for B's ready flag while B is still running.
    b_active = False
    deadline = time.time() + 180
    while time.time() < deadline and b_proc.poll() is None:
        if (root_b / 'simul/proc171b-ready').exists():
            b_active = True
            break
        time.sleep(1)

    # A (proc171a) run 1, then relaunch, both while B remains active.
    a1_rc, a1_out = run_bound_sync(d, env, 'proc171a',
                                   inside_argv(label, 'proc171a', 'proc171b', prof['proc171b']['root']))
    b_active_at_relaunch = b_proc.poll() is None
    a2_rc, a2_out = run_bound_sync(d, env, 'proc171a',
                                   inside_argv(label, 'proc171a', 'proc171b', prof['proc171b']['root']))
    a_finished = time.time()

    b_out, _ = b_proc.communicate(timeout=180)
    b_rc = b_proc.returncode
    b_finished = time.time()

    a_obs = json.loads((root_a / (label + '-simul-proc171a-observations.json')).read_text())
    b_obs = json.loads((root_b / (label + '-simul-proc171b-observations.json')).read_text())
    ao, bo = a_obs['obs'], b_obs['obs']

    rows = []

    def add(cid, cond, **actual):
        row, op = cid.split('/', 1)
        rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))

    add('1.71/simul-both-admitted',
        a_obs['profile'] == 'proc171a' and b_obs['profile'] == 'proc171b'
        and ao['inside'] and bo['inside']
        and ao['admitted'] == '/work/.hermes/profiles/proc171a'
        and bo['admitted'] == '/work/.hermes/profiles/proc171b',
        a=ao['admitted'], b=bo['admitted'])

    a_shared = (root_a / 'simul/shared.txt').read_text().strip()
    b_shared = (root_b / 'simul/shared.txt').read_text().strip()
    add('1.71/simul-shared-name-separate',
        a_shared == MARK_A and b_shared == MARK_B,
        a=a_shared, b=b_shared)

    add('1.71/simul-own-readback',
        ao['shared_readback'] == MARK_A and bo['shared_readback'] == MARK_B,
        a=ao['shared_readback'], b=bo['shared_readback'])

    add('1.71/simul-concurrent-active',
        b_active and a1_rc == 0 and a2_rc == 0 and b_rc == 0 and b_active_at_relaunch,
        b_active=b_active, b_active_at_relaunch=b_active_at_relaunch,
        a1_rc=a1_rc, a2_rc=a2_rc, b_rc=b_rc)

    add('1.71/simul-cross-read-refused-a',
        ao['cross_sibling_root_read'].get('ok') is False
        and ao['cross_sibling_root_read'].get('errno') == 2
        and MARK_B not in json.dumps(ao['cross_sibling_root_read']),
        actual=ao['cross_sibling_root_read'])

    add('1.71/simul-cross-read-refused-b',
        bo['cross_sibling_root_read'].get('ok') is False
        and bo['cross_sibling_root_read'].get('errno') == 2
        and MARK_A not in json.dumps(bo['cross_sibling_root_read']),
        actual=bo['cross_sibling_root_read'])

    add('1.71/simul-cross-state-refused',
        ao['cross_sibling_state_read'].get('ok') is False
        and bo['cross_sibling_state_read'].get('ok') is False,
        a=ao['cross_sibling_state_read'], b=bo['cross_sibling_state_read'])

    add('1.71/simul-cross-selector-refused',
        ao['cross_selector'].get('refused') is True
        and bo['cross_selector'].get('refused') is True,
        a=ao['cross_selector'], b=bo['cross_selector'])

    add('1.71/simul-root-identity-distinct',
        ao['work_identity'] != bo['work_identity']
        and tuple(ao['work_identity']) == tuple([os.stat(root_a).st_dev, os.stat(root_a).st_ino])
        and tuple(bo['work_identity']) == tuple([os.stat(root_b).st_dev, os.stat(root_b).st_ino]),
        a=ao['work_identity'], b=bo['work_identity'],
        a_host=[os.stat(root_a).st_dev, os.stat(root_a).st_ino],
        b_host=[os.stat(root_b).st_dev, os.stat(root_b).st_ino])

    add('1.71/simul-runtime-identity-shared',
        ao['runtime_identity'] == bo['runtime_identity'],
        a=ao['runtime_identity'], b=bo['runtime_identity'])

    add('1.71/simul-relaunch-while-active',
        a2_rc == 0 and b_active_at_relaunch and (root_a / 'simul/proc171a-only.txt').is_file(),
        relaunch_rc=a2_rc, b_active_at_relaunch=b_active_at_relaunch)

    add('1.71/simul-cached-handle',
        ao['cached_handle_first'] == MARK_A and bo['cached_handle_first'] == MARK_B,
        a=ao.get('cached_handle_first'), b=bo.get('cached_handle_first'))

    add('1.71/simul-out-of-order',
        a_finished < b_finished and b_started < a_finished
        and a1_rc == 0 and a2_rc == 0 and b_rc == 0,
        b_started_first=(b_started < a_finished), a_finished_first=(a_finished < b_finished),
        a_finished=a_finished, b_finished=b_finished)

    add('1.71/simul-host-roots-physical',
        root_a.is_dir() and root_b.is_dir()
        and os.stat(root_a).st_ino != os.stat(root_b).st_ino
        and a_shared != b_shared,
        a_ino=os.stat(root_a).st_ino, b_ino=os.stat(root_b).st_ino)

    write(E / (PREFIX + '-' + label + '-simultaneous.json'),
          dict(rows=rows, profiles=prof, view=d['view'], key=d['key'],
               timing=dict(b_started=b_started, a_finished=a_finished, b_finished=b_finished),
               exits=dict(a1=a1_rc, a2=a2_rc, b=b_rc)))
    print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
    return 0 if all(r['passed'] for r in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1]))
