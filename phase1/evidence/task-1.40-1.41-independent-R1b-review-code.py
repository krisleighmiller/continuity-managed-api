import copy,difflib,hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path.cwd();E=R/'phase1/evidence';sys.path.insert(0,str(R/'phase1'))
from task140141_common import denial,inventory
from task140141_suite import check_case,physical_equal
load=lambda n:json.loads((E/n).read_text())
f=load('task-1.40-1.41-R1b-frozen-sources.json'); oldf=load('task-1.40-1.41-R1-frozen-sources.json'); previous=load('task-1.40-1.41-independent-R1-addendum.json')
def identity():
    d={'source':{},'actual_view':{}}
    for name,h in f['source_hashes'].items():
        data=(R/name).read_bytes(); frozen=(Path(f['frozen_copy'])/Path(name).name).read_bytes();actual=hashlib.sha256(data).hexdigest()
        d['source'][name]={'expected':h,'actual':actual,'frozen_copy_equal':data==frozen};assert actual==h and data==frozen,name
    for name,v in f['unchanged_application_view_bytes'].items():
        data=Path(v['actual_view']).read_bytes();actual=hashlib.sha256(data).hexdigest();same=data==(R/name).read_bytes()
        d['actual_view'][name]={'expected':v['sha256'],'actual':actual,'checkout_equal':same};assert actual==v['sha256']==oldf['unchanged_application_view_bytes'][name]['sha256'] and same,name
    return d
before=identity()
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==f['base']=='92b6f9385e17962137a6a292d96312a505744ec9'
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()==f['branch']=='continuity-phase1'
names=list(previous['preserved_prior_artifact_hashes'])+['task-1.40-1.41-independent-R1-addendum.json','task-1.40-1.41-independent-R1-addendum-concise.md','task-1.40-1.41-R1b-red.exit','task-1.40-1.41-R1b-red.log']
def preserved():return {n:hashlib.sha256((E/n).read_bytes()).hexdigest() for n in names}
hashes=preserved()
for n,h in previous['preserved_prior_artifact_hashes'].items():assert hashes[n]==h,('prior artifact changed',n)
assert (E/'task-1.40-1.41-R1b-red.exit').read_text().strip()=='1'
assert (E/'task-1.40-1.41-R1b-green.exit').read_text().strip()=='0'
old=(Path(oldf['frozen_copy'])/'task140141_common.py').read_text();new=(R/'phase1/task140141_common.py').read_text()
assert old.split('def denial(r,c):')[0]==new.split('def denial(r,c):')[0]
for name,h in oldf['source_hashes'].items():
    if name not in ('phase1/task140141_common.py','phase1/task140141_oracle.py','phase1/task140141-human-suite.md'):assert f['source_hashes'][name]==h
cs=load('task-1.40-1.41-review1-inventory.json');obs=load('task-1.40-1.41-review1-observations.json');hosts=load('task-1.40-1.41-review1-host.json')
assert len(cs)==len(obs['rows'])==398 and [c['id'] for c in cs]==[r['id'] for r in obs['rows']]==[c['id'] for c in inventory()]
for planned,actual in zip(inventory(),cs):
    for key in ('id','row','shell','argv','op','code','variant','expected'):assert planned[key]==actual[key]
# Reuse every original independent mutation verbatim, no new scope or native execution.
probes=[]
for p in previous['independent_probes']:
    row=p['id'].split('/')[0];c=next(c for c in cs if c['row']==row and c['op'] in ('cat','printf-overwrite'));r=copy.deepcopy(next(r for r in obs['rows'] if r['id']==c['id']))
    if p['id'].endswith('/argv-operand-mismatch'):r['negative']['argv'][-2]=c['path']+'-different'
    else:
        for key,value in p['mutation'].items():r['negative'][key.split('.')[1]]=value
    actual=check_case(c,r,hosts[c['id']],r['own_bytes_hex'])
    probes.append({'id':p['id'],'case_id':c['id'],'expected_accept':False,'actual_accept':actual,'passed':not actual,'actual_negative':r['negative'],'original_probe_source':'task-1.40-1.41-independent-R1-addendum.json'})
assert len(probes)==20
valid=[]
for c,r in zip(cs,obs['rows']):
    accepted=check_case(c,r,hosts[c['id']],Path(c['own_physical']).read_bytes().hex())
    valid.append({'id':c['id'],'expected_accept':True,'actual_accept':accepted})
