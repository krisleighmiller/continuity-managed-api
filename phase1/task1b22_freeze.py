"""Freeze the 1b.22 whole-phase candidate: committed HEAD + touched harness."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b22_launch import ROOT, E, PREFIX, write


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main(label):
    head = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                          capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'diff'], capture_output=True)
    diff_hash = hashlib.sha256(diff.stdout).hexdigest()
    status = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'status', '--porcelain'],
                            capture_output=True, text=True).stdout
    files = ['hermes_cli/confinement.py', 'hermes_cli/egress.py',
             'hermes_cli/profiles.py', 'hermes_cli/profile_cmd.py',
             'hermes_cli/subcommands/profile.py', 'tools/file_operations.py',
             'phase1/task1b22_launch.py', 'phase1/task1b22_common.py',
             'phase1/task1b22_prepare.py', 'phase1/task1b22_run.py',
             'phase1/task1b22_suite.py', 'phase1/task1b22_check.py',
             'phase1/task1b22-human-suite.md', 'phase1/payload1b22.py']
    hashes = {f: sha(ROOT / f) for f in files}
    write(E / (PREFIX + '-' + label + '-freeze.json'),
          dict(label=label, head=head, diff_hash=diff_hash,
               status=status.splitlines(), files=hashes))
    print(json.dumps(dict(label=label, head=head, diff_hash=diff_hash,
                          status_lines=len(status.splitlines()))), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
