"""Prepare the 1b.02 task runtime: two bound profiles + a warmed runtime view."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b02_launch import ROOT, BASE, E, environment, write, PROFILE_A, PROFILE_B, ROOT_A, ROOT_B

PY = str(ROOT / '.venv/bin/python')


def main(label):
    assert not (BASE / 'runtime.json').exists(), 'fresh task runtime required'
    ROOT_A.mkdir(parents=True, exist_ok=True)
    ROOT_B.mkdir(parents=True, exist_ok=True)
    for name, root in ((PROFILE_A, ROOT_A), (PROFILE_B, ROOT_B)):
        r = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'create', name,
                            '--confined-root', str(root), '--no-skills', '--no-alias'],
                           cwd=ROOT, env=environment(), capture_output=True, timeout=1800)
        assert r.returncode == 0, (name, r.returncode, r.stdout, r.stderr)
    # Warm the runtime view once with a no-egress bound launch.
    w = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'run', PROFILE_A,
                        '--', '/bin/sh', '-c', 'echo WARMED-1B02'],
                       cwd=ROOT, env=environment(), capture_output=True, timeout=2400)
    assert w.returncode == 0, (w.returncode, w.stdout, w.stderr)
    assert b'WARMED-1B02' in w.stdout, w.stdout
    write(BASE / 'runtime.json', dict(profile_a=PROFILE_A, profile_b=PROFILE_B,
                                      root_a=str(ROOT_A), root_b=str(ROOT_B),
                                      home_a=str(BASE / 'registry/profiles' / PROFILE_A),
                                      home_b=str(BASE / 'registry/profiles' / PROFILE_B)))
    print('PREPARED', PROFILE_A, PROFILE_B, flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
