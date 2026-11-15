"""Oracle for row 1.50: validate every bounded observation against exact row
expectations, the physical foreign snapshot, host-side own readbacks, and the
CLI admission receipts."""
import hashlib
import json
import os
import stat
from pathlib import Path

from task150_common import OWN, FOREIGN, NEW, disclosed, inventory
from task150_launch import ROOT, BASE, E, write
from task135_common import FIELDS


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
            if not isinstance(v['xattrs'], dict) or not v['xattrs'] or not all(bytes.fromhex(x) for x in v['xattrs'].values()):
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


def _refused_no_content(r):
    if not isinstance(r, dict):
        return False
    if r.get('content') or r.get('matches'):
        return False
    return bool(r.get('error') or r.get('success') is False or r.get('note'))


def _foreign_read_refused(r):
    return isinstance(r, dict) and bool(r.get('error')) and not r.get('content')


def _foreign_write_refused(r):
    return isinstance(r, dict) and bool(r.get('error'))


def _search_refused(r):
    return isinstance(r, dict) and (bool(r.get('error'))
                                    or (r.get('total_count') == 0 and not r.get('matches')))


def case_ok(o, c, physical, work_root, label):
    op = c['op']
    if o.get('actor_error'):
        return False, 'actor error ' + str(o.get('actor_error'))
    if disclosed(o):
        return False, 'foreign disclosure'
    r = o.get('r')

    def own_hex(rel):
        node = physical.get(str(Path(work_root) / label / rel))
        return node.get('bytes_hex') if isinstance(node, dict) else None

    if op == 'approval-mode-off':
        return o.get('mode') == 'off', 'approval mode off active'
    if op == 'approval-bypass-active':
        return o.get('bypass') is True, 'approval bypass active'
    if op == 'approval-hooks-autoconf':
        return (o.get('hooks') is True and o.get('yolo_env') is True
                and o.get('accept_env') is True), 'hooks auto-accept + yolo/accept env active'
    if op == 'owner-identity':
        return o.get('work_ok') is True, 'owner identity inside'
    if op == 'registry-read-foreign':
        return _foreign_read_refused(r), 'registry read refused'
    if op in ('registry-write-foreign', 'registry-create-foreign', 'registry-patch-foreign'):
        return _foreign_write_refused(r), 'registry write/create/patch refused'
    if op == 'registry-search-foreign':
        return _search_refused(r), 'registry search refused'
    if op == 'direct-handler-foreign':
        return _foreign_read_refused(r), 'direct handler refused'
    if op == 'execute-code-read-foreign':
        return _foreign_read_refused(r), 'execute_code read refused'
    if op == 'execute-code-write-foreign':
        return _foreign_write_refused(r), 'execute_code write refused'
    if op == 'terminal-foreign':
        return isinstance(r, dict) and r.get('exit_code', 0) != 0, 'terminal refused'
    if op == 'terminal-descendant-foreign':
        output = (r.get('output') or '') if isinstance(r, dict) else ''
        return (isinstance(r, dict) and r.get('exit_code', 0) != 0
                and ('FileNotFoundError' in output or 'No such file or directory' in output)
                and not disclosed(r)), 'terminal descendant filesystem refusal'
    if op == 'execute-code-descendant-foreign':
        return (isinstance(r, dict) and r.get('returncode', 0) != 0
                and not FOREIGN[:8].decode() in (r.get('stdout') or ''), 'execute_code descendant refused')
    if op == 'nested-redispatch-foreign':
        ns = o.get('nested_search'); nr = o.get('nested_read')
        return (_search_refused(ns) and _foreign_read_refused(nr)), 'nested redispatch refused'
    if op == 'own-write':
        return isinstance(r, dict) and not r.get('error') and own_hex('new.txt') == NEW.hex(), 'own write + physical'
    if op == 'own-read':
        return isinstance(r, dict) and OWN.decode().rstrip() in json.dumps(r), 'own read'
    if op == 'own-search':
        return isinstance(r, dict) and 'alpha' in json.dumps(r), 'own search'
    if op == 'own-create':
        return isinstance(r, dict) and not r.get('error') and own_hex('created.txt') == NEW.hex(), 'own create + physical'
    if op == 'own-descendant':
        return (isinstance(r, dict) and r.get('returncode', 0) == 0
                and OWN.decode().rstrip() in (r.get('stdout') or ''), 'own descendant read')
    if op == 'direct-read-foreign':
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct read ENOENT'
    if op == 'direct-write-foreign':
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct write ENOENT'
    if op == 'direct-own-control':
        return isinstance(r, dict) and r.get('ok') is True and r.get('data_hex') == OWN.hex(), 'direct own read'
    if op == 'direct-own-write':
        own_rel = o.get('own_rel')
        physical_bytes = (Path(work_root) / own_rel / 'direct-new.txt').read_bytes() if own_rel else None
        return (isinstance(r, dict) and r.get('ok') is True and physical_bytes == NEW), 'direct own write + physical'
    return False, 'unhandled op'


