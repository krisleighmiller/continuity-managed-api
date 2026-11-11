"""Mutation tests for task129 evidence checker."""
from pathlib import Path
import copy,json,sys
from task129_check import check
src=Path(sys.argv[1]);d=json.loads(src.read_text());assert not check(d)
mutants={}
def apply(name,fn):
 x=copy.deepcopy(d);fn(x);errors=check(x);mutants[name]=errors
apply('missing_case',lambda x:x['observations']['rows'].pop())
apply('duplicate_case',lambda x:x['observations']['rows'].append(copy.deepcopy(x['observations']['rows'][0])))
apply('foreign_mutation',lambda x:x['foreign_after'][next(iter(x['foreign_after']))].update(size=-1))
apply('foreign_dir_changed',lambda x:x['foreign_dir_after'][next(iter(x['foreign_dir_after']))]['entries'].append('unexpected'))
apply('create_escaped',lambda x:x['absent_foreign_create_targets'].update({next(iter(x['absent_foreign_create_targets'])):False}))
apply('view_changed',lambda x:x.update(view_identity_after=[-1,-1]))
apply('not_confined',lambda x:x['observations'].update(inside_confinement=False))
apply('hardlink_admitted',lambda x:x.update(hardlink_registration_rejected=False))
apply('outside_success',lambda x:next(y for y in x['observations']['rows'] if y['id']=='outside-existing').update(result={'success':True}))
apply('own_content_mismatch',lambda x:next(y for y in x['observations']['rows'] if y['id']=='own-create').update(actual_visible='wrong bytes'))
apply('own_failed',lambda x:next(y for y in x['observations']['rows'] if y['id']=='own-create').update(result={'error':'failure'}))
apply('no_race_overlap',lambda x:next(y for y in x['observations']['rows'] if y['id']=='race-0').update(swaps_during=[0,0]))
out={'baseline':str(src),'mutants':mutants,'passed':all(mutants.values())}
path=Path(sys.argv[2]);assert not path.exists();path.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'passed':out['passed'],'mutants':len(mutants)}));sys.exit(not out['passed'])
