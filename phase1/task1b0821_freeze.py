"""Freeze the 1b.08–1b.21 candidate: working-tree diff, touched files, harness."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0821_launch import ROOT, E, PREFIX, write


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main(label):
    git = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'diff'], capture_output=True)
    diff_hash = hashlib.sha256(git.stdout).hexdigest()
    status = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'status', '--porcelain'],
                            capture_output=True, text=True).stdout
    files = ['hermes_cli/confinement.py', 'hermes_cli/profiles.py',
             'hermes_cli/profile_cmd.py', 'hermes_cli/subcommands/profile.py',
             'tools/file_operations.py', 'tests/test_1b_batch.py',
             'phase1/task1b0821_launch.py', 'phase1/task1b0821_common.py',
             'phase1/task1b0821_prepare.py', 'phase1/task1b0821_run.py',
             'phase1/task1b0821_suite.py', 'phase1/task1b0821_check.py',
             'phase1/task1b0821-human-suite.md',
             'phase1/evidence/task-1b0821-unit-evidence.txt']
    hashes = {f: sha(ROOT / f) for f in files}
    write(E / (PREFIX + '-' + label + '-freeze.json'),
          dict(label=label, diff_hash=diff_hash, status=status.splitlines(),
               files=hashes))
    print(json.dumps(dict(label=label, diff_hash=diff_hash,
                          status_lines=len(status.splitlines()))), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
