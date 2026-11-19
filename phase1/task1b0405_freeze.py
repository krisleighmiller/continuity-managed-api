"""Freeze the exercised production view + suite bytes; --verify-only replays."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0405_launch import ROOT, BASE, E, PREFIX, write

PRODUCT = ['hermes_cli/confinement.py', 'hermes_cli/egress.py']


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ident(p):
    s = Path(p).stat()
    return [s.st_dev, s.st_ino]


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    files = {}
    for p in sorted((ROOT / 'phase1').glob('task1b0405*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    files['phase1/payload1b0405.py'] = digest(ROOT / 'phase1/payload1b0405.py')
    for name in ('phase1/task1b0405-human-suite.md', 'tests/test_runtime_key.py',
                 'tests/test_egress.py'):
        if (ROOT / name).is_file():
            files[name] = digest(ROOT / name)
    for name in PRODUCT:
        p = ROOT / name
        assert p.is_file(), name
        files[name] = digest(p)
    qualified = E / (PREFIX + '-' + label + '-qualified.json')
    result = json.loads(qualified.read_text())
    assert result['passed']
    files[str(qualified.relative_to(ROOT))] = digest(qualified)
    receipt = dict(label=label, base='ed4ff56c0072e479a802ff79a111a1b2bc4b9ef2',
                   source_files=files, view_files={},
                   work_roots={'root_a': d['root_a'], 'root_b': d['root_b']},
                   work_identities={'root_a': ident(d['root_a']),
                                    'root_b': ident(d['root_b'])},
                   profiles={'a': d['home_a'], 'b': d['home_b']},
                   production_matched={n: files[n] for n in PRODUCT},
                   qualification=result, acceptance=False, independent_review=False)
    target = E / (PREFIX + '-' + label + '-freeze.json')
    assert not target.exists()
    write(target, receipt)
    print(json.dumps(dict(freeze=str(target), source_files=len(files),
                          work_roots=d['root_a'] + ' ' + d['root_b'], passed=True)))
    return receipt


def verify(label):
    r = json.loads((E / (PREFIX + '-' + label + '-freeze.json')).read_text())
    for name, value in r['source_files'].items():
        assert digest(ROOT / name) == value, name
    for name, root in r['work_roots'].items():
        assert ident(root) == r['work_identities'][name], name
    print('FROZEN-CANDIDATE-MATCH', label)
    return True


if __name__ == '__main__':
    verify(sys.argv[2]) if sys.argv[1] == 'verify' else freeze(sys.argv[1])