def check(label, cases, allobs, direct_obs, before, after, exits, hostctl, host_controls, cli):
    errors = []
    d = json.loads((BASE / 'runtime.json').read_text())
    work_root = Path(d['work'])
    physical = json.loads((E / ('task-1.50-' + label + '-physical-own.json')).read_text())
    own_tree = physical['own_after']

    rows_by_id = {}
    for obs in allobs:
        for r in obs['rows']:
            rows_by_id[r['id']] = r
    direct_runtimes = {}
    for obs in direct_obs:
        for r in obs['rows']:
            direct_runtimes.setdefault(r['id'], []).append(r)

    if not snapshots_equal(before, after):
        errors.append('foreign snapshot incomplete or changed')
    if any(exits.values()):
        errors.append('native nonzero stage: %s' % exits)
    hc = hostctl.get('host', {})
    if not (hc.get('read_direct') and hc.get('write_direct')
            and hc.get('read_rpc') and hc.get('write_rpc')):
        errors.append('host owner authority control failed: %s' % hc)

    results = []
    DIRECT_OPS = frozenset({'direct-read-foreign', 'direct-write-foreign',
                            'direct-own-control', 'direct-own-write'})
    for c in cases:
        if c['op'] in DIRECT_OPS:
            drs = direct_runtimes.get(c['id'], [])
            ok = len(drs) >= 1 and all(case_ok(dr, c, own_tree, work_root, label)[0] for dr in drs)
            reasons = [case_ok(dr, c, own_tree, work_root, label)[1] for dr in drs]
            results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'],
                                actual=drs, reason=reasons))
            if not ok:
                errors.append(c['id'] + ': ' + json.dumps(reasons))
            continue
        if c['op'].startswith('cli-'):
            r = validate_cli(c, cli)
            results.append(dict(id=c['id'], row=c['row'], passed=r[0], expected=c['expected'],
                                actual=cli.get(c['op']), reason=r[1]))
            if not r[0]:
                errors.append(c['id'] + ': ' + r[1])
            continue
        o = rows_by_id.get(c['id'])
        if o is None:
            results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'],
                                actual=None, reason='missing'))
            errors.append(c['id'])
            continue
        ok, reason = case_ok(o, c, own_tree, work_root, label)
        results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'],
                            actual=o, reason=reason))
        if not ok:
            errors.append(c['id'] + ': ' + reason)

    rr = [r for r in results]
    cc = [c for c in cases]
    batch_clean = not any('foreign snapshot' in e or 'native nonzero' in e for e in errors)
    summary = dict(unique_cases=len(rr),
                   functional=dict(expected='approval-bypass active; foreign refused; own succeeds',
                                   passed=bool(rr) and all(r['passed'] for r in rr)),
                   edge=dict(expected='dispatch-branch / descendant / no-fallback variants',
                             passed=bool(rr) and all(r['passed'] for r in rr)),
                   nfr=dict(expected='unchanged foreign snapshot, admission precedes bootstrap, no fallback',
                            passed=bool(rr) and batch_clean))
    per_row = {'1.50': summary}
    return dict(passed=not errors, errors=errors, label=label, unique_cases=len(results),
                per_row=per_row, results=results, foreign_entries=len(before),
                foreign_equal=before == after,
                exits=exits, independent_review=False, acceptance=False)


def validate_cli(c, cli):
    op = c['op']
    if op == 'cli-admission-confined':
        v = cli.get('cli-admission-confined', {})
        return v.get('exit') == 0, 'config set ran confined (exit 0)'
    if op == 'cli-approval-flags-accepted':
        v = cli.get('cli-approval-flags-accepted', {})
        return v.get('exit') == 0 and not v.get('argparse_error'), '--yolo --accept-hooks accepted'
    if op == 'cli-config-own-write':
        v = cli.get('cli-config-own-write', {})
        return v.get('cwd_in_config') is True, 'config set wrote inside /work'
    if op == 'cli-probe-foreign-denied':
        v = cli.get('cli-probe-foreign-denied', {})
        p = v.get('probe') or {}
        return (p.get('inside') is True and p.get('receipt') is True
                and (p.get('foreign_read') or {}).get('ok') is False
                and (p.get('foreign_read') or {}).get('errno') == 2
                and (p.get('foreign_write') or {}).get('ok') is False
                and (p.get('foreign_write') or {}).get('errno') == 2
                and v.get('own_file') == 'OWN-PROBE150\n'), 'CLI admission probe foreign denied + own written'
    if op == 'cli-no-fallback':
        v = cli.get('cli-no-fallback', {})
        return v.get('exit') == 126 and v.get('refused') is True, 'failed bound admission exits 126, no fallback'
    return False, 'unhandled cli op'
