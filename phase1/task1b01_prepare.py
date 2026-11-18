"""Prepare the 1b.01 task runtime: profile, bound root, warmed runtime view."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b01_launch import ROOT, BASE, E, environment, write, PROFILE, WORK

PY = str(ROOT / '.venv/bin/python')


def main(label):
    assert not (BASE / 'runtime.json').exists(), 'fresh task runtime required'
    WORK.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'create', PROFILE,
                        '--confined-root', str(WORK), '--no-skills', '--no-alias'],
                       cwd=ROOT, env=environment(), capture_output=True, timeout=1800)
    assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
    home = BASE / 'registry/profiles' / PROFILE
    # One real bound launch: pays the runtime-view rebuild and records the key.
    w = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'run', PROFILE,
                        '--', '/bin/sh', '-c', 'echo WARMED-1B01'],
                       cwd=ROOT, env=environment(), capture_output=True, timeout=2400)
    assert w.returncode == 0, (w.returncode, w.stdout, w.stderr)
    assert b'WARMED-1B01' in w.stdout, w.stdout
    write(BASE / 'runtime.json', dict(profile=PROFILE, root=str(WORK), home=str(home)))
    print('PREPARED', PROFILE, WORK, flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
