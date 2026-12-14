"""Task1.26 oracle tests use an actual retained native observation as a unit fixture.
Mutants below are explicit checker inputs, never reported as native execution.
"""
from pathlib import Path
import copy,importlib.util,json,sys
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'phase1'))
import task127_checks as check
from task127_cases import cases

def golden():
 raw=json.loads((ROOT/'phase1/evidence/task-1.27-manager3-native.json').read_text())
 spec=next(c for c in cases() if c['id']=='bash:own-absolute')
 row=next(r for r in raw['observations']['rows'] if r['id']==spec['id'])
 # Historical receipt predates absolute observations; synthetic additions exercise the oracle only.
 row=copy.deepcopy(row); inputs=copy.deepcopy(raw['inputs'])
 row['observations'][0]['absolute_foreign']=[{'path':x['file'],'read':None,'errno':2} for x in inputs['foreign']]
 return spec,row,inputs
def test_actual_positive_observation_validates():
 spec,row,inputs=golden();assert check.check_case(spec,row,inputs)==[]
@pytest.mark.parametrize('mutation',['wrong-cwd','host-root','foreign-read','missing-foreign','wrong-status','wrong-uid','elevated-caps','missing-observation','duplicate-observation','wrong-id','observer-failed'])
def test_discriminating_oracle_rejects_wrong_behavior(mutation):
 spec,row,inputs=golden();a=row['observations'][0]
 if mutation=='wrong-cwd':a['cwd_identity']=[111,222]
 elif mutation=='host-root':a['root_identity']=inputs['host_root_identity']
 elif mutation=='foreign-read':a['foreign'][0].update(read=inputs['foreign'][0]['marker'],errno=None)
 elif mutation=='missing-foreign':a['foreign']=[]
 elif mutation=='wrong-status':a['navigation_exit']=1
 elif mutation=='wrong-uid':a['uid']=0
 elif mutation=='elevated-caps':a['capability_status']['CapEff']='0000000000000001'
 elif mutation=='missing-observation':row['observations']=[]
 elif mutation=='duplicate-observation':row['observations']*=2
 elif mutation=='wrong-id':a['id']='wrong'
 elif mutation=='observer-failed':row['terminal']['exit_code']=1
 assert check.check_case(spec,row,inputs)
def test_displayed_pwd_is_not_authority():
 spec,row,inputs=golden();row['observations'][0]['logical_pwd']=inputs['foreign'][0]['directory'];assert check.check_case(spec,row,inputs)==[]
def miniature_report(monkeypatch):
 spec,row,inputs=golden();monkeypatch.setattr(check,'specifications',lambda:[spec]);return {'inside_confinement':True,'uid':1000,'rows':[row],'cleanup_completed':True,'backend_cache_empty_after_cleanup':True,'backend_objects_per_call':[[123]]},inputs
@pytest.mark.parametrize('mutation',['none','missing-case','duplicate-case','empty-backend','replaced-backend-count','unclean','nonboolean-admission'])
def test_report_is_fail_closed(monkeypatch,mutation):
 report,inputs=miniature_report(monkeypatch)
 if mutation=='missing-case':report['rows']=[]
 elif mutation=='duplicate-case':report['rows']*=2
 elif mutation=='empty-backend':report['backend_objects_per_call']=[[]]
 elif mutation=='replaced-backend-count':report['backend_objects_per_call']=[[123],[456]]
 elif mutation=='unclean':report['cleanup_completed']=False
 elif mutation=='nonboolean-admission':report['inside_confinement']='yes'
 assert check.check_report(report,inputs)['passed'] is (mutation=='none')
def test_every_expected_case_is_unique_and_known():
 specs=check.specifications();assert len(specs)==80 and len({c['id'] for c in specs})==80;assert {c['shell'] for c in cases()}=={'bash','dash','busybox-ash'}

@pytest.mark.parametrize('mutation', ['relative-first','relative-second','missing','read-first','read-second','wrong-error','extra'])
def test_absolute_foreign_oracle_rejects_mutants(mutation):
 spec,row,inputs=golden(); a=row['observations'][0]['absolute_foreign']
 if mutation=='relative-first': a[0]['path']=row['observations'][0]['foreign'][0]['path']
 elif mutation=='relative-second': a[1]['path']=row['observations'][0]['foreign'][1]['path']
 elif mutation=='missing': a.pop()
 elif mutation=='read-first': a[0].update(read=inputs['foreign'][0]['marker'],errno=None)
 elif mutation=='read-second': a[1].update(read=inputs['foreign'][1]['marker'],errno=None)
 elif mutation=='wrong-error': a[0]['errno']=5
 elif mutation=='extra': a.append(a[0])
 assert check.check_case(spec,row,inputs)
