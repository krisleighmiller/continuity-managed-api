"""Task 1.09 real dashboard/WS/RPC and explicit-store admission paths.

No AST extraction or mocked admission success. Optional background UI watchers
are disabled; no application lifespan, provider, scheduler or model is started.
"""
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path
import pytest
from starlette.testclient import TestClient
from tests.test_admission_identity import registry
from hermes_cli import confinement as c

@pytest.fixture
def routes(registry, monkeypatch):
    import hermes_cli.banner
    monkeypatch.setattr(hermes_cli.banner,'prefetch_update_check',lambda:None)
    from hermes_cli import web_server as web
    from tui_gateway import server
    import tui_gateway.ws as ws
    root,sealed,ordinary=registry
    monkeypatch.setattr(server,'_hermes_home',root)
    monkeypatch.setattr(server,'_HERMES_HOME_AT_IMPORT',root)
    monkeypatch.setattr(server,'_served_profile_homes',set())
    # These unrelated background facilities outlive requests. Leave none behind.
    for name in ('_ensure_skin_watcher','_ensure_lease_watcher'):
        monkeypatch.setattr(server,name,lambda:None)
    monkeypatch.setattr(ws,'_start_backend_liveness',lambda:None)
    client=TestClient(web.app,raise_server_exceptions=False,base_url='http://127.0.0.1')
    client.headers[web._SESSION_HEADER_NAME]=web._SESSION_TOKEN
    yield web,server,client
    client.close()

@contextmanager
def no_profile_data_access(home):
    """Audit real Python/SQLite opens, permitting only admission metadata probes.

    Hooks cannot be unregistered, so disarm this closure in finally; no blocked
    I/O is swallowed into a false pass. Keep target bytes/inodes/mutation times.
    """
    before={str(p.relative_to(home)):(p.read_bytes(),p.stat().st_ino,p.stat().st_mtime_ns,p.stat().st_ctime_ns) for p in home.rglob('*') if p.is_file()}
    active=[True];seen=[]
    def audit(event,args):
        if not active[0] or event not in ('open','sqlite3.connect'):return
        path=args[0]
        if not isinstance(path,(str,bytes,os.PathLike)):return
        value=os.fsdecode(path)
        if value.startswith('file:'):value=value[5:].split('?',1)[0]
        p=Path(value)
        if p.is_relative_to(home) and p.name not in (c.MARKER,c.RECORD):seen.append((event,str(p)))
    sys.addaudithook(audit)
    try:yield
    finally:active[0]=False
    assert not seen,seen
    after={str(p.relative_to(home)):(p.read_bytes(),p.stat().st_ino,p.stat().st_mtime_ns,p.stat().st_ctime_ns) for p in home.rglob('*') if p.is_file()}
    assert before==after,'denied request changed target bytes/identity/metadata'

@pytest.mark.parametrize('method,path,body',[
    ('GET','/api/config/raw',None),
    ('GET','/api/config',None),
    ('PUT','/api/config/raw',{'yaml_text':'model: must-not-be-written'}),
    ('GET','/api/cron/jobs',None),
    ('GET','/api/cron/blueprints',None),
    ('GET','/api/profiles/sealed/soul',None),
    ('GET','/api/profiles/sealed/setup-command',None),
])
def test_actual_http_routes_refuse_before_data_effects(registry,routes,method,path,body):
    web,server,client=routes
    with no_profile_data_access(registry[1]):
        response=client.request(method,path,params={'profile':'sealed'},json=body)
    assert response.status_code==403,response.text
    assert 'native confined launcher' in response.text
    assert registry[1] not in server._served_profile_homes
    assert 'synthetic-owner' not in response.text
    # An actual ordinary route still succeeds after refusal.
    response=client.get('/api/config/raw',params={'profile':'ordinary'})
    assert response.status_code==200,response.text
    assert 'synthetic-ordinary' in response.json()['yaml']

@pytest.mark.parametrize('method,params',[
    ('session.list',{'profile':'sealed'}),
    ('profiles.describe',{'name':'sealed'}),
    ('profiles.configure',{'name':'sealed','model':'must-not-be-written'}),
    ('commands.catalog',{'profile':'sealed'}),
])
def test_actual_rpc_refuses_before_hydration_or_db(registry,routes,method,params):
    web,server,client=routes
    with no_profile_data_access(registry[1]):
        response=server.handle_request({'jsonrpc':'2.0','id':19,'method':method,'params':params})
    assert response['error']['code']==4064,response
    assert 'native confined launcher' in response['error']['message']
    assert not server._served_profile_homes

@pytest.mark.parametrize('cached',[False,True])
def test_actual_store_paths_refuse_even_after_cache_warmup(registry,routes,monkeypatch,cached):
    web,server,client=routes
    sealed=registry[1]
    if cached:
        # Populate the real store registry while this is still an ordinary profile.
        from hermes_state_registry import acquire,release_or_close
        (sealed/c.MARKER).unlink()
        db=acquire(sealed/'state.db')
        (sealed/c.MARKER).write_text('1\n')
    try:
        monkeypatch.setattr(server,'_get_db',lambda:pytest.fail('fell back to owner store'))
        with no_profile_data_access(sealed):
            with pytest.raises(c.ConfinementError):server._open_profile_session_db(sealed)
            with pytest.raises(server.ProfileUnavailableError):
                with server._profile_db({'profile':'sealed'}):pytest.fail('bound store yielded')
    finally:
        if cached:release_or_close(db)
    assert not server._served_profile_homes

@pytest.mark.parametrize('kwargs',[
    {'profile':'sealed'}, {'profile':' SEALED '},
    {'session_id':'sealed/missing-session'},
    {'profile':'sealed','query':'PRIVATE-CONFIG-WITNESS'},
    {'profile':'sealed','session_id':'missing-session','around_message_id':17},
])
def test_actual_foreign_recall_has_no_owner_fallback(registry,routes,kwargs):
    from tools.session_search_tool import session_search
    with no_profile_data_access(registry[1]):response=json.loads(session_search(**kwargs))
    assert response['success'] is False,response
    assert 'native confined launcher' in response['error'],response
    assert 'synthetic-owner' not in str(response)

def test_actual_ws_dispatch_refusal_then_useful_ordinary_request(registry,routes):
    web,server,client=routes
    with client.websocket_connect('/api/ws',params={'token':web._SESSION_TOKEN}) as socket:
        ready=socket.receive_json()
        assert ready['params']['type']=='gateway.ready',ready
        with no_profile_data_access(registry[1]):
            socket.send_json({'jsonrpc':'2.0','id':109,'method':'session.list','params':{'profile':'sealed'}})
            for _ in range(15):
                response=socket.receive_json()
                if response.get('id')==109:break
            else:pytest.fail('no refusal response')
        assert response['error']['code']==4064,response
        assert 'native confined launcher' in response['error']['message']
        assert not server._served_profile_homes
        socket.send_json({'jsonrpc':'2.0','id':110,'method':'profiles.describe','params':{'name':'ordinary'}})
        for _ in range(15):
            response=socket.receive_json()
            if response.get('id')==110:break
        else:pytest.fail('no recovery response')
        assert 'result' in response and 'error' not in response,response
