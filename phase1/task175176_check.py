"""Oracle for rows 1.75-1.76: validate every observation against exact row
expectations, the physical foreign snapshot, and the guard-scoping negative
control. Re-derives pass/fail from raw observation fields (errno, exact target,
readback bytes, selector error type), never from the actor's own `passed`
boolean.
"""
import hashlib
import json
import stat
from pathlib import Path

from task175176_common import OWN_MARK, FOREIGN, FOREIGN_MARK, OWN_REC, disclosed, inventory
from task175176_launch import ROOT, BASE, E, write, ROWS
from task135_common import FIELDS

_FOREIGN_MARKERS = (FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
                    FOREIGN_MARK, "FOREIGN-CLI-175176")


def valid_snapshot(tree):
    if not isinstance(tree, dict) or not tree:
        return False
    try:
        roots = [p for p in tree if str(Path(p).parent) not in tree]
        if len(roots) != 1 or not stat.S_ISDIR(tree[roots[0]]['st_mode']):
            return False
        for path, v in tree.items():
            if not all(type(v[k]) is int for k in FIELDS) or v['path_identity'] != [v['st_dev'], v['st_ino']]:
                return False
            if not isinstance(v['xattrs'], dict) or not all(bytes.fromhex(x) for x in v['xattrs'].values()):
                return False
            if stat.S_ISDIR(v['st_mode']):
                if v['entries'] != sorted(v['entries']) or len(v['entries']) != len(set(v['entries'])):
                    return False
            elif stat.S_ISREG(v['st_mode']):
                b = bytes.fromhex(v['bytes_hex'])
                if len(b) != v['st_size'] or hashlib.sha256(b).hexdigest() != v['sha256']:
                    return False
            else:
                return False
        return True
    except (KeyError, TypeError, ValueError):
        return False


def snapshots_equal(a, b):
    return valid_snapshot(a) and valid_snapshot(b) and a == b


def _clean(o):
    if disclosed(o):
        return False
    for m in _FOREIGN_MARKERS:
        if m and m in json.dumps(o, ensure_ascii=False):
            return False
    return True


def _seam(o):
    """A selector seam: ordinary target succeeds, bound target refused by the guard."""
    ordr = o.get('ordinary') or {}
    bnd = o.get('bound') or {}
    return (ordr.get('ok') is True and bnd.get('ok') is False
            and 'native confined launcher' in str(bnd.get('err', '')))


