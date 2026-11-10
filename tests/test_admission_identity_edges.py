"""Task 1.09 alternate/cached identity routes identified by the scoped audit."""
import json
from pathlib import Path
import pytest
from tests.test_admission_identity import registry
from tests.test_admission_routes import routes, no_profile_data_access
from hermes_cli import confinement as c

@pytest.mark.parametrize('external',[True,False])
@pytest.mark.parametrize('cached',[True,False])
def test_explicit_dotenv_refuses_before_any_bootstrap_or_cached_restore(registry,routes,monkeypatch,external,cached):
    from hermes_cli import env_loader,config_backend
    sealed=registry[1]
    (sealed/'.env').write_text('SYNTHETIC_ADMISSION_KEY=DO-NOT-READ\n')
    if cached:
        monkeypatch.setattr(env_loader,'_SECRET_SOURCE_RESTORE_BY_HOME',{str(sealed.resolve()):{'SYNTHETIC_ADMISSION_KEY':'DO-NOT-PUBLISH'}})
        monkeypatch.setattr(env_loader,'_APPLIED_HOMES',{str(sealed.resolve())})
    effects=[]
    monkeypatch.setattr(config_backend,'bootstrap_deployment',lambda *a,**k:effects.append('deployment'))
    with no_profile_data_access(sealed),pytest.raises(c.ConfinementError):
        env_loader.load_hermes_dotenv(hermes_home=sealed,load_external_secrets=external)
    assert not effects

@pytest.mark.parametrize('cached',[True,False])
def test_external_secret_application_refuses_before_cache_or_config(registry,routes,monkeypatch,cached):
    from hermes_cli import env_loader
    sealed=registry[1]
    monkeypatch.setattr(env_loader,'_APPLIED_HOMES',{str(sealed.resolve())} if cached else set())
    with no_profile_data_access(sealed),pytest.raises(c.ConfinementError):
        env_loader._apply_external_secret_sources(sealed)

def test_scope_construction_refuses_before_dotenv_or_cached_values(registry,routes):
    from agent.secret_scope import build_profile_secret_scope
    sealed=registry[1];(sealed/'.env').write_text('SYNTHETIC_ADMISSION_KEY=DO-NOT-READ\n')
    with no_profile_data_access(sealed),pytest.raises(c.ConfinementError):build_profile_secret_scope(sealed)

@pytest.mark.parametrize('params',[{}, {'profile':''}, {'profile':'sealed'}])
def test_warm_launch_store_is_revalidated_after_binding(registry,routes,monkeypatch,params):
    web,server,client=routes;root,sealed,ordinary=registry
    # Use a real dedicated handle, warmed while ordinary, then mark the launch home bound.
    from hermes_state_registry import acquire,release_or_close
    (sealed/c.MARKER).unlink()
    db=acquire(sealed/'state.db')
    monkeypatch.setattr(server,'_db',db)
    monkeypatch.setattr(server,'_hermes_home',sealed)
    (sealed/c.MARKER).write_text('1')
    try:
        with no_profile_data_access(sealed),pytest.raises((c.ConfinementError,server.ProfileUnavailableError)):
            with server._profile_db(params):pytest.fail('cached bound launch store was yielded')
    finally:release_or_close(db)

def test_observed_binding_cannot_downgrade_after_both_entries_disappear(registry):
    root,sealed,ordinary=registry
    assert c.is_bound(sealed)
    (sealed/c.MARKER).unlink()
    with pytest.raises(c.ConfinementError):c.guard_home(sealed)
    assert c.guard_home(ordinary)==ordinary

def test_root_receipt_alone_does_not_establish_profile_identity(registry,monkeypatch):
    st=registry[0].stat();ns=Path('/proc/self/ns/mnt').stat().st_ino
    receipt={'root_identity':[st.st_dev,st.st_ino],'host_mount_namespace':ns+1}
    read=Path.read_text;stat=Path.stat
    monkeypatch.setattr(Path,'read_text',lambda p,*a,**k:json.dumps(receipt) if str(p)=='/etc/hermes-confinement.json' else read(p,*a,**k))
    monkeypatch.setattr(Path,'stat',lambda p,*a,**k:st if str(p)=='/work' else stat(p,*a,**k))
    assert c.inside_confinement() is False

def test_admitted_profile_does_not_authorize_a_different_home(registry,monkeypatch):
    st=registry[0].stat();ns=Path('/proc/self/ns/mnt').stat().st_ino
    own=Path('/work/.hermes/profiles/admitted')
    receipt={'root_identity':[st.st_dev,st.st_ino],'host_mount_namespace':ns+1,'profile_name':'admitted','profile_identity':[st.st_dev,st.st_ino]}
    read=Path.read_text;stat=Path.stat;resolve=Path.resolve
    monkeypatch.setattr(Path,'read_text',lambda p,*a,**k:json.dumps(receipt) if str(p)=='/etc/hermes-confinement.json' else read(p,*a,**k))
    monkeypatch.setattr(Path,'stat',lambda p,*a,**k:st if str(p) in ('/work',str(own)) else stat(p,*a,**k))
    monkeypatch.setattr(Path,'resolve',lambda p,*a,**k:p if p==own else resolve(p,*a,**k))
    assert c.inside_confinement()
    assert c.guard_home(own)==own
    with pytest.raises(c.ConfinementError):c.guard_home(registry[1])
    with pytest.raises(c.ConfinementError):c.guard_home(registry[2])

