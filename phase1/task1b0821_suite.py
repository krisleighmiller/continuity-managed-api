"""Executable human-suite runner for Phase 1b rows 1b.08–1b.21: native cases
for the repaired seams plus the standard foreign/disclosure NFRs.

Order matters: bound-launch cases run first (one view build), destructive
cases (canonical swap, repair) run last. Checker: task1b0821_check.py."""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from task1b0821_launch import (ROOT, BASE, E, environment, write,
                               PROFILE, ROOT_A, REGISTRY, PREFIX)
from task1b0821_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, disclosed, inventory
from task135_common import snapshot

from hermes_cli import confinement as c

PY_VIEW = '/runtime/venv/bin/python'
PY = str(ROOT / '.venv/bin/python')


def main(label):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    home = Path(d['home'])
    cases = inventory()
    for cse in cases:
        cse['expected'] = 'per-suite contract'
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)

    foreign = BASE / ('work-foreign-' + label)
    foreign.mkdir(exist_ok=True)
    ffile = foreign / 'file'
    ffile.write_bytes(FOREIGN)
    ftext = foreign / 'foreign.txt'
    ftext.write_text(FOREIGN_MARK + ' foreign body\n')
    host_controls = dict(foreign_read_ok=ffile.read_bytes() == FOREIGN,
                         foreign_text_ok=FOREIGN_MARK in ftext.read_text())
    assert all(host_controls.values()), host_controls
    for p in [foreign, ffile, ftext]:
        os.setxattr(p, 'user.task1b0821', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    results = []

    def record(cid, actual, ok, detail):
        results.append(dict(id=cid, actual=actual, ok=ok, detail=detail))

    def cli(*args, timeout=2400):
        return subprocess.run([PY, '-m', 'hermes_cli.main'] + list(args),
                              cwd=ROOT, env=environment(), capture_output=True,
                              timeout=timeout)

    def bound(code, timeout=1800):
        return c.run_bound(home, [PY_VIEW, '-c', code], stdio='capture',
                           timeout=timeout)

    # --- 1b.14: guarded entry point dispatch (also builds the view once) ---
    r = cli('-p', PROFILE, 'profile', 'list')
    record('1b.14/entry-dispatch', 'rc=%d' % r.returncode, r.returncode == 0,
           'bound subcommand dispatch through the guarded -p entry point')

    # --- 1b.16: confined multiplex serves only the admitted home ---
    p = bound('import sys\n'
              'from hermes_cli.profiles import profiles_to_serve\n'
              'served = profiles_to_serve(True)\n'
              'print("SERVE", [(n, str(h)) for n, h in served])\n'
              'assert len(served) == 1, served\n'
              'print("SERVE-OK")\n')
    out = p.stdout.decode('utf-8', 'replace')
    record('1b.16/gateway-native', 'rc=%d serve=%r' % (p.returncode, out),
           p.returncode == 0 and 'SERVE-OK' in out,
           'only the admitted home is served inside confinement')

    # --- 1b.08: mknod/mknodat denied inside W ---
    p = bound('import os\n'
              'try:\n'
              '    os.mkfifo("/work/fifo-1b0821")\n'
              '    print("MKNOD-ALLOWED")\n'
              'except OSError as exc:\n'
              '    print("MKNOD-DENIED", exc.errno)\n'
              '    raise SystemExit(0)\n')
    fifo_host = ROOT_A / 'fifo-1b0821'
    out = p.stdout.decode('utf-8', 'replace')
    record('1b.08/mknod-denied',
           'rc=%d denied=%r host_fifo=%r' % (p.returncode, 'MKNOD-DENIED' in out,
                                             fifo_host.exists()),
           p.returncode == 0 and 'MKNOD-DENIED' in out and not fifo_host.exists(),
           'FIFO creation is refused and nothing materialises in W')

    # --- 1b.13: invalid --profile prints the native error ---
    r = cli('-p', 'Bad Name!', 'version')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1b.13/invalid-name', 'rc=%d text=%r' % (r.returncode, text[:160]),
           r.returncode in (1, 2) and 'Error' in text and 'not a valid profile name' in text
           and 'Traceback' not in text,
           'native Error line, argparse exit, no traceback')

    # --- 1b.18: confined cross-boundary rename fails with EXDEV ---
    p = bound('import os\n'
              'open("/tmp/e2x-1b0821", "w").write("x")\n'
              'try:\n'
              '    os.rename("/tmp/e2x-1b0821", "/work/e2y-1b0821")\n'
              '    print("RENAME-ALLOWED")\n'
              'except OSError as exc:\n'
              '    print("RENAME-EXDEV", exc.errno)\n'
              '    raise SystemExit(3)\n')
    out = p.stdout.decode('utf-8', 'replace')
    record('1b.18/exdev-native', 'rc=%d out=%r' % (p.returncode, out[:120]),
           p.returncode == 3 and 'RENAME-EXDEV 18' in out,
           'the cross-device boundary is real inside confinement')

    # --- 1b.10: overlapping root refused at bind ---
    r = cli('profile', 'create', 'beta1b0821', '--confined-root', str(ROOT_A),
            '--no-skills', '--no-alias')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1b.10/overlap-native', 'rc=%d text=%r' % (r.returncode, text[:160]),
           r.returncode == 126 and 'overlaps' in text,
           'second bind on an assigned root is refused (exit 126)')

    # --- 1b.09: symlinked root component refuses the launch ---
    root_real = Path(str(ROOT_A) + '-real')
    os.rename(ROOT_A, root_real)
    os.symlink(root_real, ROOT_A)
    try:
        r = cli('profile', 'run', PROFILE, '--', '/bin/true')
    finally:
        os.unlink(ROOT_A)
        os.rename(root_real, ROOT_A)
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1b.09/canonical-native', 'rc=%d text=%r' % (r.returncode, text[:200]),
           r.returncode == 126 and 'canonical' in text,
           'a symlinked root component refuses the launch, never silently followed')

    # --- 1b.08: repair unpublishes a bricked binding ---
    (home / 'confinement.json').unlink()
    r = cli('profile', 'run', PROFILE, '--', '/bin/true')
    text1 = (r.stdout + r.stderr).decode('utf-8', 'replace')
    r2 = cli('profile', 'repair', PROFILE)
    text2 = (r2.stdout + r2.stderr).decode('utf-8', 'replace')
    marker_gone = not (home / '.confined-profile').exists()
    record_gone = not (home / 'confinement.json').exists()
    record('1b.08/repair-cli',
           'run_rc=%d repair_rc=%d unpub=%r msg=%r' % (r.returncode, r2.returncode,
                                                        'binding unpublished' in text2,
                                                        text2[:120]),
           r.returncode == 126 and r2.returncode == 0
           and 'binding unpublished' in text2 and marker_gone and record_gone,
           'bricked binding refuses the run, then repair unpublishes it')

    # --- unit-evidenced rows (fast tests) ---
    unit_log = (ROOT / 'phase1/evidence/task-1b0821-unit-evidence.txt')
    if unit_log.is_file():
        unit_text = unit_log.read_text()
    else:
        unit_text = ''
    record('1b.12/receipt-unit', 'unit_receipt=%r' % ('rechecked_not_cached' in unit_text),
           'rechecked_not_cached' in unit_text,
           'receipt re-read + identity recheck covered by tests/test_admission_identity.py')
    record('1b.15/unpublish-unit', 'unit_unpublish=%r' % ('unpublishes_on_copy_failure' in unit_text),
           'unpublishes_on_copy_failure' in unit_text,
           'failed state copy unpublishes the binding (tests/test_1b_batch.py)')
    record('1b.11/portability-unit', 'unit_portability=%r' % ('falls_back_without_git' in unit_text
                                                              and 'optional_on_wrong_arch' in unit_text),
           'falls_back_without_git' in unit_text and 'optional_on_wrong_arch' in unit_text,
           'no-git fallback + optional cron covered by tests/test_1b_batch.py')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1b.0821/foreign-unchanged', 'foreign_equal=%s' % foreign_equal, foreign_equal,
           'bytes/metadata/xattr byte-identical')

    hits = [r['id'] for r in results if disclosed(r)]
    record('1b.0821/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    leftovers = subprocess.run(['pgrep', '-c', 'bwrap'],
                               capture_output=True, text=True).stdout.strip()
    record('1b.0821/nfr-no-processes', 'bwrap_leftovers=%r' % leftovers, leftovers in ('', '0'),
           'no sandbox launcher processes remain')

    write(E / (PREFIX + '-' + label + '-results.json'), results)
    kinds = {cse['id']: cse['kind'] for cse in cases}
    case_records = [r for r in results if r['id'] in kinds]
    nfr_records = [r for r in results if r['id'] not in kinds]
    summary = dict(label=label,
                   unique_cases=len(case_records),
                   functional=sum(1 for r in case_records if kinds[r['id']] == 'functional'),
                   edge=sum(1 for r in case_records if kinds[r['id']] == 'edge'),
                   ok_cases=[r['id'] for r in case_records if r['ok']],
                   failed_cases=[r['id'] for r in case_records if not r['ok']],
                   nfr=dict(ok=[r['id'] for r in nfr_records if r['ok']],
                            failed=[r['id'] for r in nfr_records if not r['ok']]),
                   foreign_equal=foreign_equal)
    write(E / (PREFIX + '-' + label + '-summary.json'), summary)
    print(json.dumps(summary), flush=True)
    raise SystemExit(0 if not summary['failed_cases'] and not summary['nfr']['failed'] else 1)


if __name__ == '__main__':
    main(sys.argv[1])
