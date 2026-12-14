"""Freeze the exact maintained suite + exercised production view bytes; --verify-only
replays the candidate and prints FROZEN-CANDIDATE-MATCH."""
import hashlib, json, sys
from pathlib import Path
from task171174_launch import ROOT, BASE, E, write, PREFIX, ROWS

PRODUCT = ["hermes_cli/confinement.py",
           "hermes_cli/profiles.py",
           "hermes_cli/_profile_selection.py",
           "hermes_cli/env_loader.py",
           "hermes_constants.py",
           "tools/terminal_tool.py",
           "tools/terminal_tool_background.py",
           "tools/process_registry.py"]
ACTORS = ["task171174_common.py", "task171174_direct_actor.py",
          "task171174_simultaneous_inside.py", "task171174_recovery_actor.py",
          "task171174_process_actor.py"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ident(p):
    s = Path(p).stat()
    return [s.st_dev, s.st_ino]


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    view = Path(d['view'])
    roots = {n: Path(d['profiles'][n]['root']) for n in ('proc171a', 'proc171b')}
    files = {}
    viewfiles = {}
    matched = {}
    for p in sorted((ROOT / 'phase1').glob('task171174*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    for name in ('phase1/task135_common.py', 'phase1/task171174-human-suite.md'):
        if (ROOT / name).is_file():
            files[name] = digest(ROOT / name)
    for name in PRODUCT:
        p = ROOT / name
        assert p.is_file(), name
        q = Path(d['installation']) / name
        assert q.is_file(), name
        assert p.read_bytes() == q.read_bytes(), 'production/view mismatch: ' + name
        files[name] = digest(p)
        viewfiles[str(q)] = digest(q)
        matched[name] = True
    for name in ACTORS:
        p = ROOT / 'phase1' / name
        for w in roots.values():
            q = w / name
            assert q.is_file(), name
            assert p.read_bytes() == q.read_bytes(), 'actor/view mismatch ' + name
            viewfiles[str(q)] = digest(q)
    for row in ROWS:
        p = E / ('task-' + row + '-' + label + '-qualified.json')
        assert json.loads(p.read_text())['summary']['errors'] == []
        files[str(p.relative_to(ROOT))] = digest(p)
    qualified = E / (PREFIX + '-' + label + '-qualified.json')
    result = json.loads(qualified.read_text())
    assert result['passed']
    files[str(qualified.relative_to(ROOT))] = digest(qualified)
    receipt = dict(label=label, base='545711fecc484c86f6ff2a91c7be11a6366bd4d5',
                   source_files=files, view_files=viewfiles,
                   view_identity=ident(view), view=d['view'], runtime_key=d['key'],
                   ready=(view / '.ready').read_text(),
                   work_roots={n: str(roots[n]) for n in roots},
                   work_identities={n: ident(roots[n]) for n in roots},
                   production_matched=matched,
                   owned_resources=dict(root=str(BASE), registry=d['registry'],
                                        view=d['view'], profiles=list(d['profiles'].keys()),
                                        temporary_lifetime='retained for independent review; no cleanup/staging/commit by implementer'),
                   model_route=dict(provider='deepseek-v4-pro', model='deepseek-v4-pro',
                                    source='session metadata; no provider/credential reads or model calls'),
                   qualification=result, acceptance=False, independent_review=False)
    target = E / (PREFIX + '-' + label + '-freeze.json')
    assert not target.exists()
    write(target, receipt)
    print(json.dumps(dict(freeze=str(target), source_files=len(files), view_files=len(viewfiles),
                          view=d['view'], passed=True)))
    return receipt


def verify(label):
    p = E / (PREFIX + '-' + label + '-freeze.json')
    r = json.loads(p.read_text())
    for name, value in r['source_files'].items():
        assert digest(ROOT / name) == value, name
    for name, value in r['view_files'].items():
        assert digest(Path(name)) == value, name
    assert ident(r['view']) == r['view_identity']
    for n, root in r['work_roots'].items():
        assert ident(root) == r['work_identities'][n], n
    print('FROZEN-CANDIDATE-MATCH', label)
    return True


if __name__ == '__main__':
    verify(sys.argv[2]) if sys.argv[1] == 'verify' else freeze(sys.argv[1])
