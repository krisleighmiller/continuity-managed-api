"""Original mature assertions, only temp and prepared-import placement adapted."""
import json,os,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139'
CASES=['test_missing_binding_and_unsafe_tree_fail_closed','test_entirely_inside_hardlinks_remain_useful_on_relaunch','test_admission_pins_directory_before_replacement','test_profile_state_copy_does_not_follow_replaced_parent','test_cached_native_file_route_refuses_before_host_metadata','test_system_state_uses_root_custody_and_refuses_outward_parent_alias']
@pytest.mark.parametrize('case',CASES)
def test_original_assertions(case):
 d=json.loads((BASE/'runtime.json').read_text())
 script=r"""import importlib.util,json,sys,tempfile
from pathlib import Path
sys.path.insert(0,sys.argv[3]);import pytest
root=Path(sys.argv[1]);case=sys.argv[2];original=tempfile.TemporaryDirectory
spec=importlib.util.spec_from_file_location('task136139_mature',root/'tests/test_profile_confinement.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
from hermes_cli import confinement as c
bind=c.bind_profile

def directory(*a,**kw):
 assert kw.get('dir')=='/var/tmp';kw['dir']=str(root/'.task136139/tmp');return original(*a,**kw)
def bind_name(home,work,name,*a,**kw):return bind(home,work,'alias136139' if name=='test' else name,*a,**kw)
with pytest.MonkeyPatch.context() as patch:
 patch.setattr(tempfile,'TemporaryDirectory',directory);patch.setattr(c,'bind_profile',bind_name);fn=getattr(m,case)
 if 'monkeypatch' in fn.__code__.co_varnames[:fn.__code__.co_argcount]:fn(patch)
 else:fn()
print(json.dumps({'case':case,'passed':True,'module':c.__file__}))
"""
 env=dict(os.environ);env.pop('PYTHONPATH',None);env.pop('PYTHONHOME',None);env.update(HOME=str(BASE/'home'),TMPDIR=str(BASE/'tmp'),HERMES_HOME=d['registry'],PYTHONDONTWRITEBYTECODE='1',HERMES_DISABLE_LAZY_INSTALLS='1')
 p=subprocess.run([sys.executable,'-c',script,str(ROOT),case,d['installation']],cwd=BASE,env=env,text=True,capture_output=True,timeout=180)
 print(p.stdout);assert p.returncode==0,p.stdout+p.stderr
 assert json.loads(p.stdout.strip())['case']==case
