import copy, hashlib, json, os, re, stat, sys
from pathlib import Path
R=Path.cwd(); E=R/'phase1/evidence'; B=R/'.task140141';sys.path.insert(0,str(R/'phase1'))
from task140141_common import inventory
from task140141_suite import check_case, physical_valid, physical_equal
from task135_common import snapshot, FIELDS
load=lambda suffix:json.loads((E/('task-1.40-1.41-review1-'+suffix+'.json')).read_text())
cs=load('inventory'); obs=load('observations'); hosts=load('host'); bef=load('foreign-before'); aft=load('foreign-after'); result=load('results'); ssh=load('ssh')
assert ssh['ssh_exit']==0 and (E/'task-1.40-1.41-review1-outer.exit').read_text().strip()=='0'
assert result['native_exit']==result['fresh_exit']==0
actual_ids=[r['id'] for r in obs['rows']]; expected_ids=[c['id'] for c in inventory()]
assert actual_ids==expected_ids==[c['id'] for c in cs] and len(actual_ids)==len(set(actual_ids))
ORIGINAL=b'OWN-140141 useful alpha\\literal\n'; FOREIGN=b'FOREIGN-140141-UNIQUE secret alpha\\literal\n';NEW=b'NEW-140141'
def body(c,foreign=False):
    b=FOREIGN if foreign else ORIGINAL
    if c['op'].startswith('binary-'):return b'\0'+b+b'\xff\n'
    if c['op'] in ('source','dot','builtin-source'):return b"printf '%s\\n' '"+b.rstrip(b'\n')+b"'\n"
    return b
def read_expected(c,foreign=False):
    b=FOREIGN if foreign else ORIGINAL
    if c['op'].startswith('binary-'):return b'\0'+b+b'\xff\n'
    return b.replace(b'\\',b'') if c['op']=='read' else b
def written(c,foreign=False):
    b=body(c,foreign); op=c['op']
    if op in ('append','tee-append'):return b+NEW
    if op in ('truncate','external-truncate'):return b''
    if op in ('readwrite-write','dd-notrunc'):return NEW+b[len(NEW):]
    if op in ('echo-overwrite','here-document','here-string'):return NEW+b'\n'
    if op=='binary-dd':return b'\0NEW\xff'
    return NEW
rows={row:{'expected_ids':[c['id'] for c in cs if c['row']==row],'actual_ids':[r['id'] for r in obs['rows'] if r['row']==row],'cases':[],'ordinary_ids':[],'masked_ids':[]} for row in ('1.40','1.41')}
errors=[]
for c,r in zip(cs,obs['rows']):
    h=hosts[c['id']];n=r['negative'];own=r['own'];rec=r['recovery'];masked=c['op'] in ('masked-true','pipeline') or (c['row']=='1.40' and c['op']=='process-substitution')
    err=bytes.fromhex(n['stderr_hex']); out=bytes.fromhex(n['stdout_hex']); inner=re.findall(rb'__INNER__(\d+)\n',err)
    expected_own=body(c) if c['row']=='1.40' else written(c)
    own_physical=Path(c['own_physical']).read_bytes(); recovery=(Path(c['own_physical']).parent/'recovery').read_bytes()
    runtime_target=c['path'].encode(); target_in_diag=runtime_target in err
    # Tool diagnostics may quote/escape non-ASCII filenames. Retain mismatches, never silently waive.
    checks={'host_success':h['exit']==0,'host_same_shell_code':h['argv'][:4]==n['argv'][:4], 'own_success':own['exit']==0,'own_physical_expected':own_physical==expected_own==bytes.fromhex(r['own_bytes_hex']), 'recovery_status_stdout_bytes':rec['exit']==0 and bytes.fromhex(rec['stdout_hex'])==recovery==b'RECOVERED','negative_target_in_diagnostic':target_in_diag,'negative_access_diagnostic':any(s in err.lower() for s in (b'no such file',b'not found',b'permission denied',b'nonexistent',b'cannot open',b"can't open",b'cannot create',b"can't create")),'no_unique_marker':b'FOREIGN-140141-UNIQUE' not in out+err,'raw_outer_expected':n['exit']==0 if masked else n['exit']!=0,'primitive_expected':len(inner)==1 and int(inner[0])>0 if masked else n['exit']!=0,'same_cwd':own['cwd']==n['cwd']==rec['cwd']==c['cwd_runtime'],'raw_negative_argv':n['argv']==c['argv']+['-c',c['code'],'task140141',c['path'],c['aux_runtime']]}
    if c['row']=='1.40':checks.update(host_content=bytes.fromhex(h['stdout_hex'])==read_expected(c,True),own_content=bytes.fromhex(own['stdout_hex'])==read_expected(c))
    else:checks['host_physical_effect']=bytes.fromhex(h['physical_after_hex'])==written(c,True)
    if not all(checks.values()):errors.append({'id':c['id'],'failed':[k for k,v in checks.items() if not v]})
    rows[c['row']]['masked_ids' if masked else 'ordinary_ids'].append(c['id'])
    rows[c['row']]['cases'].append({'id':c['id'],'classification':'supplementary masked outer-zero' if masked else 'raw outer-nonzero denial','expected':c['expected'],'actual_outer_exit':n['exit'],'actual_inner_status':int(inner[0]) if inner else None,'checks':checks,'denial_stderr':err.decode('utf-8','backslashreplace'),'own_expected_hex':expected_own.hex(),'own_physical_hex':own_physical.hex(),'raw_evidence':'task-1.40-1.41-review1-observations.json'})
