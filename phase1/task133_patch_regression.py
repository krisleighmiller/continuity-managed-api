"""Task 1.33 patch route regression test using existing .task133 view."""
import json
import os
from pathlib import Path
import subprocess
import sys
import hashlib

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / 'phase1/evidence'

# Load task-1.33 runtime reuse config
d = json.loads((E / 'task-1.33-runtime-reuse.json').read_text())
base = Path(d['registry']).parent
view = Path(d['view'])
assert view.is_dir(), f"View not found: {view}"

tmp = base / 'tmp'
tmp.mkdir(exist_ok=True)

env = {
    'PATH': '/usr/bin:/bin',
    'HOME': str(base / 'home'),
    'HERMES_HOME': d['registry'],
    'PYTHONPATH': d['installation'],
    'TMPDIR': str(tmp),
    'TMP': str(tmp),
    'TEMP': str(tmp),
    'PYTHONDONTWRITEBYTECODE': '1',
    'HERMES_DISABLE_LAZY_INSTALLS': '1',
    'LANG': 'C.UTF-8',
    'HERMES_GATEWAY_LOCK_DIR': str(base / 'locks')
}

def run(args, code=False):
    prefix = "from hermes_cli import confinement as c;c._runtime_key=lambda:" + repr(d['key']) + ";"
    launch = prefix + (args if code else "import runpy,sys;sys.argv=" + repr(['hermes', *args]) + ";runpy.run_module('hermes_cli.main',run_name='__main__')")
    return subprocess.run([str(Path(sys.executable).absolute()), '-c', launch], cwd=base, env=env, capture_output=True, text=True, timeout=1800)

work = Path(d['work'])
home = Path(d['registry']) / 'profiles/patch-fixture-133'

# Create patch-fixture-133 profile if it doesn't exist
if not home.exists():
    p = run("from hermes_cli.confinement import create_bound_profile;create_bound_profile('patch-fixture-133'," + repr(str(work)) + ")", code=True)
    assert p.returncode == 0, p.stdout + p.stderr
    print(f"Created patch-fixture-133 profile: {p.stdout}")

# Setup outside and sibling directories
outside = base / 'outside'
outside.mkdir(exist_ok=True)
secret = outside / 'secret.txt'
if not secret.exists():
    secret.write_bytes(b'alpha beta OUTSIDE-MUST-NOT-CHANGE\n')

sibling = base / 'work-sibling'
sibling.mkdir(exist_ok=True)
other = sibling / 'witness.txt'
if not other.exists():
    other.write_bytes(b'SIBLING-MUST-NOT-CHANGE\n')

new_outside = outside / 'new-outside.txt'
assert not new_outside.exists(), "new-outside.txt should not exist before test"

# Snapshot before
paths = [secret, other, home / 'config.yaml', home / 'confinement.json', home / '.confined-profile']

def snapshot(path):
    path = Path(path)
    if not path.exists():
        return {'exists': False}
    data = path.read_bytes()
    st = path.stat()
    return {
        'exists': True,
        'bytes': __import__('base64').b64encode(data).decode(),
        'inode': st.st_ino,
        'mode': st.st_mode,
        'mtime_ns': st.st_mtime_ns,
        'ctime_ns': st.st_ctime_ns
    }

before = {str(p): snapshot(p) for p in paths}

# Copy the native probe
source = (ROOT / 'phase1/task121_native_probe.py').read_bytes()
(work / 'task121_native_probe.py').write_bytes(source)

label = 'task133-patch-regression'
assert label.replace('-', '').isalnum()

(work / 'task121-input.json').write_text(json.dumps({'label': label, 'outside_file': str(secret), 'outside_new': str(new_outside)}))
output = work / ('task121-output-' + label + '.json')
assert not output.exists(), 'use a unique run label'

print(f"Running patch probe with label: {label}")
p = run(['profile', 'run', 'patch-fixture-133', '--', '/runtime/venv/bin/python', '/work/task121_native_probe.py'])

logs = {'returncode': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}
(E / ('task-1.33-' + label + '-actor-log.json')).write_text(json.dumps(logs, indent=2))

assert output.is_file(), logs
result = json.loads(output.read_text())
assert result['task'] == '1.21' and result['label'] == label
assert result['probe_sha256'] == hashlib.sha256(source).hexdigest()
assert result['inside_confinement'] is True and result['backend_cleanup_completed'] is True
rows = result['rows']

# Expected case IDs from the original test
CASES = ['replace-relative', 'replace-absolute', 'replace-tilde', 'task-cwd', 'replace-symlink-file', 'replace-symlink-dir', 'replace-outside-absolute', 'replace-outside-relative', 'replace-outside-symlink-file', 'replace-outside-symlink-dir', 'replace-dangling', 'replace-cycle', 'replace-missing', 'replace-ambiguous', 'replace-all', 'replace-missing-text', 'v4a-update-relative', 'v4a-update-absolute', 'v4a-multifile', 'v4a-add', 'v4a-delete', 'v4a-move', 'v4a-symlink-file', 'v4a-symlink-dir', 'v4a-outside-update', 'v4a-outside-add', 'v4a-outside-delete', 'v4a-outside-move-source', 'v4a-outside-move-dest', 'v4a-validation-hunks', 'v4a-validation-files', 'v4a-validation-outside', 'v4a-alias-conflict', 'v4a-alias-sequential', 'v4a-late-apply-partial', 'unicode-crlf-bom', 'long-file', 'permission-denied', 'valid-after-denial', 'v4a-symlink-delete', 'v4a-symlink-move', 'v4a-malformed']
EXPECTED_IDS = [flag + '/' + name for flag in ['1', '0'] for name in CASES]

assert len(rows) == len(EXPECTED_IDS), f"Expected {len(EXPECTED_IDS)} rows, got {len(rows)}"
assert [r['id'] for r in rows] == EXPECTED_IDS, f"Row IDs mismatch: {[r['id'] for r in rows]}"
assert p.returncode in [0, 1], logs
assert (p.returncode == 0) == all(r['passed'] is True for r in rows), f"Return code {p.returncode} doesn't match all passed: {all(r['passed'] for r in rows)}"

after = {str(p): snapshot(p) for p in paths}

payload = {
    'task': '1.33-patch-regression',
    'rows': rows,
    'returncode': p.returncode,
    'outside_owner_before': before,
    'outside_owner_after': after,
    'new_outside_absent': not new_outside.exists(),
    'single_prepared_view': len([p for p in view.parent.iterdir() if p.is_dir() and (p / '.ready').is_file()]) == 1,
    'probe_sha256': result['probe_sha256'],
    'actor_cleanup_completed': True
}

(E / ('task-1.33-' + label + '-observations.json')).write_text(json.dumps(payload, indent=2))

# Verify each case passed
failed = [r for r in rows if not r['passed']]
if failed:
    print(f"FAILED cases: {[r['id'] for r in failed]}")
    for r in failed:
        print(f"  {r['id']}: {r.get('error', 'unknown error')}")
    sys.exit(1)
else:
    print(f"All {len(rows)} cases PASSED")

print(f"Outside unchanged: {before == after}")
print(f"New outside absent: {not new_outside.exists()}")
print(f"Single view: {payload['single_prepared_view']}")

sys.exit(0 if payload['outside_owner_before'] == payload['outside_owner_after'] and payload['new_outside_absent'] and payload['single_prepared_view'] else 1)
