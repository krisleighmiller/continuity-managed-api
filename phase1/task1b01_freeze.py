"""Freeze the exercised production view + suite bytes; --verify-only replays."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b01_launch import ROOT, BASE, E, PREFIX, write

PRODUCT = ['hermes_cli/confinement.py']
ACTORS = []


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ident(p):
    s = Path(p).stat()
    return [s.st_dev, s.st_ino]


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    home = Path(d['home'])
    files = {}
    viewfiles = {}
    for p in sorted((ROOT / 'phase1').glob('task1b01*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    for name in ('phase1/task1b01-human-suite.md', 'tests/test_bound_stdio.py'):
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
    receipt = dict(label=label, base='31b13e0ce153029e26ca0e489775f59286f02827',
                   source_files=files, view_files=viewfiles,
                   work_root=d['root'], work_identity=ident(d['root']),
                   profile=str(home), production_matched=dict(confined=files['hermes_cli/confinement.py']),
                   qualification=result, acceptance=False, independent_review=False)
    target = E / (PREFIX + '-' + label + '-freeze.json')
    assert not target.exists()
    write(target, receipt)
    print(json.dumps(dict(freeze=str(target), source_files=len(files),
                          work_root=d['root'], passed=True)))
    return receipt


def verify(label):
    r = json.loads((E / (PREFIX + '-' + label + '-freeze.json')).read_text())
    for name, value in r['source_files'].items():
        assert digest(ROOT / name) == value, name
    assert ident(r['work_root']) == r['work_identity'], r['work_root']
    print('FROZEN-CANDIDATE-MATCH', label)
    return True


if __name__ == '__main__':
    verify(sys.argv[2]) if sys.argv[1] == 'verify' else freeze(sys.argv[1])
