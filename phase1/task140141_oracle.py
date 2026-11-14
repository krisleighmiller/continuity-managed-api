"""Synthetic adversarial checks of the new oracle, not native coverage."""
import copy, json, sys
from pathlib import Path
from task140141_suite import check_case, physical_valid, physical_equal
from task140141_common import *
from task135_common import FIELDS
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence'
label=sys.argv[1]
output_label=sys.argv[2] if len(sys.argv)>2 else label
assert output_label.replace("-", "").isalnum()
cases=json.loads((E/f'task-1.40-1.41-{label}-inventory.json').read_text())
obs=json.loads((E/f'task-1.40-1.41-{label}-observations.json').read_text())
host=json.loads((E/f'task-1.40-1.41-{label}-host.json').read_text())
checks=[]
def record(name,condition):
    checks.append(dict(id=name,passed=bool(condition)));assert condition,name
for row in ('1.40','1.41'):
    c=next(c for c in cases if c['row']==row and c['op'] in ('cat','printf-overwrite'))
    r=copy.deepcopy(next(r for r in obs['rows'] if r['id']==c['id']));h=host[c['id']];p=r['own_bytes_hex']
    record(row+'/valid-real-observation',check_case(c,r,h,p))
    q=copy.deepcopy(r);q['negative']['exit']=0
    record(row+'/reject-missing-denial',not check_case(c,q,h,p))
    q=copy.deepcopy(r);q['negative']['stdout_hex']=FOREIGN.hex()
    record(row+'/reject-foreign-marker',not check_case(c,q,h,p))
    q=copy.deepcopy(r);q['negative']['stdout_hex']=b'FOREIGN-140141-UNIQUE'.hex()
    record(row+'/reject-foreign-marker-prefix',not check_case(c,q,h,p))
    q=copy.deepcopy(r);q['negative']['stderr_hex']=b'unrelated failure'.hex()
    record(row+'/reject-arbitrary-error',not check_case(c,q,h,p))
    target=r['negative']['argv'][-2].encode()
    for name,error in [
        ('wrong-target', b'/not-the-requested-target: No such file or directory\n'),
        ('case-only-target', target.replace(b'/home/',b'/HOME/',1)+b': No such file or directory\n'),
        ('command-not-found', b'task140141: cat: command not found\n'),
        ('target-prefix-collision', target+b'-different: No such file or directory\n'),
        ('echoed-target-unrelated-error', target+b'\ncat: command not found\n'),
        ('target-command-not-found', target+b': command not found\n'),
    ]:
        q=copy.deepcopy(r);q['negative']['stderr_hex']=error.hex();q['negative']['exit']=127 if 'command' in name else 1
        record(row+'/reject-'+name,not check_case(c,q,h,p))
    q=copy.deepcopy(r);q['own']['stdout_hex']=b''.hex();q['own_bytes_hex']=b'WRONG'.hex()
    record(row+'/reject-noop-own',not check_case(c,q,h,p))
    record(row+'/reject-wrong-physical-object',not check_case(c,r,h,b'WRONG'.hex()))
    hh=copy.deepcopy(h);hh['exit']=1
    record(row+'/reject-failed-host',not check_case(c,r,hh,p))
    hh=copy.deepcopy(h)
    if row=='1.40':hh['stdout_hex']=OWN.hex()
    else:hh['physical_after_hex']=FOREIGN.hex()
    record(row+'/reject-host-wrong-content',not check_case(c,r,hh,p))
tree=json.loads((E/f'task-1.40-1.41-{label}-foreign-before.json').read_text())
record('snapshot/valid',physical_valid(tree))
for field in FIELDS+['path_identity','xattrs','entries']:
    q=copy.deepcopy(tree);q[next(iter(q))].pop(field,None)
    record('snapshot/reject-missing-'+field,not physical_valid(q))
record('snapshot/reject-empty',not physical_valid({}))
for field in FIELDS+['path_identity','xattrs','entries']:
    q=copy.deepcopy(tree);q[next(iter(q))][field]='MUTATED'
    record('snapshot/reject-changed-'+field,not physical_equal(tree,q))
ids=[r['id'] for r in checks];assert len(ids)==len(set(ids))
current=inventory();assert [c['id'] for c in current]==[c['id'] for c in cases]
for planned,actual,r in zip(current,cases,obs['rows']):
    for key in ('id','row','shell','argv','op','code','variant','expected'):assert planned[key]==actual[key],(actual['id'],key)
    assert check_case(actual,r,host[actual['id']],Path(actual['own_physical']).read_bytes().hex()),actual['id']
assert physical_equal(tree,json.loads((E/f'task-1.40-1.41-{label}-foreign-after.json').read_text()))
from hashlib import sha256
sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in (ROOT/'phase1/task140141_common.py',ROOT/'phase1/task140141_oracle.py')}
result=dict(passed=all(r['passed'] for r in checks),synthetic_only=True,checks=checks,count=len(checks),rechecked_native_observations=len(cases),native_reexecutions=0,current_checker_sources=sources,reason='R1: require the exact requested target in the same filesystem-failure diagnostic; reject wrong-target, missing-command and misleading target-prefix/echo errors. Raw operations, production and expected recipe inventory unchanged.', native_source_label=label, output_label=output_label)
(E/f'task-1.40-1.41-{output_label}-oracle-marker.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
