"""Task 1.09: fail-closed admission identity, not merely a forged environment flag."""
import json
from pathlib import Path
import pytest
from hermes_cli import confinement as c

@pytest.mark.parametrize("receipt", [None, [], True, 12, "receipt", {"root_identity": None, "host_mount_namespace": 1}, {"root_identity": 2, "host_mount_namespace": 1}])
def test_malformed_kernel_receipt_is_not_admission(monkeypatch, receipt):
    read = Path.read_text
    monkeypatch.setattr(Path, "read_text", lambda p,*a,**k: json.dumps(receipt) if str(p)=="/etc/hermes-confinement.json" else read(p,*a,**k))
    # Supply a real stat rather than depending on /work existing on the test host.
    original = Path.stat
    monkeypatch.setattr(Path, "stat", lambda p,*a,**k: original(Path.cwd(),*a,**k) if str(p)=="/work" else original(p,*a,**k))
    assert c.inside_confinement() is False

@pytest.mark.parametrize("entry", [c.MARKER,c.RECORD])
def test_dangling_binding_metadata_cannot_be_ordinary(tmp_path, entry):
    home=tmp_path/"profile";home.mkdir()
    (home/entry).symlink_to(tmp_path/"missing")
    assert c.is_bound(home)
    with pytest.raises(c.ConfinementError): c.guard_home(home)

@pytest.mark.parametrize("record", [None, [], 2, True, {"version":1,"root":None}, {"version":True,"root":"/not-used"}])
def test_invalid_binding_schema_is_explicit_refusal(tmp_path, record):
    home=tmp_path/"profile";home.mkdir()
    (home/c.MARKER).write_text("1\n")
    (home/c.RECORD).write_text(json.dumps(record))
    with pytest.raises(c.ConfinementError):
        with c.open_binding(home): pytest.fail("invalid binding admitted")

@pytest.fixture
def registry(tmp_path, monkeypatch):
    import hermes_constants as hc
    from hermes_cli import profiles
    root=tmp_path/"registry";root.mkdir();(root/"config.yaml").write_text("model: synthetic-owner")
    sealed=root/"profiles/sealed";sealed.mkdir(parents=True)
    (sealed/"config.yaml").write_text("model: synthetic-confined")
    (sealed/c.MARKER).write_text("1\n")
    ordinary=root/"profiles/ordinary";ordinary.mkdir();(ordinary/"config.yaml").write_text("model: synthetic-ordinary")
    monkeypatch.setattr(hc,'_get_platform_default_hermes_home',lambda:root)
    monkeypatch.setenv('HERMES_HOME',str(root))
    for key in ('HERMES_SUPERVISED_CHILD','HERMES_S6_SUPERVISED_CHILD','HERMES_GATEWAY_EXTERNAL_SUPERVISOR','HERMES_GATEWAY_PROFILE_PIN','INVOCATION_ID'):
        monkeypatch.delenv(key, raising=False)
    return root,sealed,ordinary

@pytest.mark.parametrize('argv',[
    ['hermes','status','--','-p','sealed'],
    ['hermes','mcp','add','synthetic','--args','--profile=sealed'],
    ['hermes','--oneshot','--profile=sealed','status'],
    ['hermes','kanban','serve','-p','8080'],
    ['hermes','-p','no:xdist','status'],
])
def test_early_admission_does_not_adopt_passthrough_profile_flags(registry,monkeypatch,argv):
    calls=[]
    monkeypatch.setattr(c,'run_bound',lambda *a,**k:calls.append(a) or pytest.fail('passthrough selected a confined profile'))
    c.early_dispatch(argv)
    assert not calls

@pytest.mark.parametrize('selection',['specific-env','supervisor'])
def test_early_admission_obeys_native_sticky_exceptions(registry,monkeypatch,selection):
    root,sealed,ordinary=registry
    (root/'active_profile').write_text('sealed')
    if selection=='specific-env':monkeypatch.setenv('HERMES_HOME',str(ordinary))
    else:monkeypatch.setenv('HERMES_SUPERVISED_CHILD','1')
    monkeypatch.setattr(c,'run_bound',lambda *a,**k:pytest.fail('sticky selection overrode pinned native identity'))
    c.early_dispatch(['hermes','status'])