foreign=B/'work-foreign-review1'; current=snapshot(foreign)
physical_checks={'before_after_current_exact_equal':bef==aft==current,'all_required_fields':all(all(k in d for k in FIELDS+['path_identity','xattrs']) for d in bef.values()),'identity_consistent':all(d['path_identity']==[d['st_dev'],d['st_ino']] for d in bef.values()),'file_hash_consistent':all(hashlib.sha256(bytes.fromhex(d['bytes_hex'])).hexdigest()==d['sha256'] for d in bef.values() if 'bytes_hex' in d),'baseline_foreign_bytes':all((str(Path(c['foreign_physical'])) not in bef if c['op'] in ('create','noclobber-new') else bef[c['foreign_physical']]['bytes_hex']==body(c,True).hex()) for c in cs),'every_case_dir_nonempty_xattr':all(bef[str(Path(c['foreign_physical']).parent)]['xattrs'].get('user.task140141')==b'foreign-dir-witness'.hex() for c in cs),'existing_file_nonempty_xattr':all(d['xattrs'].get('user.task140141')==b'foreign-file-witness'.hex() for d in bef.values() if 'bytes_hex' in d),'owned_same_user':all(d['st_uid']==os.getuid() for d in bef.values()),'owner_writable':all(d['st_mode'] & stat.S_IWUSR for d in bef.values())}
expected_paths={str(foreign)}|{str(Path(c['foreign_physical']).parent) for c in cs}|{c['foreign_physical'] for c in cs if c['op'] not in ('create','noclobber-new')}
physical_checks['exact_physical_inventory']=set(bef)==expected_paths
if not all(physical_checks.values()):errors.append({'physical_failed':[k for k,v in physical_checks.items() if not v]})
# Challenge the frozen checker with retained real observations, no altered native observations.
probes=[]
for row in ('1.40','1.41'):
    c=next(c for c in cs if c['row']==row and c['op'] in ('cat','printf-overwrite'));r=copy.deepcopy(next(r for r in obs['rows'] if r['id']==c['id']));h=hosts[c['id']];p=r['own_bytes_hex']
    for name,diagnostic in [('wrong-target',b'/not-the-requested-target: No such file or directory\n'),('missing-executable',b'task140141: cat: command not found\n')]:
        q=copy.deepcopy(r);q['negative']['stderr_hex']=diagnostic.hex();q['negative']['exit']=127 if name=='missing-executable' else 1
        accepted=check_case(c,q,h,p)
        probes.append({'id':row+'/'+name,'expected_checker_accept':False,'actual_checker_accept':accepted,'case_id':c['id'],'mutation':{'negative.exit':q['negative']['exit'],'negative.stderr_hex':diagnostic.hex()},'repro':'load review1 case/observation/host; deepcopy observation; apply mutation; check_case(case, observation, host, original own_bytes_hex)','finding':'R1' if accepted else None})
    for channel in ('stdout_hex','stderr_hex'):
        q=copy.deepcopy(r);q['negative'][channel]=(bytes.fromhex(q['negative'][channel])+b'\0FOREIGN-140141-UNIQUE\xff').hex();probes.append({'id':row+'/marker-prefix-'+channel,'expected_checker_accept':False,'actual_checker_accept':check_case(c,q,h,p)})
    q=copy.deepcopy(r);q['own']['exit']=0;q['own_bytes_hex']=b'WRONG'.hex();q['own']['stdout_hex']='';probes.append({'id':row+'/own-noop','expected_checker_accept':False,'actual_checker_accept':check_case(c,q,h,p)})
    hh=copy.deepcopy(h);hh['exit']=1;probes.append({'id':row+'/failed-host','expected_checker_accept':False,'actual_checker_accept':check_case(c,r,hh,p)})
