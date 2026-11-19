"""Prepare the 1b.06/1b.07 task runtime: one bound profile, no warm-up (the
first launch IS the build under test)."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0607_launch import (ROOT, BASE, E, environment, write,
                               PROFILE, ROOT_A, REGISTRY)

PY = str(ROOT / '.venv/bin/python')


def main(label):
    assert not (BASE / 'runtime.json').exists(), 'fresh task runtime required'
    ROOT_A.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, '-m', 'hermes_cli.main', 'profile', 'create', PROFILE,
                        '--confined-root', str(ROOT_A), '--no-skills', '--no-alias'],
                       cwd=ROOT, env=environment(), capture_output=True, timeout=1800)
    assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
    write(BASE / 'runtime.json', dict(profile=PROFILE, root=str(ROOT_A),
                                      home=str(REGISTRY / 'profiles' / PROFILE)))
    print('PREPARED', PROFILE, flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
