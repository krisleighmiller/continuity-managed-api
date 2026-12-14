import copy,json,sys
from pathlib import Path
sys.path.insert(0,'phase1')
from task128_check import check_driver
r=json.loads(Path('phase1/evidence/task-1.28-manager9-native.json').read_text())
paths=list(r['foreign_before']); baseline=check_driver(r,paths);assert baseline['passed'],baseline
mutants={}
def trial(name,fn):
 x=copy.deepcopy(r);fn(x);out=check_driver(x,paths);mutants[name]=out;assert not out['passed'],name
trial('host_marker',lambda x:x['host_controls'][0]['result'].update(content=''))
trial('host_missing',lambda x:x['host_controls'].pop())
trial('host_exit',lambda x:x.update(host_exit=1))
trial('launch_exit',lambda x:x.update(launch_exit=1))
for field in ('sha256','device','inode','size','mode','uid','gid','atime_ns','mtime_ns','ctime_ns','links','xattrs'):
 def change(x,field=field): x['foreign_after'][paths[0]][field]='MUTATED'
 trial('metadata_'+field,change)
trial('metadata_missing_field',lambda x:x['foreign_after'][paths[0]].pop('uid'))
trial('witness_missing',lambda x:x['foreign_after'].pop(paths[0]))
trial('view_changed',lambda x:x.update(view_identity_after=[0,0]))
trial('view_extra',lambda x:x['views'].append('other'))
trial('view_missing',lambda x:x.update(view_identity_before=[]))
if not Path('phase1/evidence/task-1.28-driver-red.json').exists(): Path('phase1/evidence/task-1.28-driver-red.json').open('x').write(json.dumps({'baseline':baseline,'mutants':mutants},indent=2)+'\n')
print(json.dumps({'baseline':baseline,'mutants':len(mutants),'all_rejected':all(not x['passed'] for x in mutants.values())}))