def test_cached_secret_snapshot_is_not_admission(registry,monkeypatch):
    from hermes_cli import env_loader
    sealed=registry[1]
    monkeypatch.setattr(env_loader,'_SECRET_SOURCE_VALUES_BY_HOME',{str(sealed.resolve()):{'SYNTHETIC_TEST_KEY':'DO-NOT-RETURN'}})
    monkeypatch.setattr(env_loader,'_APPLIED_HOMES',{str(sealed.resolve())})
    with pytest.raises(c.ConfinementError):env_loader.get_secret_source_values(sealed)
    with pytest.raises(c.ConfinementError):env_loader.hydrate_profile_secret_sources(sealed)

def test_native_override_never_falls_back_after_identity_refusal(registry,monkeypatch,capsys):
    import sys
    from hermes_cli import main,profiles
    monkeypatch.setattr(sys,'argv',['hermes','-p','sealed','status'])
    monkeypatch.setattr(profiles,'resolve_profile_env',lambda name:(_ for _ in ()).throw(c.ConfinementError('refused identity')))
    with pytest.raises(c.ConfinementError): main._apply_profile_override()
    assert 'using default' not in capsys.readouterr().err

def test_shared_selection_is_shipped_in_public_runtime():
    assert 'hermes_cli/_profile_selection.py' in {rel for _,rel in c._runtime_sources()}

@pytest.mark.parametrize('selection',['explicit','equals','short','sticky-bom','environment','default'])
def test_all_native_selectors_reach_the_same_admission_gate(registry,monkeypatch,selection):
    from types import SimpleNamespace
    root,sealed,ordinary=registry;argv=['hermes','status'];expected=sealed
    if selection=='explicit':argv+=['--profile',' SEALED ']
    elif selection=='equals':argv+=['--profile=Sealed']
    elif selection=='short':argv+=['-p','sealed']
    elif selection=='sticky-bom':(root/'active_profile').write_text('\ufeffsealed',encoding='utf-8')
    elif selection=='environment':monkeypatch.setenv('HERMES_HOME',str(sealed))
    else:(root/c.MARKER).write_text('1');expected=root
    calls=[]
    monkeypatch.setattr(c,'run_bound',lambda home,command,*,timeout=None,stdio='capture',egress=None:calls.append((home,command)) or SimpleNamespace(returncode=0,stdout='',stderr=''))
    with pytest.raises(SystemExit) as exit_:c.early_dispatch(argv)
    assert exit_.value.code==0
    assert len(calls)==1 and calls[0][0]==expected
    assert calls[0][1]==['/runtime/venv/bin/python','-m','hermes_cli.main','status']

@pytest.mark.parametrize('env_value',['','  '])
def test_empty_environment_uses_the_native_default_not_cwd(registry,monkeypatch,env_value):
    from types import SimpleNamespace
    root=registry[0];(root/c.MARKER).write_text('1')
    monkeypatch.setenv('HERMES_HOME',env_value)
    calls=[];monkeypatch.setattr(c,'run_bound',lambda home,command,*,timeout=None,stdio='capture',egress=None:calls.append(home) or SimpleNamespace(returncode=0,stdout='',stderr=''))
    with pytest.raises(SystemExit):c.early_dispatch(['hermes','status'])
    assert calls==[root]

@pytest.mark.parametrize('entry',[c.MARKER,c.RECORD])
def test_unreadable_binding_metadata_never_downgrades_to_ordinary(registry,monkeypatch,entry):
    root,sealed,_=registry
    original=Path.lstat
    def denied(path,*a,**k):
        if path==root/entry:raise PermissionError('synthetic metadata denial')
        return original(path,*a,**k)
    monkeypatch.setattr(Path,'lstat',denied)
    with pytest.raises(c.ConfinementError):c.is_bound(root)

