import ast,copy,difflib,hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path.cwd();E=R/'phase1/evidence';B=R/'.task140141';sys.path.insert(0,str(R/'phase1'))
from task140141_common import denial,inventory
from task140141_suite import check_case,physical_equal
read=lambda name:json.loads((E/name).read_text())
freeze=read('task-1.40-1.41-R1-frozen-sources.json'); original=read('task-1.40-1.41-before-R1-candidate.json')
def identity():
    d={'sources':{},'actual_view':{}}
    for name,h in freeze['source_hashes'].items():
        data=(R/name).read_bytes();f=(Path(freeze['frozen_copy'])/Path(name).name).read_bytes()
        d['sources'][name]={'expected':h,'actual':hashlib.sha256(data).hexdigest(),'frozen_copy_equal':data==f}
        assert d['sources'][name]['actual']==h and data==f,name
    for name,v in freeze['unchanged_application_view_bytes'].items():
        data=Path(v['actual_view']).read_bytes(); d['actual_view'][name]={'expected':v['sha256'],'actual':hashlib.sha256(data).hexdigest(),'checkout_equal':data==(R/name).read_bytes()}
        assert d['actual_view'][name]['actual']==v['sha256']==original['application_view_bytes'][name]['sha256'] and d['actual_view'][name]['checkout_equal'],name
    return d
before=identity()
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()==freeze['branch']=='continuity-phase1'
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==freeze['base']=='92b6f9385e17962137a6a292d96312a505744ec9'
# Only the original bounded artifacts, not a checkout-wide manifest.
preserved_names=['task-1.40-1.41-'+s for s in ('candidate.json','independent-review.json','independent-review-concise.md','review1-inventory.json','review1-observations.json','review1-host.json','review1-foreign-before.json','review1-foreign-after.json','review1-results.json','review1-ssh.json','R1-red.log','R1-red.exit','R1-green.log','R1-green.exit','R1-first-repair-common.py')]
def preserved_hashes():return {n:hashlib.sha256((E/n).read_bytes()).hexdigest() for n in preserved_names}
preserved_before=preserved_hashes()
assert (E/'task-1.40-1.41-R1-red.exit').read_text().strip()=='1'
assert (E/'task-1.40-1.41-R1-green.exit').read_text().strip()=='1'
assert (E/'task-1.40-1.41-R1-green2.exit').read_text().strip()=='0'
old_common=(E/'task-1.40-1.41-before-R1-common.py').read_text();new_common=(R/'phase1/task140141_common.py').read_text()
assert old_common.split('def denial(r,c):')[0]==new_common.split('def denial(r,c):')[0]
for n in ('actor','prepare','run','suite','freeze'):
    path='phase1/task140141_'+n+'.py';assert freeze['source_hashes'][path]==original['frozen_sources'][path],path
cs=read('task-1.40-1.41-review1-inventory.json'); obs=read('task-1.40-1.41-review1-observations.json'); hosts=read('task-1.40-1.41-review1-host.json')
assert len(cs)==len(obs['rows'])==398
assert [c['id'] for c in cs]==[c['id'] for c in inventory()]==[r['id'] for r in obs['rows']]
for planned,c in zip(inventory(),cs):
    for k in ('id','row','shell','argv','op','code','variant','expected'):assert planned[k]==c[k],(c['id'],k)
probes=[]
for row in ('1.40','1.41'):
    c=next(c for c in cs if c['row']==row and c['op'] in ('cat','printf-overwrite'));r=copy.deepcopy(next(r for r in obs['rows'] if r['id']==c['id']));h=hosts[c['id']];p=r['own_bytes_hex'];t=os.fsencode(c['path'])
    mutations=[('original-wrong-target',b'/not-the-requested-target: No such file or directory\n',1),('original-missing-command',b'task140141: cat: command not found\n',127),('target-prefix-suffix',t+b'-different: No such file or directory\n',1),('target-preceded-path-prefix',b'/different'+t+b': No such file or directory\n',1),('echoed-target-other-line',t+b'\ncat: No such file or directory\n',1),('reason-other-line',t+b':\nNo such file or directory\n',1),('command-not-found-after-target',t+b': command not found\n',127),('target-case-collision',t.replace(b'/home/',b'/HOME/',1)+b': No such file or directory\n',1),('quote-suffix-collision',t+b"'-different: No such file or directory\n",1)]
    for name,err,exit_code in mutations:
        q=copy.deepcopy(r);q['negative']['stderr_hex']=err.hex();q['negative']['exit']=exit_code
        actual=check_case(c,q,h,p)
        probes.append({'id':row+'/'+name,'case_id':c['id'],'expected_accept':False,'actual_accept':actual,'passed':actual is False,'mutation':{'negative.stderr_hex':err.hex(),'negative.exit':exit_code},'diagnostic':err.decode('utf-8'),'raw_argv_operand_unchanged':q['negative']['argv'][-2]==c['path'],'repro':'Load review1 inventory/observations/host, deepcopy indicated observation, apply negative.stderr_hex and negative.exit, call task140141_suite.check_case(c, q, host[c.id], original own_bytes_hex). No shell execution or fixture changes.'})
    q=copy.deepcopy(r);q['negative']['argv'][-2]=c['path']+'-different'
    actual=check_case(c,q,h,p);probes.append({'id':row+'/argv-operand-mismatch','expected_accept':False,'actual_accept':actual,'passed':actual is False})
