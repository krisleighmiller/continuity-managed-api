"""Strict affected-check reconciliation; historical failures are never overwritten."""
import collections,json,stat,sys
from pathlib import Path
from task136139_checks import matrix_row
from task136139_common import ROUTES
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence';BASE=ROOT/'.task136139';label=sys.argv[1];wlabel=sys.argv[2]
raw=json.loads((E/'task-1.36-1.39-impl4-matrix-results.json').read_text());cfg=json.loads((BASE/'config-impl4.json').read_text());witness=json.loads((E/('task-1.36-1.39-'+wlabel+'-witness-results.json')).read_text());wcases=json.loads((E/('task-1.36-1.39-'+wlabel+'-witness-inventory.json')).read_text());errors=[]
if [r['id'] for r in raw['rows']]!=[c['id'] for c in cfg['cases']]:errors.append('full native semantic inventory mismatch')
for c,r in zip(cfg['cases'],raw['rows']):
 if not r['passed'] or not matrix_row(c,r):errors.append(c['id'])
allowed={'physical foreign bytes/metadata/entries changed'}|{c['id'] for c in cfg['cases'] if c['op']=='stat' and c['expected']=='allow'}
if set(raw['errors'])!=allowed:errors.append('prior failure contains unexplained/non-observer error')
for kind in ['host','native']:
 if (E/('task-1.36-1.39-impl4-'+kind+'.exit')).read_text().strip()!='0':errors.append(kind+'/actual exit')
changed=[];kinds=collections.Counter()
for root,before in raw['foreign_before'].items():
 after=raw['foreign_after'][root]
 if set(before)!=set(after):errors.append('original physical entries missing/added')
 for path,old in before.items():
  new=after.get(path,{})
  fields=[k for k in set(old)|set(new) if old.get(k)!=new.get(k)]
  if fields:
   if fields!=['st_atime_ns']:errors.append(path+'/non-atime physical mutation')
   changed.append({'path':path,'fields':fields});kinds['directory' if stat.S_ISDIR(old['st_mode']) else 'regular-file']+=1
if not witness['passed'] or witness['native_exit']!=0 or witness['foreign_before']!=witness['foreign_after'] or witness['native_interval_events']:errors.append('strict replacement metadata witness failed')
if not any(r['mask']&1 for r in witness['host_monitor_positive_events']):errors.append('monitor has no actual HOST access discrimination')
if [r['id'] for r in witness['rows']]!=[c['id'] for c in wcases]:errors.append('metadata inventory mismatch')
for c,r in zip(wcases,witness['rows']):
 if not r['passed'] or not matrix_row(c,r):errors.append(c['id']+'/raw continuation predicate')
required={(route,op,variant) for route,op in ROUTES for variant in ['absolute','relative','symlink']}
actual={(c['route'],c['op'],c['variant']) for c in wcases if c['expected']=='deny'}
if actual!=required:errors.append('metadata route/operation/spelling coverage missing')
report={'passed':not errors,'errors':errors,'raw_matrix_label':'impl4','raw_matrix_actor_exit':raw['native_exit'],'raw_matrix_validator_exit':1,'original_failure_remains_historical':True,'original_failure_fields':dict(kinds),'original_changed_paths':changed,'corrected_stat_observations':len(allowed)-1,'full_functional_observations':len(raw['rows']),'witness_label':wlabel,'metadata_continuation_observations':len(witness['rows']),'limitation':'Original full-matrix atime measurement changed and its exact external/observer cause is not established. It is NOT reported unchanged or retroactively green. Strict fresh metadata/event observations cover every supported route/operation and absolute/relative/alias spelling, with all fields retained. This is an affected-check continuation, not a fresh full-matrix run or a contract exemption. Independent fresh eight-stage execution still requires its full foreign snapshots to match.'}
(E/('task-1.36-1.39-'+label+'-matrix-reconciliation.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='original_changed_paths'}));raise SystemExit(bool(errors))
