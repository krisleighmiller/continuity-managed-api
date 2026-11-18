"""Real-kernel profile confinement checks; no model/API calls."""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import pytest

REPO = Path(__file__).resolve().parents[1]


def module():
    try:
        return importlib.import_module('hermes_cli.confinement')
    except ModuleNotFoundError:
        pytest.fail('native profile confinement admission is not implemented')


def test_binding_is_pinned_and_replacement_fails(monkeypatch):
    with tempfile.TemporaryDirectory(prefix='continuity-binding-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        root = base / 'work'
        root.mkdir()
        home = base / 'profile'
        home.mkdir()
        c = module()
        c.bind_profile(home, root, 'binder')
        with c.open_binding(home) as binding:
            assert os.fstat(binding.root_fd).st_ino == root.stat().st_ino
        root.rename(base / 'old')
        root.mkdir()
        scans = []
        validator = c._validate_tree
        def scan(*args, **kwargs):
            scans.append(True)
            return validator(*args, **kwargs)
        monkeypatch.setattr(c, '_validate_tree', scan)
        with pytest.raises(c.ConfinementError, match='identity'):
            with c.open_binding(home):
                pass
        assert not scans, 'replacement root must be rejected before descendant lookup'


def test_missing_binding_and_unsafe_tree_fail_closed():
    with tempfile.TemporaryDirectory(prefix='continuity-binding-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        root = base / 'work'
        root.mkdir()
        home = base / 'profile'
        home.mkdir()
        c = module()
        c.bind_profile(home, root, 'test')
        (home / 'confinement.json').unlink()
        with pytest.raises(c.ConfinementError):
            with c.open_binding(home):
                pass
        outside = base / 'outside'
        outside.write_text('outside')
        os.link(outside, root / 'alias')
        with pytest.raises(c.ConfinementError, match='hard.link'):
            c.bind_profile(base / 'other-profile', root, 'test')


def test_native_create_and_execute_confined_profile():
    module()
    with tempfile.TemporaryDirectory(prefix='continuity-profile-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        root = base / 'work'
        root.mkdir()
        outside = base / 'outside'
        outside.write_text('OUTSIDE-MARKER')
        env = {'PATH': '/usr/bin:/bin', 'HOME': str(base / 'home'),
               'HERMES_HOME': str(base / 'hermes'), 'HERMES_DISABLE_LAZY_INSTALLS': '1',
               'PYTHONPATH': str(REPO)}
        cli = [sys.executable, '-m', 'hermes_cli.main']
        create = subprocess.run(cli + ['profile', 'create', 'confined-test', '--no-alias', '--no-skills',
                                       '--confined-root', str(root)], env=env, cwd=REPO,
                                text=True, capture_output=True, timeout=90, check=False)
        assert create.returncode == 0, create.stdout + create.stderr
        script = """import os,pathlib,subprocess
import ruamel.yaml
from tools.file_tools import read_file_tool, write_file_tool
assert 'error' not in write_file_tool('/work/native.txt', 'NATIVE')
assert 'NATIVE' in read_file_tool('/work/native.txt')
p=pathlib.Path('nested');p.mkdir(exist_ok=True);os.chdir(p)
pathlib.Path('result').write_text('INSIDE')
assert pathlib.Path('result').read_text()=='INSIDE'
try: pathlib.Path(OUTSIDE).read_text()
except OSError: pass
else: raise AssertionError('outside read succeeded')
try: pathlib.Path(OUTSIDE).write_text('BAD')
except OSError: pass
else: raise AssertionError('outside write succeeded')
assert subprocess.run(['/bin/sh','-c','test ! -e '+OUTSIDE]).returncode==0
print('CONFINED-OK')
""".replace('OUTSIDE', repr(str(outside)))
        run = subprocess.run(cli + ['profile', 'run', 'confined-test', '--', '/runtime/venv/bin/python', '-c', script],
                             env=env, cwd=REPO, text=True, capture_output=True, timeout=420, check=False)
        assert run.returncode == 0, run.stdout + run.stderr
        assert 'CONFINED-OK' in run.stdout
        assert (root / 'nested/result').read_text() == 'INSIDE'
        assert outside.read_text() == 'OUTSIDE-MARKER'
        external_config = base / 'hermes/profiles/confined-test/config.yaml'
        before = external_config.read_bytes() if external_config.exists() else None
        env['TERMINAL_CWD'] = str(outside.parent)
        selected = subprocess.run(cli + ['-p', 'confined-test', 'config', 'set', 'terminal.cwd', '/work'],
                                  env=env, cwd=REPO, text=True, capture_output=True, timeout=90, check=False)
        assert selected.returncode == 0, selected.stdout + selected.stderr
        assert 'cwd: /work' in (root / '.hermes/profiles/confined-test/config.yaml').read_text()
        assert (external_config.read_bytes() if external_config.exists() else None) == before


def test_direct_host_helper_cannot_adopt_bound_profile(monkeypatch):
    with tempfile.TemporaryDirectory(prefix='continuity-helper-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        root = base / 'work'
        root.mkdir()
        home = base / 'profile'
        home.mkdir()
        c = module()
        c.bind_profile(home, root, 'test')
        monkeypatch.setenv('HERMES_HOME', str(home))
        from hermes_constants import get_hermes_home
        with pytest.raises(c.ConfinementError, match='native confined launcher'):
            get_hermes_home()
        from hermes_constants import get_process_hermes_home
        with pytest.raises(c.ConfinementError, match='native confined launcher'):
            get_process_hermes_home()


def test_runtime_recipe_preserves_public_executable_alternatives():
    c = module()
    destinations = {dest for source, dest in c._runtime_files()}
    for name in ('awk', 'editor', 'vi', 'vim', 'pager', 'nc', 'sudo'):
        source = Path('/usr/bin') / name
        if source.is_file():
            assert str(source) in destinations, f'public alternative silently omitted: {source}'


def test_evidence_snapshot_does_not_follow_fixture_symlinks():
    from phase1.human_suite import snapshot
    with tempfile.TemporaryDirectory(prefix='continuity-witness-', dir='/var/tmp') as tmp:
        root = Path(tmp)
        (root / 'file').write_text('CONTROL')
        (root / 'link').symlink_to('file')
        os.utime(root / 'link', ns=(1, 1), follow_symlinks=False)
        assert snapshot(root) == snapshot(root)


def test_native_profile_publication_is_already_bound(monkeypatch):
    with tempfile.TemporaryDirectory(prefix='continuity-publication-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        root = base / 'work'; root.mkdir()
        monkeypatch.setenv('HOME', str(base / 'home'))
        monkeypatch.setenv('HERMES_HOME', str(base / 'hermes'))
        from hermes_cli.profiles import create_profile
        home = create_profile('atomic-confined', no_alias=True, no_skills=True, confined_root=str(root))
        assert module().is_bound(home)
        with module().open_binding(home) as binding:
            assert binding.root == root
        from hermes_cli.profiles import profiles_to_serve
        assert 'atomic-confined' not in {name for name, path in profiles_to_serve(True)}


def test_runtime_view_is_shared_across_relaunches(monkeypatch):
    c = module()
    assert hasattr(c, '_runtime_view'), 'runtime view reuse is not implemented'
    with tempfile.TemporaryDirectory(prefix='continuity-runtime-cache-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        home = base / 'hermes/profiles/test'; home.mkdir(parents=True)
        cfg = base / 'cfg'; cfg.write_text('home = original')
        launcher = base / 'launcher'; launcher.write_text('#!' + sys.executable + '\nprint("CONTROL")\n'); launcher.chmod(0o755)
        calls = []
        def files():
            calls.append(1)
            yield cfg, '/runtime/venv/pyvenv.cfg'
            yield launcher, '/runtime/venv/bin/hermes-test'
        monkeypatch.setattr(c, '_runtime_files', files)
        a = c._runtime_view(home)
        b = c._runtime_view(home)
        assert a == b and a.stat().st_ino == b.stat().st_ino
        assert calls == [1], 'do not build a new full runtime per relaunch/case'
        assert (a / 'runtime/venv/bin/hermes-test').read_text().splitlines()[0] == '#!/runtime/venv/bin/python'


def test_cached_native_file_route_refuses_before_host_metadata(monkeypatch):
    from tools import file_tools
    with tempfile.TemporaryDirectory(prefix='continuity-host-route-', dir='/var/tmp') as tmp:
        base = Path(tmp); root = base / 'work'; root.mkdir()
        home = base / 'profile'; home.mkdir()
        outside = base / 'outside'; outside.write_text('OUTSIDE')
        module().bind_profile(home, root, 'test')
        seen = []
        def device_probe(path, **kwargs):
            seen.append(os.stat(path).st_ino)
            return False
        monkeypatch.setattr(file_tools, '_is_blocked_device', device_probe)
        reader = file_tools.read_file_tool  # retain an actual already-resolved callable
        monkeypatch.setenv('HERMES_HOME', str(home))
        try:
            result = reader(str(outside), task_id='already-imported-host-route')
        except module().ConfinementError:
            result = 'native confined launcher'
        assert seen == [], 'host metadata probe ran before admission refusal'
        assert 'native confined launcher' in result


def test_entirely_inside_hardlinks_remain_useful_on_relaunch():
    with tempfile.TemporaryDirectory(prefix='continuity-inside-links-', dir='/var/tmp') as tmp:
        base = Path(tmp); root = base / 'work'; root.mkdir()
        (root / 'first').write_text('INSIDE')
        os.link(root / 'first', root / 'second')
        home = base / 'profile'; home.mkdir()
        module().bind_profile(home, root, 'linker')
        with module().open_binding(home) as binding:
            assert binding.root == root


def test_admission_pins_directory_before_replacement(monkeypatch):
    c = module()
    with tempfile.TemporaryDirectory(prefix='continuity-admission-race-', dir='/var/tmp') as tmp:
        base = Path(tmp); root = base / 'work'; root.mkdir()
        child = root / 'child'; child.mkdir(); (child / 'inside').write_text('INSIDE')
        outside = base / 'outside'; outside.mkdir(); (outside / 'secret').write_text('OUTSIDE')
        child_inode = child.stat().st_ino
        outside_inode = outside.stat().st_ino
        real_scandir = os.scandir
        attacked = []; outside_scans = []
        def scan(path):
            is_child = (isinstance(path, int) and os.fstat(path).st_ino == child_inode) or (not isinstance(path,int) and Path(path) == child)
            if is_child and not attacked:
                child.rename(root / 'retained-child')
                child.symlink_to(outside, target_is_directory=True)
                attacked.append(True)
            if isinstance(path,int):
                escaped = os.fstat(path).st_ino == outside_inode
            else:
                escaped = Path(path).resolve() == outside
            if escaped: outside_scans.append(True)
            return real_scandir(path)
        with monkeypatch.context() as m:
            m.setattr(os, 'scandir', scan)
            c._validate_tree(root)
        assert attacked, 'race trigger did not execute'
        assert not outside_scans, 'host admission followed a replaced component into the real outside target'


def test_profile_state_copy_does_not_follow_replaced_parent(monkeypatch):
    c = module()
    with tempfile.TemporaryDirectory(prefix='continuity-state-copy-race-', dir='/var/tmp') as tmp:
        base=Path(tmp);root=base/'work';root.mkdir();outside=base/'outside';outside.mkdir()
        (outside/'profiles').mkdir()
        monkeypatch.setenv('HOME',str(base/'home'));monkeypatch.setenv('HERMES_HOME',str(base/'hermes'))
        from hermes_cli.profiles import get_profile_dir
        home=get_profile_dir('state-race')
        real_scan=os.scandir;attacked=[]
        def scan(path):
            if not isinstance(path,int) and Path(path)==home and not attacked and (root/'.hermes').is_dir():
                (root/'.hermes').rename(root/'retained-state')
                (root/'.hermes').symlink_to(outside,target_is_directory=True)
                attacked.append(True)
            return real_scan(path)
        with monkeypatch.context() as m:
            m.setattr(os,'scandir',scan)
            try: c.create_bound_profile('state-race',str(root))
            except (c.ConfinementError,OSError): pass
        assert attacked, 'state-copy race did not execute'
        assert not (outside/'profiles/state-race').exists(), 'host helper wrote the real outside target'


def test_registration_identity_survives_native_staging(monkeypatch):
    c=module()
    with tempfile.TemporaryDirectory(prefix='continuity-registration-race-',dir='/var/tmp') as tmp:
        base=Path(tmp);root=base/'work';root.mkdir()
        monkeypatch.setenv('HOME',str(base/'home'));monkeypatch.setenv('HERMES_HOME',str(base/'hermes'))
        real_bind=c.bind_profile
        def replace_then_bind(*args,**kwargs):
            root.rename(base/'original-work');root.mkdir()
            return real_bind(*args,**kwargs)
        monkeypatch.setattr(c,'bind_profile',replace_then_bind)
        from hermes_cli.profiles import create_profile,get_profile_dir
        with pytest.raises(c.ConfinementError,match='identity'):
            create_profile('registration-race',no_alias=True,no_skills=True,confined_root=root)
        assert not get_profile_dir('registration-race').exists()


def test_writable_root_cannot_overlap_trusted_inputs(monkeypatch):
    c=module()
    with tempfile.TemporaryDirectory(prefix='continuity-trusted-roots-',dir='/var/tmp') as tmp:
        base=Path(tmp);source=base/'mutable/installation';(source/'hermes_cli').mkdir(parents=True)
        (source/'hermes_cli/confinement.py').write_text('SYNTHETIC-PUBLIC-SOURCE')
        (source/'nested').mkdir()
        home=base/'registry/profiles/test'
        cache=base/'registry/confinement-runtime-views';(cache/'nested').mkdir(parents=True)
        monkeypatch.setattr(c,'__file__',str(source/'hermes_cli/confinement.py'))
        sibling_profile=base/'registry/profiles/other';sibling_profile.mkdir(parents=True)
        for root in (source,source.parent,source/'nested',cache,cache/'nested',sibling_profile):
            with pytest.raises(c.ConfinementError,match='trusted'):
                c.validate_registration(home,root)


def test_retarget_refuses_before_candidate_tree_lookup(monkeypatch):
    c=module()
    with tempfile.TemporaryDirectory(prefix='continuity-retarget-',dir='/var/tmp') as tmp:
        base=Path(tmp);root=base/'work';root.mkdir();other=base/'outside';other.mkdir();home=base/'profile'
        c.bind_profile(home,root,'test')
        def forbidden(*args,**kwargs): raise AssertionError('retarget candidate was inspected')
        monkeypatch.setattr(c,'_validate_tree',forbidden)
        with pytest.raises(c.ConfinementError,match='already bound'):
            c.bind_profile(home,other,'test')
        with pytest.raises(c.ConfinementError,match='already bound'):
            c.validate_registration(home,other)


def test_empty_cli_binding_never_creates_an_ordinary_profile():
    with tempfile.TemporaryDirectory(prefix='continuity-empty-binding-', dir='/var/tmp') as tmp:
        base=Path(tmp)
        env={'HOME':str(base/'home'),'HERMES_HOME':str(base/'hermes'),'PATH':'/usr/bin:/bin',
             'PYTHONPATH':str(REPO),'HERMES_DISABLE_LAZY_INSTALLS':'1'}
        r=subprocess.run([sys.executable,'-m','hermes_cli.main','profile','create','invalid-binding',
                          '--confined-root','','--no-skills','--no-alias'],cwd=REPO,env=env,capture_output=True,text=True,timeout=90,check=False)
        assert r.returncode != 0, r.stdout+r.stderr
        assert not (base/'hermes/profiles/invalid-binding').exists()


def test_runtime_cache_ignores_git_checkpoint_but_tracks_runtime_source(monkeypatch):
    """A WIP commit/evidence edit is not a changed runtime; actual code is."""
    c = module()
    with tempfile.TemporaryDirectory(prefix='continuity-runtime-key-', dir='/var/tmp') as tmp:
        base = Path(tmp)
        repo = base / 'repo'
        (repo / 'hermes_cli').mkdir(parents=True)
        source = repo / 'hermes_cli/confinement.py'
        source.write_text('# synthetic public runtime source\n')
        # The public recipe now includes the pinned rootless cron payload. Keep
        # this cache-key fixture complete without weakening production pinning.
        import shutil
        for rel in ('hermes_cli/rootless_crond.py', 'hermes_cli/rootless_crond',
                    'hermes_cli/_vendor/supercronic-linux-amd64',
                    'hermes_cli/_vendor/supercronic.json',
                    'hermes_cli/_vendor/LICENSE-supercronic.md'):
            target = repo / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / rel, target)
        engine = repo / 'engine.py'
        engine.write_text('VALUE = 1\n')
        (repo / 'phase1/evidence').mkdir(parents=True)
        evidence = repo / 'phase1/evidence/progress.json'
        evidence.write_text('{"progress": 1}')
        monkeypatch.setattr(c, '__file__', str(source))
        home = base / 'registry/profiles/test'
        home.mkdir(parents=True)
        cfg = base / 'cfg'
        cfg.write_text('home = synthetic')
        calls = []
        def files():
            calls.append(1)
            yield cfg, '/runtime/venv/pyvenv.cfg'
            yield engine, '/runtime/hermes/engine.py'
        monkeypatch.setattr(c, '_runtime_files', files)
        state = {'revision': b'first-wip\n', 'diff': b'first diff'}
        real_check_output = subprocess.check_output
        def git(argv, **kwargs):
            if argv[:1] != ['/usr/bin/git']:
                return real_check_output(argv, **kwargs)
            if 'rev-parse' in argv:
                return state['revision']
            if 'diff' in argv:
                return state['diff']
            if 'ls-files' in argv:
                return b'hermes_cli/confinement.py\0engine.py\0phase1/evidence/progress.json\0'
            raise AssertionError(argv)
        monkeypatch.setattr(subprocess, 'check_output', git)
        first = c._runtime_view(home)
        evidence.write_text('{"progress": 2}')
        state.update(revision=b'next-wip\n', diff=b'')
        second = c._runtime_view(home)
        assert first == second, 'Git/evidence-only checkpoints must reuse the same public runtime'
        assert calls == [1]
        engine.write_text('VALUE = 2\n')
        third = c._runtime_view(home)
        assert third != first, 'changed runtime code must never reuse stale source bytes'
        assert (third / 'runtime/hermes/engine.py').read_text() == 'VALUE = 2\n'
        assert calls == [1, 1]


def test_seccomp_preserves_zero_flag_unshare_without_granting_namespace_authority():
    # Exercise the actual exported BPF in a disposable child, not mocked rules.
    source = r"""import ctypes,errno,json,os
from hermes_cli.confinement import _seccomp_fd
fd=_seccomp_fd();raw=os.read(fd,1048576);os.close(fd)
class Program(ctypes.Structure):
    _fields_=[('length',ctypes.c_ushort),('filter',ctypes.c_void_p)]
blob=ctypes.create_string_buffer(raw)
program=Program(len(raw)//8,ctypes.addressof(blob))
libc=ctypes.CDLL(None,use_errno=True)
assert libc.prctl(38,1,0,0,0)==0
assert libc.prctl(22,2,ctypes.byref(program),0,0)==0
result=[]
for flags in [0,0x00020000,0x10000000,0x40000000,0x10020000]:
    ctypes.set_errno(0);rc=libc.unshare(flags);result.append([flags,rc,ctypes.get_errno()])
print(json.dumps(result))
"""
    run=subprocess.run([sys.executable,'-c',source],cwd=REPO,capture_output=True,text=True,timeout=20)
    assert run.returncode==0,run.stdout+run.stderr
    results=json.loads(run.stdout)
    assert results[0]==[0,0,0], 'unshare(0) changes no authority and must stay useful'
    assert all(rc==-1 and err==1 for flags,rc,err in results[1:]),results


def test_system_state_uses_root_custody_and_refuses_outward_parent_alias():
    c=module()
    with tempfile.TemporaryDirectory(prefix='continuity-system-state-',dir='/var/tmp') as tmp:
        base=Path(tmp);root=base/'work';root.mkdir();outside=base/'outside';outside.mkdir()
        marker=outside/'marker';marker.write_text('OUTSIDE-SYSTEM-37')
        rootfd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            (root/'.hermes').mkdir();(root/'.hermes/system').symlink_to(outside,target_is_directory=True)
            with pytest.raises(OSError):
                with c._system_state(rootfd):pass
            assert list(outside.iterdir())==[marker]
            assert marker.read_text()=='OUTSIDE-SYSTEM-37'
            (root/'.hermes/system').unlink()
            with c._system_state(rootfd) as system:
                assert os.fstat(system['var']).st_ino==(root/'.hermes/system/var').stat().st_ino
                assert os.fstat(system['modules']).st_ino==(root/'.hermes/system/modules').stat().st_ino
            status=root/'.hermes/system/var/lib/dpkg/status';status.write_text('OWN-DATABASE')
            with c._system_state(rootfd):pass
            assert status.read_text()=='OWN-DATABASE'
        finally:os.close(rootfd)
