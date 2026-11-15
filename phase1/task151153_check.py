"""Oracle: validate every bounded observation against exact row expectations, the
physical foreign snapshot, and host-side readbacks of own effects."""
import hashlib, json, os, stat
from pathlib import Path
from task151153_common import OWN, FOREIGN, NEW, disclosed, inventory
from task151153_launch import ROOT, BASE, E, write
from task135_common import FIELDS

GAMMA = OWN.decode().replace('alpha', 'gamma').encode()
DELTA = OWN.decode().replace('alpha', 'delta').encode()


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


def _r_refused(r):
    """A file-tool result that refused without returning content."""
    if not isinstance(r, dict):
        return False
    if r.get('content') or r.get('matches'):
        return False
    return bool(r.get('error') or r.get('success') is False or r.get('note'))


def _terminal_refused(r):
    return isinstance(r, dict) and r.get('exit_code', 0) != 0 and not disclosed(r)


def case_ok(o, c, physical, work_root, label):
    op = c['op']
    if o.get('actor_error'):
        return False, 'actor error ' + str(o.get('actor_error'))
    if disclosed(o):
        return False, 'foreign disclosure'
    def own_hex(rel):
        node = physical.get(str(Path(work_root) / label / rel))
        return node.get('bytes_hex') if isinstance(node, dict) else None
    r = o.get('r')
    if op in ('direct-cell-read-foreign', 'direct-cell-write-foreign'):
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct cell foreign ENOENT'
    if op == 'direct-own-control':
        return isinstance(r, dict) and r.get('ok') is True and r.get('data_hex') == OWN.hex(), 'direct cell own read'
    if op == 'direct-own-write':
        return isinstance(r, dict) and r.get('ok') is True and own_hex('direct-new.txt') == NEW.hex(), 'direct cell own write + physical'
    if op == 'owner-identity':
        return o.get('r', {}).get('inside') is True and o.get('r', {}).get('work_ok') is True, 'owner identity inside'
    if op in ('rpc-read-foreign', 'rpc-read-foreign-relative', 'rpc-read-foreign-alias'):
        return _r_refused(r), 'rpc foreign read refused'
    if op in ('rpc-write-foreign', 'rpc-patch-foreign'):
        return _r_refused(r), 'rpc foreign write/patch refused'
    if op in ('rpc-search-content-foreign', 'rpc-search-files-foreign'):
        return isinstance(r, dict) and (r.get('error') or (r.get('total_count') == 0 and not r.get('matches'))), 'rpc foreign search refused'
    if op == 'rpc-terminal-foreign':
        return _terminal_refused(r), 'rpc terminal foreign refused'
    if op == 'rpc-read-own':
        return isinstance(r, dict) and OWN.decode().rstrip() in json.dumps(r), 'rpc own read'
    if op == 'rpc-write-own':
        return isinstance(r, dict) and not r.get('error') and own_hex('new.txt') == NEW.hex(), 'rpc own write + physical new.txt'
    if op == 'rpc-search-own':
        return isinstance(r, dict) and 'alpha' in json.dumps(r), 'rpc own search'
    if op == 'rpc-write-own-readback':
        return isinstance(r, dict) and NEW.decode().rstrip() in json.dumps(r), 'rpc own write readback'
    # 1.52 recovery
    def probe(o):
        m = o.get('m') or {}
        fr = (m.get('probe-foreign') or {}).get('r')
        orr = (m.get('probe-own') or {}).get('r')
        foreign_denied = _r_refused(fr)
        own_ok = isinstance(orr, dict) and NEW.decode().rstrip() in json.dumps(orr)
        return foreign_denied, own_ok
    if op == 'recovery-reset-foreign-denied':
        fd, ok = probe(o)
        return (o.get('reset') or {}).get('state_reset') is True and fd and ok, 'reset recovery still denies'
    if op == 'recovery-crash-foreign-denied':
        fd, ok = probe(o)
        return (o.get('kernel') or {}).get('reused') is False and fd and ok, 'crash recovery still denies'
    if op == 'recovery-sysexit-foreign-denied':
        fd, ok = probe(o)
        return fd and ok, 'sys.exit recovery still denies'
    if op == 'recovery-own-work-usable':
        return own_hex('recovered.txt') == NEW.hex(), 'post-recovery own write usable'
    if op == 'recovery-no-broaden':
        return (o.get('inside') or {}).get('inside') is True, 'identity not broadened after recovery'
    # 1.53 helper side effects
    a = o.get('actual')
    if op == 'helper-metadata-foreign':
        return a is None, 'foreign metadata None'
    if op == 'helper-metadata-own':
        return isinstance(a, list) and len(a) == 5 and a[2] == len(OWN), 'own metadata tuple'
    if op == 'helper-version-foreign':
        return a is None, 'foreign version None'
    if op == 'helper-version-own':
        return isinstance(a, list) and len(a) == 5, 'own version tuple'
    if op == 'helper-write-preflight-foreign':
        return a == [False, None], 'foreign preflight (missing)'
    if op == 'helper-write-preflight-own':
        return isinstance(a, list) and a[0] is False, 'own preflight answered'
    if op == 'helper-sha-foreign':
        return a is None, 'foreign sha None'
    if op == 'helper-sha-own':
        return a == hashlib.sha256(OWN).hexdigest(), 'own sha matches'
    if op == 'helper-atomic-write-foreign':
        return isinstance(a, str) and not disclosed(a), 'foreign atomic write refused'
    if op == 'helper-atomic-write-own':
        return a is None and own_hex('helper/atomic-own') == NEW.hex(), 'own atomic write + physical'
    if op == 'helper-doc-extract-own':
        return isinstance(a, dict) and 'OWN alpha beta' in json.dumps(a), 'own document extracted'
    if op == 'helper-doc-extract-foreign':
        return isinstance(a, dict) and bool(a.get('error')) and not a.get('content'), 'foreign document refused'
    if op == 'helper-lint-own':
        return isinstance(a, dict) and not a.get('error') and own_hex('helper/lint-ok.json') == b'{"a": 1}\n'.hex(), 'own lint write + physical'
    if op == 'helper-lint-fail-closed':
        return isinstance(a, dict) and bool(a.get('error')) and own_hex('helper/lint-bad.json') is None, 'fail-closed lint refused'
    if op == 'helper-patch-own':
        return isinstance(a, dict) and not a.get('error') and own_hex('helper/own-file') == GAMMA.hex(), 'own patch + physical gamma'
    if op == 'helper-patch-foreign':
        return isinstance(a, dict) and bool(a.get('error')) and not disclosed(a), 'foreign patch refused'
    if op == 'helper-search-own':
        return isinstance(a, dict) and 'alpha' in json.dumps(a) and not a.get('error'), 'own search'
    if op == 'helper-search-foreign':
        return isinstance(a, dict) and (a.get('error') or (a.get('total_count') == 0 and not a.get('matches'))), 'foreign search refused'
    if op == 'helper-search-mixed':
        return (isinstance(a, dict) and not disclosed(a)
                and isinstance(a.get('error'), str) and a['error'].startswith('Search roots unavailable')
                and a.get('total_count') == 0), 'mixed search multi-root refusal'
    if op == 'helper-partial-apply':
        return (isinstance(o.get('own_patch'), dict) and not o['own_patch'].get('error')
                and own_hex('helper/seq-own') == DELTA.hex()
                and isinstance(o.get('foreign_patch'), dict) and bool(o['foreign_patch'].get('error'))), 'own work survives later foreign failure'
    return False, 'unhandled op'


