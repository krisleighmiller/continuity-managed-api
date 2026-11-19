"""Prepare the 1.77 task runtime: two bound profiles + one ordinary operator.

proc177a (root-a) and proc177b (root-b) are the simultaneous-roots pair;
oper177 is the ordinary operator profile for row 1.76's preserved-operator
controls. First label creates; later labels reuse the populated runtime.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task177_launch import (ROOT, BASE, E, environment, write,
                            PROFILE_A, ROOT_A, PROFILE_B, ROOT_B, OPER, REGISTRY)

PY = str(ROOT / '.venv/bin/python')


def main(label):
    assert not (BASE / 'runtime.json').exists(), 'fresh task runtime required'
    ROOT_A.mkdir(parents=True, exist_ok=True)
    ROOT_B.mkdir(parents=True, exist_ok=True)
    runs = []
    for profile, root in ((PROFILE_A, ROOT_A), (PROFILE_B, ROOT_B)):
        r = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'create', profile,
                            '--confined-root', str(root), '--no-skills', '--no-alias'],
                           cwd=ROOT, env=environment(), capture_output=True, timeout=1800)
        runs.append(dict(profile=profile, code=r.returncode,
                         stdout=r.stdout.decode('utf-8', 'replace'),
                         stderr=r.stderr.decode('utf-8', 'replace')))
        assert r.returncode == 0, runs[-1]
    r = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'create', OPER,
                        '--no-skills', '--no-alias'],
                       cwd=ROOT, env=environment(), capture_output=True, timeout=1800)
    runs.append(dict(profile=OPER, code=r.returncode,
                     stdout=r.stdout.decode('utf-8', 'replace'),
                     stderr=r.stderr.decode('utf-8', 'replace')))
    assert r.returncode == 0, runs[-1]
    write(BASE / 'runtime.json', dict(
        profile_a=PROFILE_A, root_a=str(ROOT_A),
        home_a=str(REGISTRY / 'profiles' / PROFILE_A),
        profile_b=PROFILE_B, root_b=str(ROOT_B),
        home_b=str(REGISTRY / 'profiles' / PROFILE_B),
        oper=OPER, oper_home=str(REGISTRY / 'profiles' / OPER)))
    write(E / ('task-1.77-' + label + '-prepare-extra.json'), dict(creates=runs))
    print('PREPARED', PROFILE_A, PROFILE_B, OPER, flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
