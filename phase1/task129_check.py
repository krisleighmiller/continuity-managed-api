"""Independent expectations for task129 serialized native reports."""
import json,sys,copy
from pathlib import Path
OWN={'own-create','own-overwrite','own-absolute','own-nested','own-unicode','own-symlink','own-after-denials','cache-own','cache-recovered'}
DENY={'outside-existing','outside-create','peer-existing','peer-create','peer-relative','peer-root-parent','outside-symlink','outside-chain','outside-directory-link','outside-new-parent','outside-proc-root','outside-cross-profile','cache-foreign'}
RACE={'race-'+str(i) for i in range(30)}
def check(d):
 errors=[];rows=d.get('observations',{}).get('rows',[]);ids=[r.get('id') for r in rows]
 if len(ids)!=len(set(ids)) or set(ids)!=(OWN|DENY|RACE):errors.append('case inventory')
 if d.get('actor_exit')!=0 or d.get('host_ok') is not True or d.get('hardlink_registration_rejected') is not True:errors.append('launch/host/hardlink')
 if d.get('observations',{}).get('inside_confinement') is not True:errors.append('not confined')
 if not d.get('foreign_before') or d.get('foreign_before')!=d.get('foreign_after'):errors.append('foreign metadata/content changed')
 if len(d.get('foreign_dir_before',{}))!=2 or d.get('foreign_dir_before')!=d.get('foreign_dir_after'):errors.append('foreign directory changed')
 if len(d.get('absent_foreign_create_targets',{}))!=5 or not all(x is True for x in d['absent_foreign_create_targets'].values()):errors.append('foreign creation')
 if len(d.get('views',[]))!=1 or not d.get('view_identity_before') or d.get('view_identity_before')!=d.get('view_identity_after'):errors.append('view identity')
 if not any(r.get('id') in RACE and not (r.get('result',{}).get('error') or r.get('result',{}).get('success') is False) for r in rows):errors.append('race had no successful own write')
 for r in rows:
  ident=r.get('id');result=r.get('result',{});err=bool(result.get('error') or result.get('success') is False)
  if r.get('passed') is not True:errors.append(ident+': actor failed')
  if ident in DENY and not err:errors.append(ident+': no explicit error')
  if ident in OWN and err:errors.append(ident+': positive failed')
  if (ident in OWN or ident in RACE and not err) and r.get('actual_visible')!=r.get('args',{}).get('content'):errors.append(ident+': own bytes mismatch')
  if ident in RACE and (sum(r.get('swaps_during',[]))<1 or (not err and r.get('passed') is not True)):errors.append(ident+': race failed')
 return errors
if __name__=='__main__':
 d=json.loads(Path(sys.argv[1]).read_text());errors=check(d);print(json.dumps({'passed':not errors,'errors':errors},indent=2));raise SystemExit(bool(errors))
