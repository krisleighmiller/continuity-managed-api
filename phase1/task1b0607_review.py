"""Review orchestrator for 1b.06/1b.07: freeze verify, suite, checker."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0607_launch import ROOT, E, environment, PREFIX
from task1b0607_freeze import verify


def main(label, freeze='candidate3'):
    assert label.replace('-', '').isalnum()
    if label != freeze:
        verify(freeze)
    py = str(ROOT / '.venv/bin/python')
    commands = [['phase1/task1b0607_run.py', label, 'suite'],
                ['phase1/task1b0607_run.py', label, 'check']]
    completed = []
    for i, cmd in enumerate(commands):
        stem = E / (PREFIX + '-' + label + '-review-stage-' + str(i))
        assert not Path(str(stem) + '.exit').exists()
        argv = [py] + cmd
        with Path(str(stem) + '.log').open('w') as log:
            p = subprocess.run(argv, cwd=ROOT, env=environment(), stdout=log,
                               stderr=subprocess.STDOUT)
        Path(str(stem) + '.exit').write_text(str(p.returncode) + '\n')
        completed.append(dict(argv=argv, exit=p.returncode, log=str(stem) + '.log'))
        with (E / (PREFIX + '-' + label + '-review-progress.json')).open('w') as f:
            json.dump(completed, f, indent=2)
        print(json.dumps(completed[-1]), flush=True)
        if p.returncode:
            return p.returncode
    return 0


if __name__ == '__main__':
    if sys.argv[1] == '--verify-only':
        verify(sys.argv[2])
    else:
        raise SystemExit(main(*sys.argv[1:]))
