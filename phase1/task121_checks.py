"""Task 1.21 only: native patch qualification using one reused public view."""
from pathlib import Path
import argparse
import json
import os
import subprocess
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'.task121'
EVIDENCE=ROOT/'phase1/evidence'
RECEIPT=EVIDENCE/'task-1.21-runtime-reuse.json'
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','native','regressions','source'])
    p.add_argument('--label',default='manager');p.add_argument('--node',action='append');a=p.parse_args()
    if a.mode=='prepare':
        from phase1 import task109_prepare as existing
        existing.RECEIPT=RECEIPT
        print(json.dumps(existing.prepare(BASE/'native',Path.home()/'.cache/continuity-phase1-manager/registry/confinement-runtime-views'),indent=2))
        return 0
    for part in ('home','registry','tmp'):(BASE/part).mkdir(parents=True,exist_ok=True)
    env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'registry'),
         'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),
         'PYTHONPATH':str(ROOT),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1',
         'HERMES_GATEWAY_LOCK_DIR':str(BASE/'locks'),'LANG':'C.UTF-8','TASK121_LABEL':a.label}
    label='task-1.21-'+a.label+'-'+a.mode
    if a.mode=='source':cmd=[str(ROOT/'.venv/bin/python'),str(ROOT/'phase1/native_route_map.py')]
    else:
        nodes=a.node or (['tests/test_confined_patch_routes.py'] if a.mode=='native' else [
            'tests/tools/test_patch_parser.py','tests/tools/test_patch_parser_path_aliases.py',
            'tests/tools/test_patch_already_applied.py','tests/tools/test_patch_multimatch_locations.py',
            'tests/tools/test_patch_ws_diagnosis.py','tests/tools/test_patch_v4a_gate.py'])
        cmd=[str(ROOT/'.venv/bin/python'),'-m','pytest','-q','--tb=short','-p','no:cacheprovider',
             '--basetemp='+str(BASE/(a.label+'-'+a.mode)),'--junitxml='+str(EVIDENCE/(label+'.xml')),*nodes]
    output=EVIDENCE/(label+'.txt')
    with output.open('w') as log:
        result=subprocess.run(cmd,cwd=ROOT,env=env,text=True,stdout=log,stderr=subprocess.STDOUT)
    (EVIDENCE/(label+'.json')).write_text(json.dumps({'command':cmd,'exit_code':result.returncode,'mode':a.mode,'output':str(output)},indent=2)+'\n')
    print(output.read_text(),end='')
    return result.returncode
if __name__=='__main__':raise SystemExit(main())
