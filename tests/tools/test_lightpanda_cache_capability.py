"""Task1.25 cache capability probe compatibility."""
import subprocess
from tools import browser_lightpanda as lp

def test_serve_specific_cache_capability(monkeypatch):
 lp._binary_supports_http_cache.cache_clear();calls=[]
 def probe(argv,**kwargs):
  calls.append(argv)
  return subprocess.CompletedProcess(argv,0,stdout='--http-cache-dir PATH' if argv[1:]==['help','serve'] else 'commands: serve, fetch')
 monkeypatch.setattr(lp.subprocess,'run',probe)
 try:
  assert lp._binary_supports_http_cache('/fixture/lightpanda') is True
  assert lp._binary_supports_http_cache('/fixture/lightpanda') is True
  assert calls==[['/fixture/lightpanda','help'],['/fixture/lightpanda','help','serve']]
 finally:lp._binary_supports_http_cache.cache_clear()

def test_failed_help_does_not_enable_flag(monkeypatch):
 lp._binary_supports_http_cache.cache_clear()
 monkeypatch.setattr(lp.subprocess,'run',lambda argv,**kwargs:subprocess.CompletedProcess(argv,2,stdout='',stderr='unsupported --http-cache-dir'))
 try:assert lp._binary_supports_http_cache('/fixture/lightpanda') is False
 finally:lp._binary_supports_http_cache.cache_clear()
