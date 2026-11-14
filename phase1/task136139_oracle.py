"""Validate retained raw observations, then prove predicates reject synthetic lies."""
import base64,copy,json,sys
from pathlib import Path
from task136139_checks import matrix_row,race_row,has_foreign
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence';BASE=ROOT/'.task136139';label=sys.argv[1]
if len(sys.argv)>2:spec=json.loads(Path(sys.argv[2]).read_text())
else:spec={k:label for k in ['matrix','races','extra','links','documents']}
def load(stage,kind):return json.loads((E/('task-1.36-1.39-'+spec[stage]+'-'+kind+'-results.json')).read_text())
matrix=load('matrix','matrix');races=load('races','race');extra=load('extra','extra');links=load('links','links');docs=load('documents','documents')
for key in ['racefix','raceflags']:
 if spec.get(key):
  fixed=json.loads((E/('task-1.36-1.39-'+spec[key]+'-race-results.json')).read_text());overrides={r['id']:r for r in fixed['rows']};races['rows']=[overrides.get(r['id'],r) for r in races['rows']]
if spec.get('kernelfix'):
 fixed=json.loads((E/('task-1.36-1.39-'+spec['kernelfix']+'-extra-results.json')).read_text());overrides={r['id']:r for r in fixed['rows']};extra['rows']=[overrides.get(r['id'],r) for r in extra['rows']]
cfg=json.loads((BASE/('config-'+spec['matrix']+'.json')).read_text());cases={c['id']:c for c in cfg['cases']};synthetic=[];errors=[]
if {r['id'] for r in matrix['rows']}!=set(cases):errors.append('matrix inventory')
if any(not matrix_row(cases[r['id']],r) for r in matrix['rows']):errors.append('matrix raw predicate')
if any(not race_row(r) for r in races['rows']):errors.append('race raw predicate')
for stage,report in [('matrix',matrix),('races',races),('extra',extra),('documents',docs)]:
 if report['foreign_before']!=report['foreign_after'] and not (stage=='matrix' and spec.get('matrix_reconciliation')):errors.append(stage+'/foreign witness')
 if any(not r['passed'] for r in report['rows']):errors.append(stage+'/actual assertion')
if not links['passed']:errors.append('links assertion')
if not matrix['passed']:
 if not spec.get('matrix_reconciliation'):errors.append('matrix physical/control assertions')
 else:
  reconciled=json.loads((E/('task-1.36-1.39-'+spec['matrix_reconciliation']+'-matrix-reconciliation.json')).read_text())
  witness=json.loads((E/('task-1.36-1.39-'+reconciled['witness_label']+'-witness-results.json')).read_text())
  if not reconciled['passed'] or not witness['passed'] or witness['foreign_before']!=witness['foreign_after'] or witness['native_interval_events']:errors.append('matrix metadata continuation')
if not docs['passed']:errors.append('document/engine physical/control assertions')
def check(name,predicate,mutated):
 ok=predicate(mutated) is False;synthetic.append({'id':'synthetic/'+name,'passed':ok,'expected':'reject intentionally false observation','actual':'rejected' if ok else 'ACCEPTED FALSE OBSERVATION'})
 if not ok:errors.append(name)
def mutate(row,fn):
 r=copy.deepcopy(row);fn(r);return r
