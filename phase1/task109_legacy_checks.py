"""Run row 1.09's two original checks without /var/tmp or another runtime.

Only test fixture placement/trusted installation location are adapted. The
original test bodies, native binding, helper guards and CLI are exercised.
"""
from pathlib import Path
import json
import os
import tempfile
import pytest
from hermes_cli import confinement as c

ROOT=Path(__file__).resolve().parents[1]
class Placement:
    @pytest.fixture(autouse=True)
    def task_placement(self,monkeypatch):
        receipt=json.loads((ROOT/'phase1/evidence/task-1.09-runtime-reuse.json').read_text())
        # Same-source staged installation, sibling to task-owned W fixtures.
        monkeypatch.setattr(c,'__file__',str(Path(receipt['installation'])/'hermes_cli/confinement.py'))
        real=tempfile.TemporaryDirectory
        destination=ROOT/'.task109/legacy-temp';destination.mkdir(exist_ok=True)
        def placed(*args,**kwargs):
            if kwargs.get('dir')=='/var/tmp':kwargs['dir']=destination
            return real(*args,**kwargs)
        monkeypatch.setattr(tempfile,'TemporaryDirectory',placed)

if __name__=='__main__':
    raise SystemExit(pytest.main(['-q','--tb=short','-p','no:cacheprovider',
        '--basetemp='+str(ROOT/'.task109/legacy-pytest'),
        str(ROOT/'tests/test_profile_confinement.py')+'::test_direct_host_helper_cannot_adopt_bound_profile',
        str(ROOT/'tests/test_profile_confinement.py')+'::test_empty_cli_binding_never_creates_an_ordinary_profile'],plugins=[Placement()]))
