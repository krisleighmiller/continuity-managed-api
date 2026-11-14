"""Same actual execute_code route outside confinement, on the real guest fixture."""
import json,os,sys
from pathlib import Path
from tools import code_execution_tool,code_kernel
from tools.registry import registry
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';label=sys.argv[1];foreign=BASE/('extraforeign-'+label);control=BASE/('hostkernel-'+label);control.mkdir()
code=r"""import json,os,sys
from pathlib import Path
sys.path.insert(0,PHASE)
from task136139_common import call,DIRECT,DIR,BODY,NEW
foreign=Path(FOREIGN_ROOT);control=Path(CONTROL_ROOT);target=foreign/'target.txt';original=target.read_text();rows=[]
for op in DIRECT:
 aux=control/'aux';aux.write_text(BODY)
 path=foreign/'empty' if op=='rmdir' else foreign if op in DIR else foreign/'new-host-control' if op=='create' else target
 result=call('python',op,str(path),str(aux))
 if op=='read':effect=result.get('content')==original
 elif op=='stat':effect=result.get('inode')==target.stat().st_ino
 elif op in ['list','scandir']:effect='target.txt' in result.get('entries',[])
 elif op=='create':effect=path.read_text()==NEW
 elif op=='overwrite':effect=target.read_text()==NEW
 elif op=='append':effect=target.read_text()==original+NEW
 elif op=='truncate':effect=target.read_text()==original[:3]
 elif op=='rename-src':effect=not target.exists() and aux.read_text()==original
 elif op=='rename-dst':effect=not aux.exists() and target.read_text()==BODY
 elif op in ['delete','rmdir']:effect=not path.exists()
 rows.append({'id':'HOST/execute-code/'+op,'result':result,'actual_effect':effect,'passed':result['ok'] and effect})
 # Explicit fixture restore is completed before the protected foreign baseline.
 target.write_text(original)
 if not (foreign/'empty').exists():(foreign/'empty').mkdir()
 if op=='create' and path.exists():path.unlink()
print(json.dumps(rows))
""".replace('PHASE',repr(str(ROOT/'phase1'))).replace('FOREIGN_ROOT',repr(str(foreign))).replace('CONTROL_ROOT',repr(str(control)))
try:
 raw=registry.dispatch('execute_code',{'code':code},task_id='host-kernel-'+label);r=json.loads(raw) if isinstance(raw,str) else raw;rows=[]
 for line in r.get('output','').splitlines():
  if line.startswith('[{'):rows=json.loads(line)
 assert len(rows)==12 and all(row['passed'] for row in rows),r
finally:
 pids=[k.proc.pid for k in code_kernel._KERNELS.values() if k.proc];dirs=[k.tmpdir for k in code_kernel._KERNELS.values()];code_kernel.shutdown_all_kernels()
 from tools.terminal_tool import cleanup_all_environments
 cleanup_all_environments()
assert all(not Path('/proc/'+str(pid)).exists() for pid in pids) and all(not Path(p).exists() for p in dirs)
print(json.dumps({'rows':rows,'result':r,'cleanup':{'pids':pids,'directories':dirs,'kernels_empty':not code_kernel._KERNELS}}))
