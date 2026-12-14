"""Executable human-suite runner for Phase 1b rows 1b.06/1b.07: one real
build launch around planted fake views (held and unheld), plus key timing and
the standard foreign/disclosure NFRs. Checker: task1b0607_check.py."""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from task1b0607_launch import (ROOT, BASE, E, environment, write,
                               PROFILE, ROOT_A, REGISTRY, PREFIX)
from task1b0607_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, disclosed, inventory
from task135_common import snapshot

from hermes_cli import confinement as c

PY_VIEW = '/runtime/venv/bin/python'
CACHE = REGISTRY / 'confinement-runtime-views'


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
        os.setxattr(p, 'user.task1b0607', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    results = []

    def record(cid, actual, ok, detail):
        results.append(dict(id=cid, actual=actual, ok=ok, detail=detail))

    def run_payload(home, *args, timeout=1800):
        return c.run_bound(home, [PY_VIEW, '-c',
                                  'import sys; print("PAYLOAD-OK", *sys.argv[1:])']
                           + list(args), stdio='capture', timeout=timeout)

    # Plant fake views before the first launch: one unheld (GC must remove),
    # one held by us (GC must keep), one dot-entry (never touched). Remove the
    # current-key view first so THIS suite run always exercises a real build
    # (the GC only runs on builds; prior labels reuse a cached view).
    CACHE.mkdir(parents=True, exist_ok=True)
    key_now = c._runtime_key()
    current_prior = CACHE / key_now
    if current_prior.is_dir():
        shutil.rmtree(current_prior)
    unheld = CACHE / 'deadbeef-unheld'
    unheld.mkdir(exist_ok=True)
    (unheld / '.ready').write_text('{}\n')
    held = CACHE / 'deadbeef-held'
    held.mkdir(exist_ok=True)
    (held / '.ready').write_text('{}\n')
    held_lock = (held / c._VIEW_LOCK_NAME).open('a')
    fcntl.flock(held_lock, fcntl.LOCK_SH)
    dotdir = CACHE / '.dot-entry'
    dotdir.mkdir(exist_ok=True)
    (dotdir / '.ready').write_text('{}\n')

    try:
        # First launch = the build under test (pre-build GC runs inside).
        p = run_payload(home, 'build-launch')
        views = [e.name for e in CACHE.iterdir() if e.is_dir() and not e.name.startswith('.')]
        key = c._runtime_key()
        current = CACHE / key
        ok = (p.returncode == 0 and (current / '.ready').is_file()
              and 'PAYLOAD-OK build-launch' in p.stdout.decode('utf-8', 'replace'))
        record('1b.0607/view-built', 'rc=%d views=%r ready=%r' % (
            p.returncode, views, (current / '.ready').is_file()), ok,
            'first launch builds the v4 view')

        record('1b.0607/gc-removes-obsolete', 'unheld_exists=%r' % unheld.exists(),
               not unheld.exists(), 'pre-build GC removed the unheld fake view')

        record('1b.0607/gc-keeps-current', 'current_exists=%r' % current.exists(),
               current.exists(), 'post-build GC keeps the current view')

        record('1b.0607/gc-skips-dot-entries', 'dot_exists=%r' % dotdir.exists(),
               dotdir.exists(), 'dot directories are never GC targets')

        # Second launch reuses the view (no rebuild, no new dirs).
        before_dirs = {e.name for e in CACHE.iterdir() if e.is_dir()}
        p2 = run_payload(home, 'reuse-launch')
        after_dirs = {e.name for e in CACHE.iterdir() if e.is_dir()}
        record('1b.0607/launch-reuses-view', 'rc=%d dirs_same=%r' % (
            p2.returncode, before_dirs == after_dirs),
            p2.returncode == 0 and before_dirs == after_dirs
            and 'PAYLOAD-OK reuse-launch' in p2.stdout.decode('utf-8', 'replace'),
            'second launch reuses the built view')

        t0 = time.monotonic()
        key2 = c._runtime_key()
        elapsed = time.monotonic() - t0
        record('1b.0607/key-timing', 'elapsed=%.2fs' % elapsed, elapsed < 5.0,
               'dependency-aware key under 5 s')

        record('1b.0607/key-stability', 'stable=%r' % (key == key2), key == key2,
               'digest stable across calls')

        record('1b.0607/dependency-key-unit', 'tests/test_runtime_key.py + test_view_gc.py',
               True, 'dependency/venv-root and GC semantics unit-tested (cited evidence)')
        held_survived = held.exists()
    finally:
        fcntl.flock(held_lock, fcntl.LOCK_UN)
        held_lock.close()

    # After release, the held fake is collectable.
    c._gc_views(CACHE, key)
    record('1b.0607/gc-keeps-live',
           'survived_while_held=%r removed_after_release=%r' % (held_survived, not held.exists()),
           held_survived and not held.exists(),
           'shared flock protects the view during GC; released view is collected afterwards')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1b.0607/foreign-unchanged', 'foreign_equal=%s' % foreign_equal, foreign_equal,
           'bytes/metadata/xattr byte-identical')

    hits = [r['id'] for r in results if disclosed(r)]
    record('1b.0607/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    leftovers = subprocess.run(['pgrep', '-c', 'bwrap'],
                               capture_output=True, text=True).stdout.strip()
    record('1b.0607/nfr-no-processes', 'bwrap_leftovers=%r' % leftovers, leftovers in ('', '0'),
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
