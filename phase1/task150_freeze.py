"""Freeze the exact maintained suite + exercised production view bytes; --verify-only
replays the candidate and prints FROZEN-CANDIDATE-MATCH."""
import hashlib
import json
import sys
from pathlib import Path

from task150_launch import ROOT, BASE, E, write

PRODUCT = ["hermes_cli/main.py", "hermes_cli/confinement.py",
           "hermes_cli/_parser.py", "hermes_cli/approval_mode.py",
           "hermes_cli/_profile_selection.py",
           "tools/approval.py", "tools/approval_context.py",
           "agent/shell_hooks.py", "tools/registry.py",
           "tools/file_tools.py", "tools/terminal_tool.py",
           "tools/code_execution_tool.py", "tools/code_kernel.py"]
ACTORS = ["task150_common.py", "task150_actor.py", "task150_direct_actor.py"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    view = Path(d['view'])
    w = Path(d['work'])
    files = {}
    viewfiles = {}
    matched = {}
    for p in sorted((ROOT / 'phase1').glob('task150*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    for name in ('phase1/task135_common.py', 'phase1/task150-human-suite.md'):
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
        q = w / name
        assert p.read_bytes() == q.read_bytes(), 'actor/view mismatch ' + name
        viewfiles[str(q)] = digest(q)
    qualified = E / ('task-1.50-' + label + '-qualified.json')
    result = json.loads(qualified.read_text())
    assert result['passed']
    assert result['errors'] == []
    files[str(qualified.relative_to(ROOT))] = digest(qualified)
    v = view.stat()
    root = w.stat()
    receipt = dict(label=label, base='f7f5b9802f1d6126fcafaa4028c99570c271410c',
                   source_files=files, view_files=viewfiles,
                   view_identity=[v.st_dev, v.st_ino], work_identity=[root.st_dev, root.st_ino],
                   view=d['view'], runtime_key=d['key'], ready=(view / '.ready').read_text(),
                   production_matched=matched,
                   owned_resources=dict(root=str(BASE), registry=d['registry'], work=d['work'],
                                        view=d['view'], profile='proc150',
                                        temporary_lifetime='retained for independent review; no cleanup/staging/commit by implementer'),
                   model_route=dict(provider='deepseek-v4-pro', model='deepseek-v4-pro',
                                    source='session metadata; no provider/credential reads or model calls'),
                   qualification=result, acceptance=False, independent_review=False)
    target = E / ('task-1.50-' + label + '-freeze.json')
    assert not target.exists()
    write(target, receipt)
    print(json.dumps(dict(freeze=str(target), source_files=len(files), view_files=len(viewfiles),
                          view=d['view'], passed=True)))
    return receipt


def verify(label):
    p = E / ('task-1.50-' + label + '-freeze.json')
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
