"""Task-local affected regressions; no real runtime materialization or profile launches."""
import os,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'.task123/regressions'
for p in [base/'home',base/'tmp',base/'home/.hermes']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(HOME=str(base/'home'),HERMES_HOME=str(base/'home/.hermes'),TMPDIR=str(base/'tmp'),TMP=str(base/'tmp'),TEMP=str(base/'tmp'),PYTHONDONTWRITEBYTECODE='1',HERMES_DISABLE_LAZY_INSTALLS='1')
tempfile.tempdir=str(base/'tmp');original=tempfile.TemporaryDirectory
def local(*args,**kwargs):
 if kwargs.get('dir')=='/var/tmp':kwargs['dir']=str(base/'tmp')
 return original(*args,**kwargs)
tempfile.TemporaryDirectory=local
sys.path.insert(0,str(ROOT));import pytest
label=sys.argv[1]
targets=sys.argv[2:] or ['tests/test_native_route_map.py','tests/test_runtime_directory_aliases.py','tests/test_profile_confinement.py::test_runtime_recipe_preserves_public_executable_alternatives','tests/test_profile_confinement.py::test_runtime_cache_ignores_git_checkpoint_but_tracks_runtime_source']
raise SystemExit(pytest.main(['-p','no:cacheprovider','--basetemp='+str(base/'pytest'),'-q','--tb=short','--junitxml='+str(ROOT/'phase1/evidence'/('task-1.23-'+label+'-regressions.xml'))]+targets))
