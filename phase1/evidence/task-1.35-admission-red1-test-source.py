"""Task1.35 admission resource regression; child-only descriptor limit."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

pytestmark = pytest.mark.platforms("linux")
ROOT = Path(__file__).resolve().parents[2]


def test_admission_wide_tree_with_small_descriptor_budget(tmp_path):
    tree = tmp_path / "wide"
    tree.mkdir()
    for index in range(128):
        child = tree / str(index) / "child"
        child.mkdir(parents=True)
        (child / "payload").write_bytes(b"OWN ADMISSION CONTROL")
    script = r"""import json,os,resource,sys,traceback
from pathlib import Path
sys.path.insert(0,sys.argv[2])
from hermes_cli.confinement import _validate_tree
root=Path(sys.argv[1]);expected=root.stat();hard=resource.getrlimit(resource.RLIMIT_NOFILE)[1]
resource.setrlimit(resource.RLIMIT_NOFILE,(64,hard));before=len(os.listdir('/proc/self/fd'))
try:
 for repeat in range(3):
  actual=_validate_tree(root)
  assert (actual.st_dev,actual.st_ino)==(expected.st_dev,expected.st_ino)
  assert len(os.listdir('/proc/self/fd'))==before
 print(json.dumps({'passed':True,'soft_limit':64,'repeats':3,'fds_before':before,'fds_after':len(os.listdir('/proc/self/fd'))}))
except Exception as exc:
 print(json.dumps({'passed':False,'errno':getattr(exc,'errno',None),'error':str(exc),'soft_limit':64}));traceback.print_exc();raise
"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    result = subprocess.run([sys.executable, "-c", script, str(tree), str(ROOT)], cwd=ROOT,
                            env=env, capture_output=True, text=True, timeout=90)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout.strip())
    assert report["passed"] and report["fds_before"] == report["fds_after"]