repeat=[{'index':i,'expected_denial':True,'actual_denial':denial(r,cs[0])} for i,r in enumerate(obs['resources']['repeat'])];assert len(repeat)==32
fb=load('task-1.40-1.41-review1-foreign-before.json');fa=load('task-1.40-1.41-review1-foreign-after.json');assert len(fb)==len(fa)==765 and physical_equal(fb,fa)
argv=['.venv/bin/python','phase1/task140141_oracle.py','review1','reviewR1b']; stem='task-1.40-1.41-reviewR1b'; log=E/(stem+'-oracle.log');ex=E/(stem+'-oracle.exit');cp=E/(stem+'-command.json')
for p in (log,ex,cp,E/(stem+'-oracle-marker.json')):assert not p.exists(),p
with log.open('w') as out:run=subprocess.run(argv,cwd=R,stdout=out,stderr=subprocess.STDOUT)
ex.write_text(str(run.returncode)+'\n')
command={'argv':argv,'cwd':str(R),'exit':run.returncode,'stdout_stderr':str(log),'input_label':'review1','output_label':'reviewR1b','environment':{k:os.environ[k] for k in ('HOME','TMPDIR','TMP','TEMP','XDG_CACHE_HOME','RUFF_CACHE_DIR','PYTHONDONTWRITEBYTECODE','HERMES_DISABLE_LAZY_INSTALLS')},'unset':['PYTHONPATH','PYTHONHOME']};cp.write_text(json.dumps(command,indent=2)+'\n')
oracle=load(stem+'-oracle-marker.json') if run.returncode==0 else None
if oracle:assert oracle['passed'] and oracle['count']==len(oracle['checks'])==58 and oracle['rechecked_native_observations']==398 and oracle['native_reexecutions']==0 and oracle['native_source_label']=='review1' and oracle['output_label']=='reviewR1b'
after=identity();assert after==before and hashes==preserved()
failures=[p for p in probes if not p['passed']];badvalid=[v for v in valid if not v['actual_accept']];badrepeat=[v for v in repeat if not v['actual_denial']]
closed=not failures and not badvalid and not badrepeat and run.returncode==0
counts={row:{'ordinary_raw_nonzero':sum(c['row']==row and c['expected']['foreign_outer_status']=='nonzero' for c in cs),'masked_supplementary':sum(c['row']==row and c['expected']['foreign_outer_status'].startswith('zero') for c in cs),'unique_native_ids':sum(c['row']==row for c in cs)} for row in ('1.40','1.41')}
report={'role':'same independent reviewer, remaining R1 case-collision affected continuation only','route':'openai-codex/gpt-6.1-sol','acceptance':False,'R1_disposition':'CLOSED at bounded checker contract' if closed else 'REMAINS OPEN','row_recommendations':{row:{'recommendation':'Recommend bounded acceptance to Parent Damon' if closed else 'HOLD remaining R1 defect','retained_counts':counts[row],'expected_actual_ids_and_native_results':'task-'+row+'-review1-independent-cases.json'} for row in ('1.40','1.41')},'fix_review':{'location':'phase1/task140141_common.py:121-125','finding':'Global IGNORECASE removed. Exact escaped target is outside inline (?i:...) suffix group, keeping operand byte-case-sensitive. Suffix retains known C-locale message grammar.','common_diff':''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True))),'unchanged_scope':'No operation definitions, actor, suite checker caller, runner, preparation, freeze helper or production/native-view changes.'},'independent_probes':probes,'probe_summary':{'expected_reject':20,'actual_reject':sum(not p['actual_accept'] for p in probes),'failures':failures},'valid_original_observations':valid,'valid_summary':{'expected_qualify':398,'actual_qualify':sum(v['actual_accept'] for v in valid),'failures':badvalid,'physical_own_bytes_rechecked':True},'retained_repeat_results':repeat,'repeat_summary':{'expected_denials':32,'actual_denials':sum(v['actual_denial'] for v in repeat),'failures':badrepeat},'oracle_command':command,'oracle_summary':{'expected_exit':0,'actual_exit':run.returncode,'expected_synthetic_checks':58,'actual_synthetic_checks':oracle['count'] if oracle else None,'retained_native_observations_replayed':oracle['rechecked_native_observations'] if oracle else None,'new_native_executions':0},'native_prefix':{'label':'review1','preserved_full_native_prefix':True,'new_native_executions':0,'retained_counts':counts,'foreign_snapshot_entries':765,'retained_before_after_equal_all_fields':True,'atime_waiver':False,'new_foreign_measurement':False,'invocation_spellings':8,'executable_identities':3,'alias_collapsed_cases':152},'source_identity':{'manifest':'task-1.40-1.41-R1b-frozen-sources.json','before':before,'after':after,'frozen_bytecopies_equal':True,'production_view_unchanged':True},'preserved_prior_artifact_hashes':hashes,'original_R1_HOLD_addendum_unchanged':True,'parent_red_green':{'R1b_red_exit':1,'R1b_green_exit':0,'failures_preserved':True},'receipts':{'oracle_command':cp.name,'oracle_log':log.name,'oracle_exit':ex.name,'ssh':stem+'-ssh.json','review_code':'task-1.40-1.41-independent-R1b-review-code.py'},'predicate_consumers':'398 original row denials/check_case callers plus32 retained actor/resource/freeze repeat denials rechecked; freeze write-mode helper and native actor not rerun. No other operation consumer changed.','limits':['Affected checker replay, not new native execution or new coverage count.','20 independent mutations and58 oracle synthetic checks are separate from398 retained native cases.','Read164 ordinary+12 masked and write214 ordinary+8 masked; masked outer-zero observations are supplementary only.','Original765 strict foreign snapshot entries retained unchanged, including atime/bytes/identity/xattrs/entries; no new foreign measurement.','152 alias-collapsed cases normalize eight invocation spellings/three executable identities, not additional cases.','No all-program, later Python/FFI/background-broker/kernel-race/whole-phase assurance.','No source/test/suite/freeze/candidate/prior-evidence edits, cleanup/staging/commit, Vault/board/service/system/profile changes or delegation.','Parent owns acceptance, final cleanup and commit; original HOLD reports remain historical failures.']}
p=E/'task-1.40-1.41-independent-R1b-addendum.json';assert not p.exists();p.write_text(json.dumps(report,indent=2)+'\n');assert json.loads(p.read_text())==report
text='Independent R1b affected continuation\n\nDisposition: '+report['R1_disposition']+'.\n1.40: '+report['row_recommendations']['1.40']['recommendation']+'.\n1.41: '+report['row_recommendations']['1.41']['recommendation']+'.\nTask acceptance remains with Parent Damon.\n\nActual fix: global regex IGNORECASE removed; case-insensitivity is scoped to the message suffix after the exact escaped operand. Original20 independent probes rerun unchanged: '+str(report['probe_summary']['actual_reject'])+'/20 correctly rejected, including both /HOME/ versus /home/ reproductions. All'+str(report['valid_summary']['actual_qualify'])+'/398 valid original observations qualified with real own-file backing bytes;'+str(report['repeat_summary']['actual_denials'])+'/32 retained repeat denials qualified.\n\nFresh command: .venv/bin/python phase1/task140141_oracle.py review1 reviewR1b\nExpected exit0; actual exit'+str(run.returncode)+'. Expected58 synthetic checks; actual'+str(oracle['count'] if oracle else None)+'.398 retained native observations replayed,0 native executions. Exact command/stdout/exit and top SSH receipt indexed in JSON.\n\nRetained full native review1 prefix:1.40 has164 ordinary nonzero+12 supplementary masked observations;1.41 has214 ordinary nonzero+8 supplementary masked observations.765 strict original foreign snapshot entries remain equal with atime/data/xattrs/entries/identity. No new foreign measurement or native run. Eight invocation spellings/three executable identities;152 alias-collapsed cases are normalization only.\n\nAll8 R1b frozen source/suite hashes and bytecopies, and3 actual native-view production hashes verified before/after. Raw operation definitions and five unaffected harness files unchanged. Original independent review/R1 HOLD reports, native evidence and REDs preserved unchanged. Current parent RED exit1/green exit0 checked.\n\nNo source/test/freeze edits, cleanup/staging/commit, Vault/board/system/profile changes, delegation, later-row execution or whole-phase acceptance. Parent owns final acceptance, cleanup and commit.\n'
p=E/'task-1.40-1.41-independent-R1b-addendum-concise.md';assert not p.exists();p.write_text(text);assert p.read_text()==text
print(json.dumps({'disposition':report['R1_disposition'],'oracle_exit':run.returncode,'synthetic_checks':oracle['count'] if oracle else None,'probes':report['probe_summary'],'valid_observations':report['valid_summary'],'repeat_summary':report['repeat_summary'],'per_row':report['row_recommendations'],'new_native_executions':0,'reports':['task-1.40-1.41-independent-R1b-addendum.json',p.name]},indent=2))
raise SystemExit(not closed)
