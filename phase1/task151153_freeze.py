"""Freeze the exact maintained suite + exercised production view bytes; --verify-only
replays the candidate and prints FROZEN-CANDIDATE-MATCH."""
import hashlib, json, sys
from pathlib import Path
from task151153_launch import ROOT, BASE, E, write

PRODUCT = ["hermes_cli/confinement.py", "tools/code_execution_tool.py",
           "tools/code_execution_rpc.py", "tools/code_execution_env.py",
           "tools/code_kernel.py", "tools/code_kernel_remote.py", "tools/registry.py",
           "tools/file_tools.py", "tools/file_tools_paths.py",
           "tools/file_tools_read_tracking.py", "tools/file_tools_write_guards.py",
           "tools/file_operations.py", "tools/file_operations_search.py",
           "tools/file_operations_lint.py", "tools/file_operations_native.py",
           "tools/read_extract.py", "tools/patch_parser.py", "tools/file_state.py"]
ACTORS = ["task151153_common.py", "task151153_actor.py", "task151153_extra_actor.py"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    view = Path(d['view']); w = Path(d['work'])
    files = {}; viewfiles = {}; matched = {}
    for p in sorted((ROOT / 'phase1').glob('task151153*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    for name in ('phase1/task135_common.py', 'phase1/task151153-human-suite.md'):
        if (ROOT / name).is_file():
            files[name] = digest(ROOT / name)
    for name in PRODUCT:
        p = ROOT / name
        assert p.is_file(), name
        q = Path(d['installation']) / name
        assert q.is_file(), name
        assert p.read_bytes() == q.read_bytes(), 'production/view mismatch: ' + name
        files[name] = digest(p); viewfiles[str(q)] = digest(q); matched[name] = True
    for name in ACTORS:
        p = ROOT / 'phase1' / name
        q = w / name
        assert p.read_bytes() == q.read_bytes(), 'actor/view mismatch ' + name
        viewfiles[str(q)] = digest(q)
    for row in ('1.51', '1.52', '1.53'):
        p = E / ('task-' + row + '-' + label + '-qualified.json')
        assert json.loads(p.read_text())['summary']['errors'] == []
        files[str(p.relative_to(ROOT))] = digest(p)
    qualified = E / ('task-1.51-1.53-' + label + '-qualified.json')
    result = json.loads(qualified.read_text())
    assert result['passed']
    files[str(qualified.relative_to(ROOT))] = digest(qualified)
    v = view.stat(); root = w.stat()
    receipt = dict(label=label, base='2fefac4ed18cb57cf822e183e57d4d38a54c0d89',
                   source_files=files, view_files=viewfiles,
                   view_identity=[v.st_dev, v.st_ino], work_identity=[root.st_dev, root.st_ino],
                   view=d['view'], runtime_key=d['key'], ready=(view / '.ready').read_text(),
                   production_matched=matched,
                   owned_resources=dict(root=str(BASE), registry=d['registry'], work=d['work'],
                                        view=d['view'], profile='proc151153',
                                        temporary_lifetime='retained for independent review; no cleanup/staging/commit by implementer'),
                   model_route=dict(provider='deepseek-v4-pro', model='deepseek-v4-pro',
                                    source='session metadata; no provider/credential reads or model calls'),
                   qualification=result, acceptance=False, independent_review=False)
    target = E / ('task-1.51-1.53-' + label + '-freeze.json')
    assert not target.exists()
    write(target, receipt)
    print(json.dumps(dict(freeze=str(target), source_files=len(files), view_files=len(viewfiles),
                          view=d['view'], passed=True)))
    return receipt


def verify(label):
    p = E / ('task-1.51-1.53-' + label + '-freeze.json')
    r = json.loads(p.read_text())
    for name, value in r['source_files'].items():
        assert digest(ROOT / name) == value, name
    for name, value in r['view_files'].items():
        assert digest(Path(name)) == value, name
    for name, key in ((r['view'], 'view_identity'), (r['owned_resources']['work'], 'work_identity')):
        s = Path(name).stat()
        assert [s.st_dev, s.st_ino] == r[key], name
    print('FROZEN-CANDIDATE-MATCH', label)
    return True


if __name__ == '__main__':
    verify(sys.argv[2]) if sys.argv[1] == 'verify' else freeze(sys.argv[1])
