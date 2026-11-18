"""Review orchestrator: suite, regression, report, nfr, then freeze verifier."""
import json
import subprocess
import sys
from pathlib import Path

from task175176_launch import ROOT, E, environment, write, PREFIX
from task175176_freeze import verify


def main(label, freeze='candidate1'):
    assert label.replace('-', '').isalnum()
    if label != freeze:
        verify(freeze)
    py = str(ROOT / '.venv/bin/python')
    commands = [['phase1/task175176_run.py', label],
                ['phase1/task175176_run.py', label, '--regression'],
                ['phase1/task175176_report.py', label, label, label],
                ['phase1/task175176_run.py', label, '--nfr']]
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
        write(E / (PREFIX + '-' + label + '-review-progress.json'), completed)
        print(json.dumps(completed[-1]), flush=True)
        if p.returncode:
            return p.returncode
    return 0


if __name__ == '__main__':
    if sys.argv[1] == '--verify-only':
        verify(sys.argv[2])
    else:
        raise SystemExit(main(*sys.argv[1:]))
