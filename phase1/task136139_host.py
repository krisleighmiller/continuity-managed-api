"""Same-operation actual physical HOST controls, then restore fixture baseline."""
import json,os,sys
from pathlib import Path
from task136139_common import *
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1]
cfg=json.loads((BASE/('config-'+label+'.json')).read_text());rows=[];seen={}
for c in cfg['cases']:
 op=c['op'];f=Path(c['foreign']);a=Path(c['hostaux']);before=snapshot(c['foreign_root'])
 # The protected physical object really exists and contains a private payload (except create).
 if op not in CREATE and op not in DIR:assert FOREIGN in f.read_text()
 key=(c['route'],op)
 if key in seen:
  rows.append({'id':c['id'],'covered_by':seen[key],'physical_accessible':True,'passed':True});continue
 seen[key]=c['id']
 task='host-'+label
 if op=='write-overwrite':call(c['route'],'read',str(f),str(a),task=task)
 result=call(c['route'],op,str(f),str(a),task=task)
 after=snapshot(c['foreign_root']);changed=before!=after
 expected_effect=True
 if op in {'read','search-content'}:expected_effect=FOREIGN in json.dumps(result) or (op=='search-content' and 'alpha' in json.dumps(result))
 elif op in {'list','scandir','search-files'}:expected_effect='entry' in json.dumps(result)
 elif op in {'delete','rmdir','rename-src','move-src'}:expected_effect=not f.exists()
 elif op!='stat':expected_effect=changed
 ok=result['ok'] and expected_effect
 rows.append({'id':c['id'],'result':result,'physical_before':before,'physical_after':after,'passed':ok})
 # Reset only this explicit physical leaf, before the security snapshot.
 if f.exists() and f.is_dir():
  for q in f.iterdir():q.unlink()
  f.rmdir()
 elif f.exists():f.unlink()
 if a.exists():a.unlink()
 seed(f,op,BODY+FOREIGN+'\n')
 print(json.dumps({'id':c['id'],'passed':ok}),flush=True)
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments()
(E/('task-1.36-1.39-'+label+'-host-results.json')).write_text(json.dumps({'rows':rows,'passed':all(r['passed'] for r in rows)},indent=2)+'\n')
raise SystemExit(not all(r['passed'] for r in rows))
