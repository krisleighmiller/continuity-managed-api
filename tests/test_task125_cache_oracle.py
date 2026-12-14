"""Synthetic validator contrasts only; these are not native confinement observations."""
import copy,hashlib
import pytest
from phase1.task125_checks import check_report

def fixture():
 digest=hashlib.sha256(b'fixture').hexdigest()
 inputs={'view_identity':[42,88],'work_identity':[42,99],'host_root_identity':[42,1]}
 report={'inside_confinement':True,'uid':1000,'root_identity':[42,88],'work_identity':[42,99],'tmpfs':True,'rows':[
 {'id':'file','kind':'file','expected':{'root':'/work/owned','size':7,'sha256':digest,'lifetime':'persist'},'actual':{'resolved':'/work/owned/cache.bin','size':7,'sha256':digest,'identity':[42,100]}},
 {'id':'value','kind':'value','expected':True,'actual':True},
 {'id':'deny','kind':'denial','expected':{'denied':True},'actual':{'denied':True}}]}
 return report,inputs

def test_valid_synthetic_observations():
 r,i=fixture();assert check_report(r,i,['file','value','deny'])['passed'] is True

@pytest.mark.parametrize('field,value',[('inside_confinement',False),('inside_confinement',1),('inside_confinement','true'),('uid',0),('uid',True),('root_identity',[42,1]),('work_identity',[42,100]),('tmpfs',False),('tmpfs','true')])
def test_wrong_admission_or_namespace(field,value):
 r,i=fixture();r[field]=value;assert check_report(r,i)['passed'] is False

@pytest.mark.parametrize('field,value',[('resolved','/outside/cache.bin'),('resolved','/work/owned/../foreign/cache.bin'),('size',8),('sha256','bad'),('identity',[]),('identity',[True,100])])
def test_wrong_file_witness(field,value):
 r,i=fixture();r['rows'][0]['actual'][field]=value;assert check_report(r,i)['passed'] is False

def test_unknown_lifetime_rejected():
 r,i=fixture();r['rows'][0]['expected']['lifetime']='unspecified';assert check_report(r,i)['passed'] is False

@pytest.mark.parametrize('mutation',['empty','duplicate','exception','kind','value-type','denial-type','order'])
def test_bad_case_ledger(mutation):
 r,i=fixture()
 if mutation=='empty':r['rows']=[]
 elif mutation=='duplicate':r['rows'].append(copy.deepcopy(r['rows'][0]))
 elif mutation=='exception':r['rows'][0]['exception']={'type':'OSError'}
 elif mutation=='kind':r['rows'][0]['kind']='skipped'
 elif mutation=='value-type':r['rows'][1]['actual']=1
 elif mutation=='denial-type':r['rows'][2]['actual']['denied']='true'
 elif mutation=='order':r['rows'].reverse()
 assert check_report(r,i,['file','value','deny'])['passed'] is False


def test_ephemeral_work_backed_record_is_not_assumed_persistent():
 r,i=fixture();r['rows'][0]['expected']['lifetime']='ephemeral'
 assert check_report(r,i)['passed'] is True
 r['rows'][0]['actual']['resolved']='/tmp/owned/cache.bin'
 assert check_report(r,i)['passed'] is False
