"""Task1.25: own screenshot temp files are reclaimed on every CLI setup failure."""
from pathlib import Path
import json,tempfile,base64
import pytest

@pytest.mark.parametrize('stage',['missing','resolver','environment'])
def test_early_cli_failure_removes_only_own_temp(monkeypatch,tmp_path,stage):
 from tools.computer_use import cua_backend_session as session,cua_backend as backend
 monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
 sentinel=tmp_path/'cua_shot_existing.png';sentinel.write_bytes(b'preserve')
 def fail(*args,**kwargs):raise OSError('task125 setup failure')
 if stage=='missing':monkeypatch.setattr(session._driver,'resolve_cua_driver_cmd',lambda:None)
 elif stage=='resolver':monkeypatch.setattr(session._driver,'resolve_cua_driver_cmd',fail)
 else:
  monkeypatch.setattr(session._driver,'resolve_cua_driver_cmd',lambda:'/fixture/cua-driver')
  monkeypatch.setattr(backend,'cua_driver_child_env',fail)
 instance=object.__new__(session._CuaDriverSession)
 with pytest.raises((OSError,RuntimeError)):
  instance._call_tool_via_cli('get_window_state',{},1)
 assert sorted(p.name for p in tmp_path.glob('cua_shot_*.png'))==['cua_shot_existing.png']
 assert sentinel.read_bytes()==b'preserve'

def test_cli_success_reads_synthetic_peer_bytes_then_removes_temp(monkeypatch,tmp_path):
 from tools.computer_use import cua_backend_session as session,cua_backend as backend
 monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
 monkeypatch.setattr(session._driver,'resolve_cua_driver_cmd',lambda:'/fixture/cua-driver')
 monkeypatch.setattr(backend,'cua_driver_child_env',lambda:{})
 png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
 def peer(cmd,env,name,timeout):
  # Transport stand-in only. Actual CLI routing, disk read and cleanup are exercised.
  args=json.loads(cmd[3]);Path(args['screenshot_out_file']).write_bytes(png)
  return {'screenshot_file_path':args['screenshot_out_file'],'tree_markdown':'fixture'}
 monkeypatch.setattr(session,'_cli_run_json',peer)
 instance=object.__new__(session._CuaDriverSession)
 result=instance._call_tool_via_cli('get_window_state',{},1)
 assert result['images']==[base64.b64encode(png).decode()]
 assert not list(tmp_path.glob('cua_shot_*.png'))

def test_missing_driver_preserves_explicit_caller_output(monkeypatch,tmp_path):
 from tools.computer_use import cua_backend_session as session
 target=tmp_path/'explicit.png';target.write_bytes(b'caller-owned')
 monkeypatch.setattr(session._driver,'resolve_cua_driver_cmd',lambda:None)
 instance=object.__new__(session._CuaDriverSession)
 with pytest.raises(RuntimeError):instance._call_tool_via_cli('get_window_state',{'screenshot_out_file':str(target)},1)
 assert target.read_bytes()==b'caller-owned'
