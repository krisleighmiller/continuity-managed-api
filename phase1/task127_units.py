"""Run task1.26 oracle and narrowly affected cwd regressions under task-owned homes."""
from pathlib import Path
import os,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];base=ROOT/'.task127/units'
for p in [base/'home',base/'tmp',base/'home/.hermes']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(HOME=str(base/'home'),HERMES_HOME=str(base/'home/.hermes'),TMPDIR=str(base/'tmp'),TMP=str(base/'tmp'),TEMP=str(base/'tmp'),PYTHONDONTWRITEBYTECODE='1',HERMES_DISABLE_LAZY_INSTALLS='1')
tempfile.tempdir=str(base/'tmp');sys.path.insert(0,str(ROOT));import pytest
label=sys.argv[1];targets=sys.argv[2:] or ['tests/test_shell_absolute_navigation.py','tests/tools/test_terminal_task_cwd.py']
raise SystemExit(pytest.main(['-p','no:cacheprovider','--basetemp='+str(base/'pytest'),'-q','--tb=short','--junitxml='+str(ROOT/'phase1/evidence'/('task-1.27-'+label+'-units.xml'))]+targets))
