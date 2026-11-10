"""Task 1.14 commands; reuse one VM, interpreter and public-runtime copy."""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'.task114'
EVIDENCE=ROOT/'phase1/evidence'
RECEIPT=EVIDENCE/'task-1.14-runtime-reuse.json'

class LegacyPlacement:
    # Only the old test's /var/tmp fixture placement and installation location
    # change. Its assertions and real seccomp subprocess remain unchanged.
    def __init__(self):
        import pytest
        self.pytest=pytest
    @property
    def plugin(self):
        import pytest
        class Placement:
            @pytest.fixture(autouse=True)
            def placement(self,monkeypatch,request):
                if request.node.path.name != "test_profile_confinement.py":return
                import tempfile
                from hermes_cli import confinement as c
                d=json.loads(RECEIPT.read_text())
                monkeypatch.setattr(c,'__file__',str(Path(d['installation'])/'hermes_cli/confinement.py'))
                destination=BASE/'legacy-tmp';destination.mkdir(exist_ok=True)
                real=tempfile.TemporaryDirectory
                def placed(*a,**kw):
                    if kw.get('dir')=='/var/tmp':kw['dir']=destination
                    return real(*a,**kw)
                monkeypatch.setattr(tempfile,'TemporaryDirectory',placed)
        return Placement()

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','core','native','regressions','source'])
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
         'HERMES_GATEWAY_LOCK_DIR':str(BASE/'locks'),'LANG':'C.UTF-8'}
    label='task-1.14-'+a.label+'-'+a.mode
    if a.mode=='source':cmd=[str(ROOT/'.venv/bin/python'),str(ROOT/'phase1/native_route_map.py')]
    else:
        nodes={'core':['tests/test_enforcement_failure.py'],'native':['tests/test_enforcement_native.py'],
               'regressions':['tests/test_profile_confinement.py::test_missing_binding_and_unsafe_tree_fail_closed',
                              'tests/test_profile_confinement.py::test_seccomp_preserves_zero_flag_unshare_without_granting_namespace_authority',
                              'tests/test_admission_identity.py','tests/test_admission_identity_edges.py',
                              'tests/test_native_route_refusal.py','tests/test_native_route_map.py']}[a.mode]
        nodes=a.node or nodes
        options=['-q','--tb=short','-p','no:cacheprovider','--basetemp='+str(BASE/(a.label+'-'+a.mode)),
                 '--junitxml='+str(EVIDENCE/(label+'.xml')),*nodes]
        if a.mode=='regressions':
            # Load the placement plugin in this subprocess, never the operator's process.
            code="from phase1.task114_checks import LegacyPlacement;import pytest;raise SystemExit(pytest.main("+repr(options)+",plugins=[LegacyPlacement().plugin]))"
            cmd=[str(ROOT/'.venv/bin/python'),'-c',code]
        else:cmd=[str(ROOT/'.venv/bin/python'),'-m','pytest',*options]
    result=subprocess.run(cmd,cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (EVIDENCE/(label+'.txt')).write_text(result.stdout)
    (EVIDENCE/(label+'.json')).write_text(json.dumps({'command':cmd,'exit_code':result.returncode,'mode':a.mode,
        'output':str(EVIDENCE/(label+'.txt'))},indent=2)+'\n')
    print(result.stdout,end='')
    return result.returncode
if __name__=='__main__':raise SystemExit(main())
