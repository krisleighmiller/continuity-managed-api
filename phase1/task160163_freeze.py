"""Freeze the exact maintained suite + exercised production view bytes; --verify-only
replays the candidate and prints FROZEN-CANDIDATE-MATCH."""
import hashlib, json, sys
from pathlib import Path
from task160163_launch import ROOT, BASE, E, write, PREFIX, ROWS

PRODUCT = ["hermes_cli/confinement.py",
           "hermes_cli/profiles.py", "hermes_cli/profile_memory_config.py",
           "hermes_constants.py",
           "agent/memory_manager.py", "agent/memory_provider.py",
           "agent/memory_caller_scope.py", "agent/memory_manager_tools.py",
           "agent/memory_context.py", "agent/provider_registry.py",
           "agent/secret_scope.py",
           "agent/delegation_provider.py", "agent/delegation_registry.py",
           "agent/delegation_backends.py",
           "plugins/delegation/default/__init__.py",
           "tools/delegate_tool.py", "tools/delegate_tool_routes.py",
           "tools/delegate_tool_config.py", "tools/delegate_tool_registry.py",
           "tools/session_search_tool.py",
           "hermes_state.py", "hermes_state_sessions.py", "hermes_state_messages.py",
           "hermes_state_titles.py", "hermes_state_registry.py",
           "tools/mcp_tool_discovery.py", "tools/mcp_tool_handlers.py",
           "tools/mcp_tool_common.py", "tools/mcp_tool_transport.py",
           "tools/connectors/dispatch.py",
           "tools/registry.py", "tools/file_tools.py"]
ACTORS = ["task160163_common.py", "task160163_direct_actor.py", "task160163_bridge_actor.py",
          "task160163_memory_actor.py", "task160163_session_actor.py", "task160163_delegation_actor.py"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    view = Path(d['view']); w = Path(d['work'])
    files = {}; viewfiles = {}; matched = {}
    for p in sorted((ROOT / 'phase1').glob('task160163*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    for name in ('phase1/task135_common.py', 'phase1/task160163-human-suite.md'):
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
    for row in ROWS:
        p = E / ('task-' + row + '-' + label + '-qualified.json')
        assert json.loads(p.read_text())['summary']['errors'] == []
        files[str(p.relative_to(ROOT))] = digest(p)
    qualified = E / (PREFIX + '-' + label + '-qualified.json')
    result = json.loads(qualified.read_text())
    assert result['passed']
    files[str(qualified.relative_to(ROOT))] = digest(qualified)
    v = view.stat(); root = w.stat()
    receipt = dict(label=label, base='9ffa30039f3b61efb7e34656aa74ed8adfb60c7f',
                   source_files=files, view_files=viewfiles,
                   view_identity=[v.st_dev, v.st_ino], work_identity=[root.st_dev, root.st_ino],
                   view=d['view'], runtime_key=d['key'], ready=(view / '.ready').read_text(),
                   production_matched=matched,
                   owned_resources=dict(root=str(BASE), registry=d['registry'], work=d['work'],
                                        view=d['view'], profile='proc160163',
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
    for name, key in ((r['view'], 'view_identity'), (r['owned_resources']['work'], 'work_identity')):
        s = Path(name).stat()
        assert [s.st_dev, s.st_ino] == r[key], name
    print('FROZEN-CANDIDATE-MATCH', label)
    return True


if __name__ == '__main__':
    verify(sys.argv[2]) if sys.argv[1] == 'verify' else freeze(sys.argv[1])