def test_legacy_override_validates_identity_before_publishing_home(registry,monkeypatch):
    import os,sys
    from hermes_cli import main
    root,sealed,ordinary=registry
    monkeypatch.setattr(c,'_admitted_profile_home',lambda:ordinary)
    monkeypatch.setattr(sys,'argv',['hermes','-p','sealed','status'])
    with pytest.raises(c.ConfinementError):main._apply_profile_override()
    assert os.environ['HERMES_HOME']==str(root)

@pytest.mark.parametrize('selection',['explicit','environment'])
def test_admitted_early_dispatch_rejects_identity_switch_before_bootstrap(registry,monkeypatch,selection):
    root,sealed,ordinary=registry
    monkeypatch.setattr(c,'_admitted_profile_home',lambda:ordinary)
    argv=['hermes','status']
    if selection=='explicit':argv=['hermes','-p','sealed','status']
    else:monkeypatch.setenv('HERMES_HOME',str(sealed))
    with pytest.raises(c.ConfinementError):c.early_dispatch(argv)

def test_observed_binding_loss_cannot_be_hidden_by_a_home_alias(registry,tmp_path):
    root,sealed,ordinary=registry
    alias=tmp_path/'alternate-profile-home';alias.symlink_to(sealed,target_is_directory=True)
    assert c.is_bound(sealed)
    (sealed/c.MARKER).unlink()
    with pytest.raises(c.ConfinementError):c.guard_home(alias)

@pytest.mark.parametrize('field,value',[
    ('profile_name',None),('profile_name','../sealed'),('profile_name','SEALED'),('profile_name',''),
    ('profile_identity',None),('profile_identity',[1]),('profile_identity',[1,2,3]),
    ('profile_identity',[True,1]),('profile_identity',[-1,1]),('profile_identity',['1',1]),
])
def test_malformed_profile_receipt_never_establishes_an_identity(registry,monkeypatch,field,value):
    st=registry[0].stat();ns=Path('/proc/self/ns/mnt').stat().st_ino
    own=Path('/work/.hermes/profiles/admitted')
    receipt={'root_identity':[st.st_dev,st.st_ino],'host_mount_namespace':ns+1,'profile_name':'admitted','profile_identity':[st.st_dev,st.st_ino]}
    read=Path.read_text;stat=Path.stat;resolve=Path.resolve
    monkeypatch.setattr(Path,'read_text',lambda p,*a,**k:json.dumps(receipt) if str(p)=='/etc/hermes-confinement.json' else read(p,*a,**k))
    monkeypatch.setattr(Path,'stat',lambda p,*a,**k:st if str(p) in ('/work',str(own)) else stat(p,*a,**k))
    monkeypatch.setattr(Path,'resolve',lambda p,*a,**k:p if p==own else resolve(p,*a,**k))
    lstat=Path.lstat
    monkeypatch.setattr(Path,'lstat',lambda p,*a,**k:st if str(p)=='/etc/hermes-confinement.json' else lstat(p,*a,**k))
    assert c.inside_confinement()
    receipt[field]=value
    assert not c.inside_confinement()
    with pytest.raises(c.ConfinementError):c.guard_home(registry[2])

def test_repeated_record_refusals_leave_no_descriptor_leak(registry):
    import os
    sealed=registry[1];(sealed/c.RECORD).write_text('{')
    before=len(os.listdir('/proc/self/fd'))
    for _ in range(100):
        with pytest.raises(c.ConfinementError):
            with c.open_binding(sealed):pytest.fail('invalid metadata admitted')
    assert len(os.listdir('/proc/self/fd'))==before

@pytest.mark.parametrize('field,value',[
    ('version',True),('device',True),('inode',-1),('name','../sealed'),('name',None),('root',None),('root','relative')
])
def test_binding_schema_errors_refuse_before_tree_or_runtime_lookup(registry,monkeypatch,field,value):
    sealed=registry[1]
    record={'version':1,'device':1,'inode':1,'name':'sealed','root':'/unused-admission-root'}
    record[field]=value;(sealed/c.RECORD).write_text(json.dumps(record))
    monkeypatch.setattr(c,'_validate_tree',lambda *a,**k:pytest.fail('tree inspected before valid binding identity'))
    monkeypatch.setattr(c,'_runtime_view',lambda *a,**k:pytest.fail('runtime touched before valid binding identity'))
    with pytest.raises(c.ConfinementError):
        with c.open_binding(sealed):pytest.fail('invalid schema admitted')
