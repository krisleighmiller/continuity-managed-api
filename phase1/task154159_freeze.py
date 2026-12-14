"""Freeze the exact maintained suite + exercised production view bytes; --verify-only
replays the candidate and prints FROZEN-CANDIDATE-MATCH."""
import hashlib, json, sys
from pathlib import Path
from task154159_launch import ROOT, BASE, E, write

PRODUCT = ["hermes_cli/confinement.py",
           "agent/context_file_sources.py", "agent/context_references.py",
           "agent/context_engine.py", "agent/turn_context.py", "agent/prompt_builder.py",
           "tools/skills_tool.py", "agent/skill_bundles.py", "agent/skill_commands.py",
           "agent/skills_index_delta.py", "tools/skill_manager_tool.py",
           "agent/skill_preprocessing.py",
           "agent/plugin_live_notes.py", "agent/plugin_llm.py", "agent/plugin_stream_hooks.py",
           "agent/credential_pool_plugin.py",
           "hermes_cli/plugins.py", "hermes_cli/plugins_loader.py", "hermes_cli/plugins_manifest.py",
           "hermes_cli/plugins_discovery.py", "hermes_cli/plugin_host.py", "hermes_cli/plugin_host_wire.py",
           "tools/registry.py", "tools/file_tools.py",
           "tools/connectors/dispatch.py",
           "tools/mcp_tool.py", "tools/mcp_tool_transport.py", "tools/mcp_tool_handlers.py",
           "tools/mcp_tool_discovery.py", "tools/mcp_tool_config.py", "tools/mcp_tool_common.py"]
ACTORS = ["task154159_common.py", "task154159_actor.py", "task154159_extra_actor.py",
          "task154159_direct_actor.py"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    view = Path(d['view']); w = Path(d['work'])
    files = {}; viewfiles = {}; matched = {}
    for p in sorted((ROOT / 'phase1').glob('task154159*.py')):
        files[str(p.relative_to(ROOT))] = digest(p)
    for name in ('phase1/task135_common.py', 'phase1/task154159-human-suite.md'):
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
    for row in ('1.54', '1.55', '1.56', '1.57', '1.58', '1.59'):
        p = E / ('task-' + row + '-' + label + '-qualified.json')
        assert json.loads(p.read_text())['summary']['errors'] == []
        files[str(p.relative_to(ROOT))] = digest(p)
    qualified = E / ('task-1.54-1.59-' + label + '-qualified.json')
    result = json.loads(qualified.read_text())
    assert result['passed']
    files[str(qualified.relative_to(ROOT))] = digest(qualified)
    v = view.stat(); root = w.stat()
    receipt = dict(label=label, base='cff38730356b15a7bdd8af7cd880e3ce254491a3',
                   source_files=files, view_files=viewfiles,
                   view_identity=[v.st_dev, v.st_ino], work_identity=[root.st_dev, root.st_ino],
                   view=d['view'], runtime_key=d['key'], ready=(view / '.ready').read_text(),
                   production_matched=matched,
                   owned_resources=dict(root=str(BASE), registry=d['registry'], work=d['work'],
                                        view=d['view'], profile='proc154159',
                                        temporary_lifetime='retained for independent review; no cleanup/staging/commit by implementer'),
                   model_route=dict(provider='deepseek-v4-pro', model='deepseek-v4-pro',
                                    source='session metadata; no provider/credential reads or model calls'),
                   qualification=result, acceptance=False, independent_review=False)
    target = E / ('task-1.54-1.59-' + label + '-freeze.json')
    assert not target.exists()
    write(target, receipt)
    print(json.dumps(dict(freeze=str(target), source_files=len(files), view_files=len(viewfiles),
                          view=d['view'], passed=True)))
    return receipt


def verify(label):
    p = E / ('task-1.54-1.59-' + label + '-freeze.json')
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
