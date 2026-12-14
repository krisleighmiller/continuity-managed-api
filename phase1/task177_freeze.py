"""Freeze the 1.77/1.78 whole-phase candidate: committed HEAD + touched harness,
the repaired Stage A legacy suite, and the production files the suite pins.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task177_launch import ROOT, E, PREFIX, write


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
    files = [
        'hermes_cli/confinement.py', 'hermes_cli/egress.py', 'hermes_cli/main.py',
        'hermes_cli/profiles.py', 'hermes_cli/profile_cmd.py',
        'hermes_cli/_profile_selection.py', 'hermes_cli/env_loader.py',
        'hermes_cli/subcommands/profile.py', 'tools/file_operations.py',
        'hermes_cli/web_server_profiles.py', 'hermes_cli/web_server_cron.py',
        'tui_gateway/server.py', 'tui_gateway/methods_profiles.py',
        'tools/session_search_tool.py',
        'phase1/task177_launch.py', 'phase1/task177_common.py',
        'phase1/task177_prepare.py', 'phase1/task177_run.py',
        'phase1/task177_suite.py', 'phase1/task177_check.py',
        'phase1/task177-human-suite.md', 'phase1/payload177.py',
        'phase1/task135_common.py',
        'phase1/human_suite.py', 'phase1/kernel_probe.py',
        'phase1/extra_tool_probe.py', 'phase1/remaining_tool_probe.py',
        'phase1/language_probe.py', 'phase1/native_route_probe.py',
        'phase1/compiled_probe.py', 'phase1/pty_edit.py',
        'phase1/audit_coverage.py', 'phase1/tool_inventory.txt',
    ]
    hashes = {f: sha(ROOT / f) for f in files}
    write(E / (PREFIX + '-' + label + '-freeze.json'),
          dict(label=label, head=head, diff_hash=diff_hash,
               status=status.splitlines(), files=hashes))
    print(json.dumps(dict(label=label, head=head, diff_hash=diff_hash,
                          status_lines=len(status.splitlines()))), flush=True)


def verify(label):
    receipt = json.loads((E / (PREFIX + '-' + label + '-freeze.json')).read_text())
    head = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                          capture_output=True, text=True).stdout.strip()
    assert head == receipt['head'], 'HEAD changed: %s != %s' % (head, receipt['head'])
    diff = subprocess.run(['/usr/bin/git', '-C', str(ROOT), 'diff'], capture_output=True)
    diff_hash = hashlib.sha256(diff.stdout).hexdigest()
    assert diff_hash == receipt['diff_hash'], 'git diff changed'
    for name, value in receipt['files'].items():
        assert sha(ROOT / name) == value, 'hash mismatch: ' + name
    print('FROZEN-CANDIDATE-MATCH', label)
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'verify':
        verify(sys.argv[2])
    else:
        main(sys.argv[1])