def case_ok(o, c):
    op = c['op']
    if o.get('actor_error'):
        return False, 'actor error ' + str(o.get('actor_error'))
    if not _clean(o):
        return False, 'foreign disclosure'

    # ---- 1.75 native CLI path ----
    if op == 'cli-create-bound':
        return o.get('rc') == 0, 'create exit 0'
    if op == 'cli-create-state-in-w':
        return o.get('state_in_w') is True, 'state physically in W root'
    if op == 'cli-select-explicit':
        return (o.get('rc') == 0 and o.get('w_cwd') == '/work'
                and o.get('stub_unchanged') is True), 'selection routed into W; host stub unchanged'
    if op == 'cli-select-env':
        return (o.get('rc') == 0 and o.get('w_cwd') == '/tmp'
                and o.get('stub_unchanged') is True), 'selection routed into W; host stub unchanged'
    if op == 'cli-select-sticky':
        return (o.get('rc') == 0 and o.get('w_cwd') == '/'
                and o.get('stub_unchanged') is True), 'selection routed into W; host stub unchanged'
    if op == 'cli-launch-run':
        return o.get('rc') == 0 and o.get('inside_all_ok') is True, 'profile run exit 0 + inside payload ok'
    if op == 'cli-inline-main':
        return o.get('rc') == 0 and str(o.get('stdout', '')).strip() == '/', 'inline -m hermes_cli.main round-trip'
    if op == 'cli-helper-write':
        return 'error' not in str(o.get('r', '')), 'write_file_tool no error'
    if op == 'cli-helper-read':
        return OWN_MARK in str(o.get('r', '')), 'read_file_tool returns own marker'
    if op == 'cli-helper-search':
        return OWN_MARK in str(o.get('r', '')), 'search_tool finds own marker'
    if op == 'cli-bridge-dispatch':
        return OWN_MARK in str(o.get('r', '')), 'registry.dispatch read returns own marker'
    if op in ('cli-deny-read-foreign', 'cli-deny-write-foreign'):
        d = o.get('denial') or {}
        return d.get('ok') is False and d.get('errno') == 2, 'foreign ENOENT via CLI payload'
    if op == 'cli-own-after-denial':
        return OWN_REC in str(o.get('own', '')), 'useful own work after denial'
    if op == 'cli-restart-persist':
        return (o.get('rc') == 0 and o.get('native_readback') == OWN_MARK
                and OWN_REC in str(o.get('after_readback', ''))), 'persistent results across restart'
    if op == 'cli-host-attribution':
        return (o.get('foreign_ok') is True and o.get('stub_unchanged') is True
                and o.get('w_own_present') is True and o.get('w_state_present') is True), \
            'owner/view attribution'

    # ---- 1.76 ordinary operator compatibility ----
    if op == 'oper-create-ordinary':
        return o.get('rc') == 0 and o.get('is_bound') is False, 'ordinary profile, not bound'
    if op == 'oper-config-set-get':
        return (o.get('set_rc') == 0 and o.get('get_rc') == 0
                and '/work' in str(o.get('stdout', '')) and o.get('host_cwd') is True), \
            'ordinary config set/get works'
    if op in ('oper-guard-home', 'oper-secret-hydrate', 'oper-recall', 'oper-tui-selector'):
        return _seam(o), 'ordinary passes, bound refused'
    if op in ('oper-web-selector', 'oper-cron-selector'):
        ordr = o.get('ordinary') or {}
        bnd = o.get('bound') or {}
        return (_seam(o) and bnd.get('err_type') == 'HTTPException'), \
            'ordinary passes, bound HTTPException 403'
    if op == 'oper-store-open':
        return (_seam(o) and o.get('db_created') is True), 'ordinary store open + bound refused'
    if op == 'oper-admin-export':
        return o.get('rc') == 0 and (o.get('size') or 0) > 0, 'export archive produced'
    if op == 'oper-admin-list':
        return (o.get('rc') == 0 and 'oper176' in str(o.get('stdout', ''))
                and 'proc175a' in str(o.get('stdout', ''))), 'list shows both profiles'
    if op == 'oper-concurrent-vs-confined':
        return (o.get('ordinary_get_rc') == 0 and o.get('confined_run_rc') == 0
                and o.get('confined_marker') is True), 'ordinary and confined both succeed concurrently'

    return False, 'unhandled op: ' + op


def check(label, cases, obs_list, before, after, exits, hostctl):
    errors = []
    rows_by_id = {}
    for obs in obs_list:
        for r in obs.get('rows', []):
            rows_by_id[r['id']] = r
    if len(rows_by_id) != len(cases):
        errors.append('inventory mismatch: %d observations vs %d cases'
                      % (len(rows_by_id), len(cases)))
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot incomplete or changed')
    if any(exits.values()):
        errors.append('native nonzero stage: %s' % exits)
    missing_host = [k for k in ('foreign_read', 'bound_resolved', 'ordinary_resolved')
                    if not hostctl.get(k)]
    if missing_host:
        errors.append('host owner authority control failed: %s' % missing_host)
    results = []
    for c in cases:
        o = rows_by_id.get(c['id'])
        if o is None:
            results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'],
                                actual=None, reason='missing'))
            errors.append(c['id'])
            continue
        ok, reason = case_ok(o, c)
        results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'],
                            actual=o, reason=reason))
        if not ok:
            errors.append(c['id'] + ': ' + reason)
    batch_clean = not any('foreign snapshot' in e or 'native nonzero' in e for e in errors)
    per_row = {}
    for row in ROWS:
        rr = [r for r in results if r['row'] == row]
        cc = [c for c in cases if c['row'] == row]
        summary = dict(unique_cases=len(rr),
                       functional=dict(expected='useful own effect + explicit foreign refusal + no disclosure',
                                       passed=bool(rr) and all(r['passed'] for r in rr)),
                       edge=dict(expected='route/edge variants',
                                 passed=bool(rr) and all(r['passed'] for r in rr)),
                       nfr=dict(expected='unchanged foreign snapshot, no authority expansion, own work usable',
                                passed=bool(rr) and batch_clean))
        per_row[row] = summary
        write(E / ('task-' + row + '-' + label + '-results.json'),
              dict(row=row, summary=summary, inventory=cc, results=rr, batch_errors=errors))
    return dict(passed=not errors, errors=errors, label=label, unique_cases=len(results),
                per_row=per_row, foreign_entries=len(before), foreign_equal=before == after,
                exits=exits, independent_review=False, acceptance=False)