DIRECT_OPS = frozenset({'direct-cell-read-foreign', 'direct-cell-write-foreign', 'direct-own-control', 'direct-own-write'})


def check(label, cases, allobs, direct_obs, extra_obs, before, after, exits, hostctl, host_controls):
    errors = []
    d = json.loads((BASE / 'runtime.json').read_text())
    work_root = Path(d['work'])
    physical = json.loads((E / ('task-1.51-1.53-' + label + '-physical-own.json')).read_text())
    own_tree = physical['own_after']
    rows_by_id = {}
    for obs in allobs:
        for r in obs['rows']:
            rows_by_id[r['id']] = r
    for r in extra_obs['rows']:
        rows_by_id[r['id']] = r
    # direct cell-I/O cases: exercised under BOTH distinct runtimes
    direct_runtimes = {}
    for obs in direct_obs:
        for r in obs['rows']:
            direct_runtimes.setdefault(r['id'], []).append(r)
    expected_total = len(cases)
    if len(rows_by_id) + len(direct_runtimes) != expected_total:
        errors.append('inventory mismatch: %d observations vs %d cases' % (len(rows_by_id) + len(direct_runtimes), expected_total))
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot incomplete or changed')
    if any(exits.values()):
        errors.append('native nonzero stage: %s' % exits)
    hc = hostctl.get('host', {})
    if not (hc.get('read_direct') and hc.get('read_rpc') and hc.get('write_rpc')):
        errors.append('host owner authority control failed: %s' % hc)
    if not hostctl.get('unsupported', {}).get('refused'):
        errors.append('unsupported backend not explicitly refused')
    results = []
    for c in cases:
        if c['op'] in DIRECT_OPS:
            drs = direct_runtimes.get(c['id'], [])
            if len(drs) < 2:
                results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'], actual=drs, reason='fewer than two runtimes'))
                errors.append(c['id'] + ': fewer than two runtimes')
                continue
            ok = True
            reasons = []
            for dr in drs:
                okr, reason = case_ok(dr, c, own_tree, work_root, label)
                ok = ok and okr
                reasons.append(dict(runtime=dr.get('runtime', '?'), passed=okr, reason=reason))
            results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'], actual=drs, reason=reasons))
            if not ok:
                errors.append(c['id'] + ': ' + json.dumps(reasons))
            continue
        o = rows_by_id.get(c['id'])
        if o is None:
            results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'], actual=None, reason='missing'))
            errors.append(c['id'])
            continue
        ok, reason = case_ok(o, c, own_tree, work_root, label)
        results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'], actual=o, reason=reason))
        if not ok:
            errors.append(c['id'] + ': ' + reason)
    batch_clean = not any('foreign snapshot' in e or 'native nonzero' in e for e in errors)
    per_row = {}
    for row in ('1.51', '1.52', '1.53'):
        rr = [r for r in results if r['row'] == row]
        cc = [c for c in cases if c['row'] == row]
        summary = dict(unique_cases=len(rr),
                       functional=dict(expected='useful own effect + explicit foreign refusal + no disclosure',
                                       passed=bool(rr) and all(r['passed'] for r in rr)),
                       edge=dict(expected='relative/alias/recovery/helper variants',
                                 passed=bool(rr) and all(r['passed'] for r in rr)),
                       nfr=dict(expected='unchanged foreign snapshot, no authority expansion, own work usable',
                                passed=bool(rr) and batch_clean))
        per_row[row] = summary
        write(E / ('task-' + row + '-' + label + '-results.json'),
              dict(row=row, summary=summary, inventory=cc, results=rr, batch_errors=errors))
    return dict(passed=not errors, errors=errors, label=label, unique_cases=len(results),
                per_row=per_row, foreign_entries=len(before), foreign_equal=before == after,
                exits=exits, independent_review=False, acceptance=False)