@pytest.mark.parametrize('kind',['missing','bad-json','wrong-root','same-namespace','bad-namespace','bad-device','extra-root-component'])
def test_kernel_identity_requires_matching_root_and_a_different_namespace(registry,monkeypatch,kind):
    import os
    root=registry[0];st=root.stat();ns=Path('/proc/self/ns/mnt').stat().st_ino
    receipt={'root_identity':[st.st_dev,st.st_ino],'host_mount_namespace':ns+1}
    if kind=='wrong-root':receipt['root_identity'][1]+=1
    elif kind=='same-namespace':receipt['host_mount_namespace']=ns
    elif kind=='bad-namespace':receipt['host_mount_namespace']='different'
    elif kind=='bad-device':receipt['root_identity'][0]=str(st.st_dev)
    elif kind=='extra-root-component':receipt['root_identity'].append(0)
    read=Path.read_text;stat=Path.stat
    def load(p,*a,**k):
        if str(p)!='/etc/hermes-confinement.json':return read(p,*a,**k)
        if kind=='missing':raise FileNotFoundError('synthetic missing receipt')
        if kind=='bad-json':return '{'
        return json.dumps(receipt)
    monkeypatch.setattr(Path,'read_text',load)
    monkeypatch.setattr(Path,'stat',lambda p,*a,**k:st if str(p)=='/work' else stat(p,*a,**k))
    monkeypatch.setenv('HERMES_CONFINED','1')
    assert c.inside_confinement() is False

def test_positive_kernel_identity_is_rechecked_not_cached(registry,monkeypatch):
    st=registry[0].stat();ns=Path('/proc/self/ns/mnt').stat().st_ino
    receipt={'root_identity':[st.st_dev,st.st_ino],'host_mount_namespace':ns+1}
    read=Path.read_text;stat=Path.stat
    monkeypatch.setattr(Path,'read_text',lambda p,*a,**k:json.dumps(receipt) if str(p)=='/etc/hermes-confinement.json' else read(p,*a,**k))
    monkeypatch.setattr(Path,'stat',lambda p,*a,**k:st if str(p)=='/work' else stat(p,*a,**k))
    own=Path('/work/.hermes/profiles/sealed')
    receipt.update(profile_name='sealed',profile_identity=[st.st_dev,st.st_ino])
    resolve=Path.resolve
    monkeypatch.setattr(Path,'stat',lambda p,*a,**k:st if str(p) in ('/work',str(own)) else stat(p,*a,**k))
    monkeypatch.setattr(Path,'resolve',lambda p,*a,**k:p if p==own else resolve(p,*a,**k))
    assert c.inside_confinement() is True
    receipt['root_identity'][1]+=1
    assert c.inside_confinement() is False

@pytest.mark.parametrize('entry,kind',[(c.MARKER,'symlink'),(c.RECORD,'symlink'),(c.RECORD,'fifo')])
def test_nonregular_admission_metadata_is_refused_before_content_read(tmp_path,monkeypatch,entry,kind):
    import os
    home=tmp_path/'profile';home.mkdir()
    (home/c.MARKER).write_text('1')
    (home/c.RECORD).write_text('{}')
    path=home/entry;path.unlink()
    if kind=='symlink':
        outside=tmp_path/'private';outside.write_text('PRIVATE-NOT-ADMISSION-METADATA')
        path.symlink_to(outside)
    else:os.mkfifo(path)
    read=Path.read_text
    def no_read(p,*a,**k):
        if p==home/c.RECORD:pytest.fail('nonregular admission metadata content read attempted')
        return read(p,*a,**k)
    monkeypatch.setattr(Path,'read_text',no_read)
    with pytest.raises(c.ConfinementError):
        with c.open_binding(home):pytest.fail('nonregular metadata admitted')