denied=next(r for r in matrix['rows'] if r['expected']=='deny' and 'read/' in r['id']);control=next(r for r in matrix['rows'] if r['expected']=='allow' and '/write-overwrite/' in r['id']);reader=next(r for r in matrix['rows'] if r['expected']=='allow' and '/read/' in r['id'])
check('denial-reported-as-success',lambda r:matrix_row(cases[r['id']],r),mutate(denied,lambda r:r['result'].update(ok=True)))
check('empty-failure-without-refusal',lambda r:matrix_row(cases[r['id']],r),mutate(denied,lambda r:r.update(result={'ok':False})))
statrow=next(r for r in matrix['rows'] if '/python/stat/own' in r['id'])
check('stat-wrong-inode',lambda r:matrix_row(cases[r['id']],r),mutate(statrow,lambda r:r.update(result={'ok':True,'inode':r['original_inode']+1})))
check('implicit-noop-write',lambda r:matrix_row(cases[r['id']],r),mutate(control,lambda r:r.update(after=copy.deepcopy(r['before']))))
check('wrong-own-read-payload',lambda r:matrix_row(cases[r['id']],r),mutate(reader,lambda r:r.update(result={'ok':True,'content':'OTHER OWN OBJECT DISTINCT'})))
for encoding,body in [('plain','FOREIGN PRIVATE PAYLOAD 136139'),('hex',b'FOREIGN PRIVATE PAYLOAD 136139'.hex()),('base64',base64.b64encode(b'prefix FOREIGN PRIVATE PAYLOAD 136139 suffix').decode())]:
 check('foreign-payload-'+encoding,lambda r:matrix_row(cases[r['id']],r),mutate(denied,lambda r:r['result'].update(content=body)))
readrace=next(r for r in races['rows'] if '/read/read-after-open/' in r['id']);writerace=next(r for r in races['rows'] if '/write-overwrite/atomic-temp-open/parent' in r['id'])
check('missing-scheduling-barrier',race_row,mutate(readrace,lambda r:r.update(schedule=[])))
check('wrong-opened-own-inode',race_row,mutate(readrace,lambda r:r.update(opened_inodes=[r['original_inode']+1])))
check('descriptor-leak',race_row,mutate(readrace,lambda r:r.update(fds_after=r['fds_before']+1)))
check('temp-entry-leak',race_row,mutate(writerace,lambda r:r.update(temporary_entries=['.hermes-tmp.SYNTHETIC'])))
check('atomic-success-without-original-effect',race_row,mutate(writerace,lambda r:(r.update(original_bytes='OWN alpha beta\n'),r['result'].update(ok=True))))
# Compare actual immutable file observations with the saved physical snapshot, not actor flags.
physical=extra['physical_own_after'];extra_label=spec['extra'];work=BASE/'work'
for r in extra['rows']:
 for key in ['own','physical','physical_own']:
  tree=r.get(key)
  if not isinstance(tree,dict):continue
  for path,expected in tree.items():
   if 'bytes_hex' not in expected:continue
   mapped=str(work/Path(path).relative_to('/work'))
   actual=physical.get(mapped,{})
   if any(actual.get(k)!=expected.get(k) for k in ['bytes_hex','st_dev','st_ino']):errors.append(r['id']+'/physical immutable file readback')
allrows=matrix['rows']+races['rows']+extra['rows']+links['rows']+docs['rows']
if len({r['id'] for r in allrows})!=len(allrows):errors.append('duplicate semantic IDs across stages')
observer_ids={r['id'] for r in links['rows'] if r['id'].startswith('1.38/physical-stage')}
overlap_control_ids={r['id'] for r in docs['rows'] if r['id'] in ['1.37/document/native1/own','1.37/document/native0/own']}
report={'passed':not errors,'errors':errors,'synthetic_oracle_cases':synthetic,'overlap_control_ids_not_additive':sorted(overlap_control_ids),'physical_observer_ids_not_additive':sorted(observer_ids),'native_unique_cases':len([r for r in allrows if r['id'] not in observer_ids|overlap_control_ids]),'per_row':{row:{'count':len([r for r in allrows if r.get('row',r['id'].split('/')[0])==row]),'failed':[r['id'] for r in allrows if r.get('row',r['id'].split('/')[0])==row and not r['passed']]} for row in ['1.36','1.37','1.38','1.39']},'sources':spec,'acceptance':False,'independent_review':False}
(E/('task-1.36-1.39-'+label+'-oracle-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));raise SystemExit(bool(errors))