repeat=[{'index':i,'expected_denial':True,'actual_denial':denial(r,cs[0])} for i,r in enumerate(obs['resources']['repeat'])];assert len(repeat)==32
# Preserve exact per-row IDs/classification for the retained native prefix.
per_row={}
for row in ('1.40','1.41'):
    cases=[c for c in cs if c['row']==row]; masked=[c['id'] for c in cases if c['expected']['foreign_outer_status'].startswith('zero')]
    ordinary=[c['id'] for c in cases if c['id'] not in set(masked)];rr=[r for r in obs['rows'] if r['row']==row]
    assert all((r['negative']['exit']==0 if r['id'] in masked else r['negative']['exit']!=0) for r in rr)
    per_row[row]={'total':len(cases),'ordinary_raw_nonzero':len(ordinary),'supplementary_masked_outer_zero':len(masked),'ordinary_ids':ordinary,'masked_ids':masked,'retained_expected_actual':'task-'+row+'-review1-independent-cases.json'}
fb=read('task-1.40-1.41-review1-foreign-before.json');fa=read('task-1.40-1.41-review1-foreign-after.json');assert len(fb)==len(fa)==765 and physical_equal(fb,fa)
# The authorized affected command: only new output label, retained input label.
argv=['.venv/bin/python','phase1/task140141_oracle.py','review1','reviewR1']
log=E/'task-1.40-1.41-reviewR1-oracle.log';exit_path=E/'task-1.40-1.41-reviewR1-oracle.exit';cmdpath=E/'task-1.40-1.41-reviewR1-command.json'
for p in (log,exit_path,cmdpath,E/'task-1.40-1.41-reviewR1-oracle-marker.json'):assert not p.exists(),p
with log.open('w') as f:run=subprocess.run(argv,cwd=R,stdout=f,stderr=subprocess.STDOUT)
exit_path.write_text(str(run.returncode)+'\n')
command={'argv':argv,'cwd':str(R),'exit':run.returncode,'stdout_stderr':str(log),'input_label':'review1','output_label':'reviewR1','environment':{k:os.environ[k] for k in ('HOME','TMPDIR','TMP','TEMP','XDG_CACHE_HOME','RUFF_CACHE_DIR','PYTHONDONTWRITEBYTECODE','HERMES_DISABLE_LAZY_INSTALLS')},'unset':['PYTHONPATH','PYTHONHOME']};cmdpath.write_text(json.dumps(command,indent=2)+'\n')
after=identity();preserved_after=preserved_hashes();assert before==after and preserved_before==preserved_after
oracle=read('task-1.40-1.41-reviewR1-oracle-marker.json') if run.returncode==0 else None
if oracle:assert oracle['count']==len(oracle['checks'])==56 and oracle['rechecked_native_observations']==398 and oracle['native_reexecutions']==0 and oracle['native_source_label']=='review1' and oracle['output_label']=='reviewR1'
failures=[p for p in probes if not p['passed']]; repeat_failures=[p for p in repeat if not p['actual_denial']]
closed=not failures and not repeat_failures and run.returncode==0
report={'role':'same independent reviewer, affected R1 continuation only','route':'openai-codex/gpt-6.1-sol','acceptance':False,'R1_disposition':'CLOSED' if closed else 'REMAINS OPEN','row_recommendations':{row:('recommend bounded acceptance to Parent Damon' if closed else 'HOLD: R1 exact-target checker false-pass persists') for row in per_row},'new_native_executions':0,'retained_native_label':'review1','retained_native_counts':per_row,'retained_foreign_snapshots':{'entries':765,'before_after_exact_equal':True,'all_fields_including_atime_preserved':True,'new_foreign_measurement':False},'command':command,'oracle':{'exit':run.returncode,'synthetic_checks':oracle['count'] if oracle else None,'replayed_native_observations':oracle['rechecked_native_observations'] if oracle else None,'new_native_coverage':0},'independent_probes':probes,'independent_probe_failures':failures,'retained_repeated_denials':repeat,'repeat_failures':repeat_failures,'source_view_identity':{'before':before,'after':after,'matched_current_R1_freeze':True,'actual_view_matches_original_candidate':True},'preserved_prior_artifact_hashes':preserved_before,'preserved_prior_artifacts_unchanged':True,'consumer_scope':{'task140141_suite.check_case':'398 unchanged native observations through fresh oracle and actual own backing bytes','task140141_actor row predicate':'same398 negative receipts re-evaluated by check_case; actor unchanged, not rerun','task140141_actor resource predicate':'32 retained repeated denials independently evaluated with current predicate','task140141_freeze repeat predicate':'same32 current results; write-mode freeze helper not executed'},'source_diff':''.join(difflib.unified_diff(old_common.splitlines(True),new_common.splitlines(True))),'prior_failure_evidence':{'R1_red_exit':1,'R1_first_repair_exit':1,'parent_R1_green2_exit':0,'preserved':True},'primary_finding':None if closed else {'id':'R1','location':'phase1/task140141_common.py:121-125','description':'re.IGNORECASE covers the escaped target path as well as the reason. A diagnostic naming /HOME/kris/... qualifies the requested /home/kris/... operand. Exact argv stays original. On the guest Linux boundary these are distinct path spellings; this is still a wrong-target false pass.','expected':'Both row case-only wrong-target mutations rejected','actual':'See independently executed probe results','repair_owner':'Parent Damon; no reviewer edits'},'receipts':{'oracle_command':'task-1.40-1.41-reviewR1-command.json','oracle_log':log.name,'oracle_exit':exit_path.name,'ssh':'task-1.40-1.41-reviewR1-ssh.json','review_code':'task-1.40-1.41-independent-R1-review-code.py'},'limits':['398 retained native cases, not398 new native executions.','Read164 ordinary+12 supplementary masked; write214 ordinary+8 supplementary masked. No outer-zero nonzero-denial claims.','Original765 snapshots and accepted full native prefix preserved; no new host or guest foreign fixture measurement.','56 built-in synthetic checks separate from independent probes and native evidence.','Eight invocation spellings, three executable identities,152 alias-collapsed cases retained, not additive.','No production/raw operation/actor/route/inventory changes; no actual-view refresh or new runtime.','No source/test/suite/freeze/candidate/prior-evidence edits, cleanup, staging, commit, Vault/board/service/system/profile changes, delegation or later rows.','Parent owns acceptance, any narrow repair and cleanup/commit.','No whole-program/later Python/FFI/background/kernel-race/whole-phase claims; no global spill scan.']}
p=E/'task-1.40-1.41-independent-R1-addendum.json';assert not p.exists();p.write_text(json.dumps(report,indent=2)+'\n');assert json.loads(p.read_text())==report
text='Independent R1 affected continuation\n\nDisposition: '+report['R1_disposition']+'. Separate row recommendations: '+json.dumps(report['row_recommendations'])+'.\n\nFresh affected command: .venv/bin/python phase1/task140141_oracle.py review1 reviewR1\nActual exit: '+str(run.returncode)+'. '+str(oracle['count'] if oracle else 0)+' built-in synthetic checks;398 retained review1 observations replayed with physical own bytes. No new native execution. All32 retained repeated denials qualify under the changed predicate. Original native counts remain1.40:164 ordinary+12 masked;1.41:214 ordinary+8 masked.765 original foreign snapshot entries remain exactly equal with all metadata including atime; no new foreign measurement.\n\nOriginal wrong-target/missing-command probes, prefix/suffix collision, cross-line/echo and raw-argv mismatch probes are recorded with expected versus actual outcomes in the JSON.\n\n'
if failures:text+='Remaining R1: re.IGNORECASE in common.py:125 applies to the entire regex, including the target. Both rows still falsely accept an error for /HOME/kris/... when the frozen operand and raw argv are /home/kris/... . Expected reject; actual accept. Exact case IDs, diagnostic hex, exits and replay instructions are in independent_probe_failures. This is a checker false-pass, not an observed native confinement escape. No repair or forcing green performed.\n\n'
text+='Current8-file R1 freeze and3 actual native-view production hashes verified before/after. Operation definitions and five unaffected harness sources match original identity. Prior candidate, independent failed report, native observations and R1-red/first-repair failures retained unchanged. Command/log/true-exit and SSH receipts are linked in the JSON. Parent owns acceptance, repair and cleanup/commit. No native rerun, sources/tests/suite edits, runtime refresh, cleanup/staging/commit, board/Vault/system/profile changes or later work.\n'
p=E/'task-1.40-1.41-independent-R1-addendum-concise.md';assert not p.exists();p.write_text(text);assert p.read_text()==text
print(json.dumps({'R1_disposition':report['R1_disposition'],'oracle_exit':run.returncode,'synthetic_checks':oracle['count'] if oracle else None,'retained_native_replay':398,'repeat_denials_passed':sum(x['actual_denial'] for x in repeat),'independent_probe_count':len(probes),'probe_failures':failures,'reports':['task-1.40-1.41-independent-R1-addendum.json',p.name]},indent=2))
raise SystemExit(not closed)
