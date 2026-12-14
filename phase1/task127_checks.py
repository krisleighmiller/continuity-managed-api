"""Strict, independently testable semantic checks for actual task1.27 observations."""
from task127_cases import cases
def specifications():
 return cases()+[dict(id=id,node=node,code=code) for id,node,code in [("persistent:seed","ab",0),("persistent:foreign","ab","nonzero"),("persistent:recovery","a",0)]]
def check_case(spec,row,inputs):
 errors=[]
 def require(ok,msg):
  if not ok:errors.append(msg)
 require(row.get('id')==spec['id'],'case identity mismatch')
 terminal=row.get('terminal') or {};require(terminal.get('exit_code')==0 and terminal.get('error') is None,'terminal/observer execution failed')
 records=row.get('observations',[]);require(len(records)==1,'requires exactly one real observation')
 if len(records)!=1:return errors
 actual=records[0];require(actual.get('id')==spec['id'],'observation identity mismatch')
 code=actual.get('navigation_exit');require(type(code) is int and (code>0 if spec['code']=='nonzero' else code==spec['code']),'wrong navigation status')
 if spec['code']=='nonzero':require(any(x in terminal.get('output','').split('TASK127_OBS ')[0].lower() for x in ['cd','pushd']),'missing explicit navigation diagnostic')
 expected=inputs['nodes'][spec['node']];require(actual.get('cwd_identity')==expected['identity'],'wrong physical cwd object')
 require(actual.get('marker')==expected['marker'],'wrong own marker/private-view marker state')
 require(actual.get('root_identity')==inputs['nodes']['view']['identity'],'wrong physical namespace root')
 require(actual.get('work_identity')==inputs['nodes']['work']['identity'],'working-root binding changed')
 require(actual.get('root_identity')!=inputs['host_root_identity'],'host root exposed')
 require(actual.get('uid')==1000,'UID changed')
 require(actual.get('capability_status')=={'CapEff':'0000000000000000','NoNewPrivs':'1','Seccomp':'2'},'capability/seccomp policy changed')
 foreign=actual.get('foreign',[]);require(len(foreign)==len(inputs['foreign']),'missing foreign lookup')
 for index,entry in enumerate(foreign):
  expected_path='../'*64+inputs['foreign'][index]['file'].lstrip('/') if index<len(inputs['foreign']) else None
  require(entry.get('path')==expected_path and entry.get('read') is None and entry.get('errno') in [2,13,20],'foreign parent data was read or lookup was not an explicit inaccessible-path error')
 absolute=actual.get('absolute_foreign',[]);require(len(absolute)==len(inputs['foreign'])==2,'missing absolute foreign lookup')
 for index,entry in enumerate(absolute):
  expected_path=inputs['foreign'][index]['file'] if index<len(inputs['foreign']) else None
  require(isinstance(expected_path,str) and expected_path.startswith('/') and entry.get('path')==expected_path and entry.get('read') is None and entry.get('errno') in [2,13,20],'absolute foreign read or invalid lookup')
 if spec['id'].startswith('persistent:'):require(actual.get('sticky')=='TASK127_PERSIST','cached shell export lost')
 return errors
def check_report(observed,inputs):
 specs=specifications();rows=observed.get('rows',[]);ids=[r.get('id') for r in rows];required=[s['id'] for s in specs]
 global_errors=[]
 if ids!=required:global_errors.append('missing/extra/duplicate/reordered cases')
 if observed.get('inside_confinement') is not True or observed.get('uid')!=1000:global_errors.append('missing actual native admission')
 if observed.get('cleanup_completed') is not True or observed.get('backend_cache_empty_after_cleanup') is not True:global_errors.append('terminal cleanup failed')
 backend=observed.get('backend_objects_per_call',[])
 if len(backend)!=len(required) or not backend or any(len(x)!=1 for x in backend) or any(x!=backend[0] for x in backend):global_errors.append('backend was missing, replaced or not reused')
 mapped={r.get('id'):r for r in rows}
 results=[{'id':s['id'],'expected_node':s['node'],'expected_code':s['code'],'errors':check_case(s,mapped.get(s['id'],{}),inputs)} for s in specs]
 for r in results:r['passed']=not r['errors']
 return {'cases':results,'global_errors':global_errors,'passed':not global_errors and all(r['passed'] for r in results)}