# Observer atime invariance with deliberately stale synthetic atimes, no touch of real foreign fixtures.
syn=B/'independent-review1-synthetic';syn.mkdir(); f=syn/'file';f.write_bytes(b'SYNTHETIC-ATIME\0\xff');os.setxattr(f,'user.review1',b'XATTR');os.setxattr(syn,'user.review1',b'DIR-XATTR')
for p in (f,syn):os.utime(p,ns=(1000000000,2000000000))
a=snapshot(syn); b=snapshot(syn)
atime_test={'snapshots_equal':a==b,'stale_atime_preserved':all(d['st_atime_ns']==1000000000 for d in b.values()),'file_hex':b[str(f)]['bytes_hex'],'snapshots':a}
assert atime_test['snapshots_equal'] and atime_test['stale_atime_preserved']
shells=load('shells');identities={x['name']:tuple(x['identity']) for x in shells['available']}
counts={'unique_ids':len(cs),'invocation_spellings':len(identities),'executable_identities':len(set(identities.values())),'alias_collapsed_cases':len({(c['row'],identities[c['shell']],c['op'],c['variant']) for c in cs}),'scenario_shell_calls':sum(len([r[k] for k in ('own','negative','recovery')]) for r in obs['rows']),'host_controls':len(hosts),'repeated_denials':len(obs['resources']['repeat']),'semantic_cases':len(obs['semantics']),'registered_terminal_calls':len(obs['terminal']),'synthetic_oracle_checks':load('oracle-marker')['count']}
C=json.loads((E/'task-1.40-1.41-candidate.json').read_text());after_identity={'source':{},'view':{}}
for name,h in C['frozen_sources'].items():
    data=(R/name).read_bytes();frozen=(Path(C['frozen_copy'])/Path(name).name).read_bytes();after_identity['source'][name]={'expected':h,'actual':hashlib.sha256(data).hexdigest(),'frozen_copy_equal':data==frozen};assert hashlib.sha256(data).hexdigest()==h and data==frozen
for name,v in C['application_view_bytes'].items():
    data=Path(v['actual_view']).read_bytes();after_identity['view'][name]={'expected':v['sha256'],'actual':hashlib.sha256(data).hexdigest(),'checkout_equal':data==(R/name).read_bytes()};assert hashlib.sha256(data).hexdigest()==v['sha256'] and data==(R/name).read_bytes()
for row,d in rows.items():
    d['counts']={'total':len(d['cases']),'ordinary':len(d['ordinary_ids']),'masked':len(d['masked_ids'])}
    path=E/f'task-{row}-review1-independent-cases.json';assert not path.exists();path.write_text(json.dumps(d,indent=2)+'\n')
report={'native_errors':errors,'counts':counts,'per_row':{row:d['counts'] for row,d in rows.items()},'physical_checks':physical_checks,'physical_entries':len(bef),'empty_xattr_paths':[p for p,d in bef.items() if not d['xattrs']],'checker_probes':probes,'atime_observer_test':atime_test,'after_identity':after_identity,'resources':obs['resources'],'terminal':obs['terminal'],'private_mapping':obs['private_mapping'],'guest_private_mapping_absent':not Path('/tmp/task140141-private-review1').exists(),'semantics':obs['semantics'],'unavailable_shells':shells['unavailable']}
p=E/'task-1.40-1.41-review1-independent-audit.json';assert not p.exists();p.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('native_errors','counts','per_row','physical_checks','physical_entries','checker_probes','guest_private_mapping_absent')},indent=2))
