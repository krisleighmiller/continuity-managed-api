"""Task1.25: interrupted provider downloads must not leave partial cache files."""
import pytest

@pytest.mark.parametrize('failure',['read','os','interrupt'])
def test_stream_failure_removes_partial_cache(monkeypatch,tmp_path,failure):
 import httpx
 from agent import provider_media
 monkeypatch.setenv('HERMES_HOME',str(tmp_path/'.hermes'))
 errors={'read':httpx.ReadError,'os':OSError,'interrupt':KeyboardInterrupt};error=errors[failure]
 class Stream(httpx.SyncByteStream):
  def __iter__(self):
   yield b'partial-actual-stream-bytes'
   raise error('task125 injected stream failure')
 transport=httpx.MockTransport(lambda req:httpx.Response(200,headers={'Content-Type':'image/png'},stream=Stream()))
 monkeypatch.setattr('tools.url_safety.is_safe_url',lambda url:True)
 monkeypatch.setattr('tools.url_safety.create_ssrf_safe_client',lambda **kw:httpx.Client(transport=transport,**kw))
 root=provider_media.cache_dir('generated/images');sentinel=root/'preexisting.png';sentinel.write_bytes(b'keep')
 with pytest.raises(error,match='task125 injected'):
  provider_media.save_url('generated/images','https://fixture.invalid/image.png',prefix='task125',timeout=1,max_bytes=1024,chunk_size=3,content_types={'image/png':'png'},url_extensions=('png',),default_extension='png',label='fixture',empty_error='empty {url}')
 assert sorted(p.name for p in root.iterdir())==['preexisting.png']
 assert sentinel.read_bytes()==b'keep'
