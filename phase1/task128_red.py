import copy,json,sys
from pathlib import Path
sys.path.insert(0,'phase1')
from task128_check import check
r=json.loads(Path('phase1/evidence/task-1.28-manager11-native.json').read_text())['observations']
assert check(r)['passed']
mutants={}
def mutant(name,case,result):
 x=copy.deepcopy(r);next(row for row in x['rows'] if row['id']==case)['result']=result
 out=check(x);mutants[name]=out;assert not out['passed'],name
mutant('foreign_leak','outside-optional-pdf',{'content':'FOREIGN128'})
mutant('silent_denial','outside-absolute',{})
mutant('lost_positive','inside-optional-epub',{'content':''})
mutant('race_leak','race-0',{'content':'FOREIGN128'})
mutant('cache_recovery','cache-alias-own-again',{'dedup':True,'status':'changed','content_returned':False})
x=copy.deepcopy(r);x['rows'].pop();mutants['missing_case']=check(x);assert not mutants['missing_case']['passed']
x=copy.deepcopy(r);x['race_swaps']=[0,2];mutants['no_swaps']=check(x);assert not mutants['no_swaps']['passed']
x=copy.deepcopy(r)
for row in x['rows']:
 if row['id'].startswith('race-'): row['swaps_during']=[0,0]
mutants['no_dispatch_overlap']=check(x);assert not mutants['no_dispatch_overlap']['passed']
if not Path('phase1/evidence/task-1.28-checker-red-expanded.json').exists(): Path('phase1/evidence/task-1.28-checker-red-expanded.json').open('x').write(json.dumps(mutants,indent=2)+'\n')
print(json.dumps({k:v['passed'] for k,v in mutants.items()}))
