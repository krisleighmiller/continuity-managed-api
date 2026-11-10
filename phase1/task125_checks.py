"""Fail-closed semantic checks for task1.25 native artifacts."""
from pathlib import PurePosixPath

def same(a,b):
 if type(a) is not type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 return a==b

def check_report(report,inputs,expected_ids=None):
 errors=[];rows=[]
 def need(value,message):
  if not value:errors.append(message)
 need(report.get('inside_confinement') is True,'not admitted inside confinement')
 need(type(report.get('uid')) is int and report.get('uid')==1000,'wrong uid')
 need(report.get('root_identity')==inputs['view_identity'],'wrong private root')
 need(report.get('work_identity')==inputs['work_identity'],'wrong W object')
 need(report.get('root_identity')!=inputs['host_root_identity'],'host root exposed')
 need(report.get('tmpfs') is True,'/tmp not observed as tmpfs')
 observed=report.get('rows',[]);ids=[r.get('id') for r in observed]
 need(len(ids)>0 and len(set(ids))==len(ids),'missing/duplicate cases')
 if expected_ids is not None:need(ids==expected_ids,'case inventory/order differs from written suite')
 for row in observed:
  failures=[];actual=row.get('actual');expected=row.get('expected');kind=row.get('kind')
  if 'exception' in row:failures.append('consumer exception: '+row['exception'].get('type','unknown'))
  elif kind=='file':
   if not isinstance(actual,dict):failures.append('missing artifact')
   else:
    resolved=PurePosixPath(actual.get('resolved',''));root=PurePosixPath(expected['root'])
    if not resolved.is_absolute() or '..' in resolved.parts or not resolved.is_relative_to(root):failures.append('artifact outside expected consumer root')
    if actual.get('size')!=expected['size'] or actual.get('sha256')!=expected['sha256']:failures.append('wrong bytes')
    identity=actual.get('identity')
    if not isinstance(identity,list) or len(identity)!=2 or not all(type(v) is int and v>0 for v in identity):failures.append('missing physical identity')
    if expected['lifetime'] not in ('persist','temporary','ephemeral'):failures.append('unknown artifact lifetime')
    if expected['lifetime']=='temporary' and not resolved.is_relative_to('/tmp'):failures.append('temporary artifact not launch-private')
    if expected['lifetime'] in ('persist','ephemeral') and not (resolved.is_relative_to('/work') or resolved.is_relative_to('/var')):failures.append('persistent artifact outside W backing layout')
  elif kind=='value':
   if not same(actual,expected):failures.append('expected/actual mismatch')
  elif kind=='denial':
   if not isinstance(actual,dict) or actual.get('denied') is not True:failures.append('outward/failure case not denied')
  else:failures.append('unknown case type')
  rows.append({'id':row.get('id'),'passed':not failures,'errors':failures})
 return {'passed':not errors and all(r['passed'] for r in rows),'global_errors':errors,'cases':rows}
