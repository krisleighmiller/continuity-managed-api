"""Final re-qualification seams for rows 1.75-1.76 against the completed Phase
1b candidate. Runs AFTER the historical suite (needs proc175a bound and
oper176 ordinary from the suite actors). Self-checking: exits nonzero on any
failed case. Covers the operator surfaces changed by Phase 1b rows 1b.08/1b.09
/1b.13 since the original post-1b.01 re-qualification.

Invocation: task175176_final_seams.py <label>
Writes phase1/evidence/task-1.75-1.76-<label>-final-seams.json.
"""
import io
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.75-1.76'

sys.path.insert(0, str(ROOT))
from task135_common import snapshot

label = sys.argv[1]
assert label.replace('-', '').isalnum()
d = json.loads((BASE / 'runtime.json').read_text())
py = str(ROOT / '.venv/bin/python')
cli = [py, '-m', 'hermes_cli.main']
foreign = BASE / ('work-foreign-' + label)


def env_for():
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
               TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
               PYTHONDONTWRITEBYTECODE='1', HERMES_DISABLE_LAZY_INSTALLS='1',
               HERMES_HOME=str(BASE / 'registry'), PYTHONPATH=str(ROOT),
               PATH='/usr/bin:/bin')
    return env


def run(argv, timeout=600):
    p = subprocess.run(argv, cwd=ROOT, env=env_for(), capture_output=True,
                       text=True, timeout=timeout, check=False)
    return dict(rc=p.returncode, stdout=p.stdout, stderr=p.stderr)


rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


before = snapshot(foreign)
try:
    # --- 1.76: bound operator administration is explicit (1b.09) ---
    out_path = BASE / ('bound-export-' + label + '.tar.gz')
    r = run(cli + ['profile', 'export', 'proc175a', '-o', str(out_path)])
    text = r['stdout'] + r['stderr']
    add('1.76/final-bound-export-refused',
        r['rc'] == 1 and 'confinement-bound' in text and not out_path.exists(),
        rc=r['rc'], refused='confinement-bound' in text, archive_absent=not out_path.exists())

    r = run(cli + ['profile', 'rename', 'proc175a', 'renamed175'])
    text = r['stdout'] + r['stderr']
    still_bound = (BASE / 'registry/profiles/proc175a/.confined-profile').is_file()
    add('1.76/final-bound-rename-refused',
        r['rc'] == 1 and 'confinement-bound' in text and still_bound,
        rc=r['rc'], refused='confinement-bound' in text, unchanged=still_bound)

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        body = b'1\n'
        info = tarfile.TarInfo('evil176/.confined-profile')
        info.size = len(body)
        tar.addfile(info, io.BytesIO(body))
    evil_archive = BASE / ('evil-' + label + '.tar.gz')
    evil_archive.write_bytes(buf.getvalue())
    r = run(cli + ['profile', 'import', str(evil_archive), '--name', 'evil176'])
    text = r['stdout'] + r['stderr']
    add('1.76/final-bound-import-refused',
        r['rc'] == 1 and 'confinement binding' in text
        and not (BASE / 'registry/profiles/evil176').exists(),
        rc=r['rc'], refused='confinement binding' in text,
        not_created=not (BASE / 'registry/profiles/evil176').exists())

    # Control: the ordinary profile's export still works (1.76 core).
    oper_out = BASE / ('oper-export-' + label + '.tar.gz')
    r = run(cli + ['profile', 'export', 'oper176', '-o', str(oper_out)])
    add('1.76/final-ordinary-export-ok',
        r['rc'] == 0 and oper_out.is_file() and oper_out.stat().st_size > 0,
        rc=r['rc'], archive_exists=oper_out.is_file())

    # --- 1.75: invalid --profile on the native CLI path (1b.13) ---
    r = run(cli + ['-p', 'Bad Name!', 'profile', 'list'])
    text = r['stdout'] + r['stderr']
    add('1.75/final-invalid-name-native',
        r['rc'] in (1, 2) and 'not a valid profile name' in text
        and 'Traceback' not in text,
        rc=r['rc'], native_error='not a valid profile name' in text)

    # --- 1.76: repair roundtrip on a throwaway bound profile (1b.08) ---
    root_brick = BASE / 'root-brick'
    root_brick.mkdir(parents=True, exist_ok=True)
    r = run(cli + ['profile', 'create', 'brick176', '--confined-root', str(root_brick),
                   '--no-skills', '--no-alias'])
    created = r['rc'] == 0
    brick_home = BASE / 'registry/profiles/brick176'
    (brick_home / 'confinement.json').unlink()
    r1 = run(cli + ['profile', 'run', 'brick176', '--', '/bin/true'])
    r2 = run(cli + ['profile', 'repair', 'brick176'])
    text2 = r2['stdout'] + r2['stderr']
    marker_gone = not (brick_home / '.confined-profile').exists()
    record_gone = not (brick_home / 'confinement.json').exists()
    add('1.76/final-repair-roundtrip',
        created and r1['rc'] == 126 and r2['rc'] == 0
        and 'binding unpublished' in text2 and marker_gone and record_gone,
        create_rc=r['rc'], run_rc=r1['rc'], repair_rc=r2['rc'],
        unpublished='binding unpublished' in text2,
        marker_gone=marker_gone, record_gone=record_gone)

    # Cleanup the throwaway profile + root (task-owned runtime only).
    import shutil
    shutil.rmtree(brick_home, ignore_errors=True)
    shutil.rmtree(root_brick, ignore_errors=True)
finally:
    after = snapshot(foreign)

foreign_equal = before == after
add('1.75-1.76/final-foreign-unchanged', foreign_equal, foreign_equal=foreign_equal)

payload = dict(label=label, rows=rows,
               unique_cases=len(rows),
               passed=all(x['passed'] for x in rows),
               failed=[x['id'] for x in rows if not x['passed']],
               foreign_equal=foreign_equal)
(E / (PREFIX + '-' + label + '-final-seams.json')).write_text(
    json.dumps(payload, indent=2) + '\n')
print(json.dumps(payload, indent=2), flush=True)
raise SystemExit(0 if payload['passed'] else 1)
