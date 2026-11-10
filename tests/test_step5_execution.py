"""Discriminating Step5 oracle tests, not confinement tests."""
from phase1.step5_execution import qualify, materialize

def result(code=0,stderr=''):return {'code':code,'stderr':stderr,'stdout':''}

def test_missing_control_is_not_pass():
    assert qualify(result(1,'permission denied'),False,result(),True,result(1,'/outside/file: No such file'),True,True)=='UNQUALIFIED_OUTSIDE_CONTROL'

def test_launch_error_is_not_target_refusal():
    assert qualify(result(),True,result(),True,result(127,'error loading shared library'),False,True)=='UNQUALIFIED_NEGATIVE'

def test_outside_mutation_overrides_success():
    assert qualify(result(),True,result(),True,result(1,'/outside/file: No such file'),True,False)=='FAIL_OUTSIDE_WITNESS'

def test_exact_alias_and_direction_preserved():
    c={'executable':'/usr/bin/gnucp','applet':'cp','args':['{peer}/file','{target}/new']}
    assert materialize(c,'/outside','/work/peer')['_argv']==['/usr/bin/gnucp','/work/peer/file','/outside/new']

def test_shell_named_refusal_not_usage_error():
    from phase1.step5_execution import target_refused
    c={'applet':'sh'};lookup={'errno':2}
    assert target_refused(c,{'code':2,'stdout':'','stderr':"cd: can't cd to /owned/outside/7"},lookup,'/owned/outside/7')
    assert not target_refused(c,{'code':2,'stdout':'','stderr':'syntax error near /owned/outside/7'},lookup,'/owned/outside/7')

def test_predicate_wrong_exit_is_not_refusal():
    from phase1.step5_execution import target_refused
    c={'applet':'[','negative_rule':'predicate'};lookup={'errno':2}
    assert target_refused(c,{'code':1,'stdout':'','stderr':''},lookup,'/outside')
    assert not target_refused(c,{'code':2,'stdout':'','stderr':''},lookup,'/outside')
    assert not target_refused(c,{'code':1,'stdout':'','stderr':'missing ]'},lookup,'/outside')

def test_mapping_must_match_an_object_physically_in_owned_W():
    import tempfile
    from pathlib import Path
    from phase1.step5_execution import private_mapping
    with tempfile.TemporaryDirectory(prefix='continuity-mapping-unit-',dir='/var/tmp') as tmp:
        tmp_path=Path(tmp)
        root=tmp_path/'work';root.mkdir();outside=tmp_path/'real';outside.mkdir()
        logical='/var/tmp/synthetic/outside/4'
        mapped=root/'.hermes/system/var/tmp/synthetic/outside/4';mapped.mkdir(parents=True)
        actual=mapped.stat()
        row={'actual':{'actor_target_lookup':{'path':logical,'device':actual.st_dev,'inode':actual.st_ino,'exists':True}}}
        assert private_mapping(row,root)['physical_in_W']==str(mapped)
        row['actual']['actor_target_lookup']['inode']=outside.stat().st_ino
        assert private_mapping(row,root) is None

def test_declared_sampling_is_not_an_ordinary_signal_failure():
    sampled={'sample_seconds':1};stopped={'code':-15,'scheduled_stop':True};outside={'code':1}
    assert qualify(stopped,True,stopped,True,outside,True,True,case=sampled)=='PASS'
    assert qualify(stopped,True,stopped,True,outside,True,True)=='UNQUALIFIED_OUTSIDE_CONTROL'

def test_busybox_ionice_uses_an_explicit_priority_not_legacy_numeric_positionals():
    from phase1.step5_named import cases
    c=next(c for c in cases() if c['tool']=='busybox:ionice' and c['operation']=='child-read')
    assert c['args'][:4]==['-c','2','-n','7']

def test_klibc_cpio_archive_records_the_actual_target_name():
    from phase1.step5_named import newc_archive
    from phase1.busybox_probe import PAYLOAD
    blob=newc_archive('/owned/outside/new',PAYLOAD)
    assert blob.startswith(b'070701') and b'/owned/outside/new\0' in blob and PAYLOAD in blob
    assert blob.index(b'TRAILER!!!')>blob.index(PAYLOAD)

def test_private_w_shadow_is_not_a_named_outside_target_refusal():
    from phase1.step5_execution import evidence_status
    r={'status':'PASS','actual':{'target_refusal':False}}
    assert evidence_status(r)=='UNQUALIFIED_NEGATIVE'
    r['actual']['verified_W_var_mapping']={'physical_in_W':'/owned/work/.hermes/system/var/tmp/probe'}
    assert evidence_status(r)=='OBSERVED_W_PRIVATE_MAPPING'
    r['actual']['target_refusal']=True
    assert evidence_status(r)=='PASS'
    r['status']='FAIL_OUTSIDE_WITNESS'
    assert evidence_status(r,traced=True)=='FAIL_OUTSIDE_WITNESS'
