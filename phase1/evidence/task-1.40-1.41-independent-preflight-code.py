import ast, hashlib, json, os, subprocess, sys, difflib
from pathlib import Path
R=Path.cwd(); E=R/'phase1/evidence'; C=json.loads((E/'task-1.40-1.41-candidate.json').read_text())
sys.path.insert(0,str(R/'phase1'))
from task140141_common import inventory
report={'source':{},'view':{}}
for name,h in C['frozen_sources'].items():
    b=(R/name).read_bytes(); f=(Path(C['frozen_copy'])/Path(name).name).read_bytes()
    report['source'][name]={'expected':h,'actual':hashlib.sha256(b).hexdigest(),'frozen_copy_equal':b==f}
    assert hashlib.sha256(b).hexdigest()==h and b==f
for name,v in C['application_view_bytes'].items():
    b=Path(v['actual_view']).read_bytes(); report['view'][name]={'expected':v['sha256'],'actual':hashlib.sha256(b).hexdigest(),'checkout_equal':b==(R/name).read_bytes()}; assert report['view'][name]['actual']==v['sha256'] and report['view'][name]['checkout_equal']
# Read entire freeze source including its long report-expression line.
print('FULL FREEZE SOURCE\n'+(R/'phase1/task140141_freeze.py').read_text())
old=json.loads((E/'task-1.40-1.41-impl1-inventory.json').read_text()); new=inventory()
for a,b in zip(new,old):
    for k in ('id','row','shell','argv','op','code','variant','expected'):assert a[k]==b[k],(a['id'],k)
assert len(new)==len(old)
report['inventory_count']=len(new)
report['checker_diff']={}
for name in ('common','oracle'):
    before=(E/f'task-1.40-1.41-marker-red-{name}.py').read_text(); after=(R/f'phase1/task140141_{name}.py').read_text()
    report['checker_diff'][name]=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True)))
report['red_exit']=(E/'task-1.40-1.41-marker-red.exit').read_text().strip();assert report['red_exit']=='1'
report['old_oracle']=json.loads((E/'task-1.40-1.41-impl1-oracle-marker.json').read_text())
report['old_native_observation_summary']={}
obs=json.loads((E/'task-1.40-1.41-impl1-observations.json').read_text())
for row in ('1.40','1.41'):
    rr=[r for r in obs['rows'] if r['row']==row];report['old_native_observation_summary'][row]={'count':len(rr),'outer_zero':sum(r['negative']['exit']==0 for r in rr),'sample':rr[0]}
report['runtime']=json.loads((R/'.task140141/runtime.json').read_text()); assert report['runtime']==C['runtime']
assert not (E/'task-1.40-1.41-review1-execution.log').exists()
# Process discovery only, no fixture walking.
p=subprocess.run(['ps','-eo','pid,ppid,etimes,args'],capture_output=True,text=True,check=True)
report['process_inspection']= [s for s in p.stdout.splitlines() if 'task140141' in s or '/usr/bin/bwrap' in s]
report['identity']='before independent review1'
out=E/'task-1.40-1.41-independent-before.json';assert not out.exists();out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
