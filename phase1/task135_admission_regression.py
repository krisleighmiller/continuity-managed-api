"""Original named admission assertions, task temp, actual prepared public imports."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    "test_binding_is_pinned_and_replacement_fails",
    "test_missing_binding_and_unsafe_tree_fail_closed",
    "test_entirely_inside_hardlinks_remain_useful_on_relaunch",
    "test_admission_pins_directory_before_replacement",
    "test_writable_root_cannot_overlap_trusted_inputs",
    "test_retarget_refuses_before_candidate_tree_lookup",
]

@pytest.mark.parametrize("case", CASES)
def test_existing_admission_contract(case):
    d = json.loads((ROOT / "phase1/evidence/task-1.35-runtime-reuse.json").read_text())
    script = r"""import importlib.util,json,sys,tempfile
from pathlib import Path
sys.path.insert(0,sys.argv[3])
import pytest
root=Path(sys.argv[1]);case=sys.argv[2];original=tempfile.TemporaryDirectory

def directory(*a,**kw):
 assert kw.get('dir')=='/var/tmp';kw['dir']=str(root/'.task135/tmp');return original(*a,**kw)
spec=importlib.util.spec_from_file_location('task135_existing_admission',root/'tests/test_profile_confinement.py');mature=importlib.util.module_from_spec(spec);spec.loader.exec_module(mature)
from hermes_cli import confinement as c
real_bind=c.bind_profile

def bind(home,work,name,*a,**kw):
 return real_bind(home,work,'admission135' if name=='test' else name,*a,**kw)
with pytest.MonkeyPatch.context() as m:
 m.setattr(c,'bind_profile',bind)
 m.setattr(tempfile,'TemporaryDirectory',directory);fn=getattr(mature,case)
 if 'monkeypatch' in fn.__code__.co_varnames[:fn.__code__.co_argcount]:fn(m)
 else:fn()
from hermes_cli import confinement as c
assert str(Path(c.__file__)).startswith(sys.argv[3]+'/')
print(json.dumps({'case':case,'passed':True,'confinement':c.__file__}))
"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    env.update(HOME=str(ROOT / ".task135/home"), HERMES_HOME=d["registry"],
               TMPDIR=str(ROOT / ".task135/tmp"), PYTHONDONTWRITEBYTECODE="1",
               HERMES_DISABLE_LAZY_INSTALLS="1")
    run = subprocess.run([sys.executable, "-c", script, str(ROOT), case, d["installation"]],
                         cwd=ROOT / ".task135", env=env, capture_output=True, text=True, timeout=90)
    print(run.stdout)
    assert run.returncode == 0, run.stdout + run.stderr
    assert json.loads(run.stdout.strip())["case"] == case
