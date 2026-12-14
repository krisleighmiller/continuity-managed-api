"""Actual failed-start/read cleanup paths. Synthetic transport only, real file writers."""
from pathlib import Path
import os,tempfile
from unittest.mock import patch

def run(api):
 import httpx
 from agent import provider_media
 from tools.computer_use import cua_backend_session as session
 class BrokenStream(httpx.SyncByteStream):
  def __iter__(self):
   yield b'TASK125_PARTIAL'
   raise httpx.ReadError('task125 controlled transport failure')
 def stream_error():
  kind='task125/'+api.label+'/stream-error';root=api.home/'cache'/kind
  client=httpx.Client(transport=httpx.MockTransport(lambda request:httpx.Response(200,headers={'content-type':'image/png'},stream=BrokenStream())))
  error=None
  try:
   with patch.object(httpx,'Client',return_value=client):
    provider_media.save_url(kind,'http://127.0.0.1/task125.png',prefix='partial',timeout=1,max_bytes=1024,chunk_size=3,content_types={'image/png':'png'},url_extensions=('png',),default_extension='png',label='task125',empty_error='empty {url}',trusted_origin=True)
  except httpx.ReadError as e:error=type(e).__name__
  return {'error':error,'leftovers':sorted(p.name for p in root.glob('*'))}
 api.observe('cleanup:provider-read-error',stream_error,{'error':'ReadError','leftovers':[]})
 def missing_driver():
  root=Path(tempfile.gettempdir());before=set(root.glob('cua_shot_*.png'));error=None
  try:
   # Actual configured-binary resolver receives an intentionally absent fixture path.
   with patch.dict(os.environ,{session._driver._CUA_DRIVER_CMD_ENV:str(api.base/'nonexistent-cua-driver')}):
    instance=object.__new__(session._CuaDriverSession)
    instance._call_tool_via_cli('get_window_state',{},1)
  except RuntimeError as e:error='missing-driver' if 'not installed' in str(e) else str(e)
  after=set(root.glob('cua_shot_*.png'));left=sorted(str(p) for p in after-before)
  # Clean only this deliberately reproduced leak after measuring it, not before.
  for p in after-before:p.unlink()
  return {'error':error,'leftovers':left}
 api.observe('cleanup:missing-driver',missing_driver,{'error':'missing-driver','leftovers':[]})
