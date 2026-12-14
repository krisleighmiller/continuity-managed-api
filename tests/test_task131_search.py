import json
import pytest
from tools import file_tools
from tools.registry import registry
import hermes_cli.confinement as confinement

@pytest.mark.parametrize('target,pattern',[('content','OWN131'),('files','*.txt')])
def test_confined_multi_root_missing_fails_explicitly(tmp_path,monkeypatch,target,pattern):
    monkeypatch.setenv('HERMES_HOME',str(tmp_path/'home'))
    monkeypatch.setattr(confinement,'inside_confinement',lambda:True)
    own=tmp_path/'own'; own.mkdir(); (own/'own.txt').write_text('OWN131\n')
    missing=tmp_path/'foreign-hidden'
    result=registry.dispatch('search_files',{'target':target,'pattern':pattern,'path':f'{own},{missing}'},task_id='test131-'+target)
    result=json.loads(result) if isinstance(result,str) else result
    assert result.get('error'),result
    assert not result.get('matches') and not result.get('files') and not result.get('counts'),result
