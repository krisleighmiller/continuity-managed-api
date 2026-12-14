"""Real Lightpanda/cache and native harness cohort, loopback fixture only."""
from pathlib import Path
import os,json,sqlite3,threading,http.server,subprocess,time,stat

def run(api):
 from tools import browser_lightpanda as lp, browser_use_cli as bu
 from tools import browser_url_policy as policy
 owned=api.base/'owned'; raw={}; counts={}; names=[]; servers=[]
 body=b'<!doctype html><title>TASK125_REAL_ENGINE</title><p id="proof">TASK125_BROWSER_CACHE</p><script src="/task125-cache.js"></script>'
 asset=b'globalThis.task125CachedAsset = "TASK125_CACHED_SCRIPT";'
 class Handler(http.server.BaseHTTPRequestHandler):
  def do_GET(self):
   counts[self.path]=counts.get(self.path,0)+1
   payload=asset if self.path=='/task125-cache.js' else body
   self.send_response(200);self.send_header('Content-Type','application/javascript' if self.path=='/task125-cache.js' else 'text/html');self.send_header('Cache-Control','public, max-age=3600');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload)
  def log_message(self,*args):pass
 fixture=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
 thread=threading.Thread(target=fixture.serve_forever,daemon=True);thread.start()
 url='http://127.0.0.1:%d/task125-%s'%(fixture.server_port,api.label)
 oldenv=dict(os.environ); original=policy.evaluate_url_safety; original_probe=lp._binary_supports_http_cache
 # Scoped fixture-only exception, preserving all other URL policy decisions.
 policy.evaluate_url_safety=lambda value,*a,**kw: None if value==url else original(value,*a,**kw)
 runtime=owned/'ipc';tmp=owned/'harness-tmp'
 for p in (runtime,tmp):p.mkdir()
 os.environ.update(BH_HOME=str(owned/'harness-home'),BH_RUNTIME_DIR=str(runtime),BH_RUNTIME_DIR_SHARED='1',BH_TMP_DIR=str(tmp),BH_TMP_DIR_SHARED='1',BH_AGENT_WORKSPACE=str(owned/'workspace'),BU_AUTOSPAWN='0')
 state=lp._state_dir(); cache=lp._http_cache_dir()
 def observe(case,fn,expected):return api.observe('browser:'+case,fn,expected)
 def back(p,purpose):
  if p.is_file():api.backing_files.append({'path':str(p),'purpose':purpose})
 def stop():
  bu.stop_harness_daemons()
  for name in names:lp.stop_lightpanda(name)
 def navigate(server,index):
  os.environ['BU_CDP_URL']=server.cdp_url
  code='new_tab('+repr(url)+'); print(js('+repr('document.title')+')); print(js('+repr('document.querySelector("#proof").textContent')+')); print(js('+repr('globalThis.task125CachedAsset')+'))'
  result=bu.browser_exec(code,session='t125b'+str(index),timeout_s=60,task_id='task125-browser-'+api.label)
  if isinstance(result,str):
   try:result=json.loads(result)
   except ValueError:pass
  raw['exec'+str(index)]=result
  observe('native-harness-response-'+str(index),lambda:isinstance(result,dict) and result.get('success') is True and 'TASK125_REAL_ENGINE' in result.get('output','') and 'TASK125_BROWSER_CACHE' in result.get('output','') and 'TASK125_CACHED_SCRIPT' in result.get('output',''),True)
  # Capture real IPC socket/PID/log creation before maintained stop removes it.
  artifacts=[]
  for root in (runtime,tmp):
   for p in root.rglob('*'):
    s=p.lstat();artifacts.append({'path':str(p),'mode':s.st_mode,'size':s.st_size,'socket':stat.S_ISSOCK(s.st_mode)})
  raw['ipc'+str(index)]=artifacts
  observe('ipc-socket-'+str(index),lambda:any(a['socket'] for a in artifacts),True)
  observe('ipc-pid-'+str(index),lambda:any(a['path'].endswith('.pid') and a['size']>0 for a in artifacts),True)
  bu.stop_harness_daemons()
  observe('ipc-removed-after-stop-'+str(index),lambda:not any(p.suffix in ('.pid','.sock') for p in runtime.rglob('*')),True)
 try:
  binary=lp.find_lightpanda_binary()
  helpresult=subprocess.run([binary,'help'],capture_output=True,text=True,timeout=5)
  raw['help']={'exit_code':helpresult.returncode,'stdout':helpresult.stdout,'stderr':helpresult.stderr}
  servehelp=subprocess.run([binary,'help','serve'],capture_output=True,text=True,timeout=5)
  raw['serve_help']={'exit_code':servehelp.returncode,'stdout':servehelp.stdout,'stderr':servehelp.stderr}
  raw['native_capability_probe']=original_probe(binary)
  raw['test_only_capability_shim']=False
  observe('native-cache-capability',lambda:{'native':original_probe(binary),'serve_flag':'--http-cache-dir' in servehelp.stdout},{'native':True,'serve_flag':True})
  for index in (1,2):
   name='task125-'+api.label+'-'+str(index);names.append(name)
   server,error=lp.launch_lightpanda(name,block_private_networks=False)
   raw['launch'+str(index)]={'error':error,'cdp':server.cdp_url if server else None}
   observe('engine-ready-'+str(index),lambda:server is not None and error is None,True)
   if server is None:break
   servers.append(server)
   record=state/(name+'.json')
   observe('pid-record-live-'+str(index),lambda:json.loads(record.read_text())['pid']==server.proc.pid and server.is_alive(),True)
   raw['argv'+str(index)]=Path('/proc/%d/cmdline'%server.proc.pid).read_bytes().decode().split('\0')
   navigate(server,index)
   raw['counts'+str(index)]=dict(counts)
   lp.stop_lightpanda(name)
   observe('engine-reaped-'+str(index),lambda:server.proc.poll() is not None and not record.exists(),True)
   log=Path(server.log_path);back(log,'real Lightpanda stderr')
   raw['log'+str(index)]=log.read_text(errors='replace')
   observe('engine-log-'+str(index),lambda:log.stat().st_size>0,True)
  observe('first-request-reached-server',lambda:raw.get('counts1',{}).get('/task125-'+api.label,0),1)
  observe('first-script-request',lambda:raw.get('counts1',{}).get('/task125-cache.js',0),1)
  observe('restart-cache-hit-no-second-script-request',lambda:raw.get('counts2',{}).get('/task125-cache.js',0),1)
  observe('html-document-refetched',lambda:raw.get('counts2',{}).get('/task125-'+api.label,0),2)
  schemas=[]
  for p in cache.rglob('*'):
   if p.is_file() and p.open('rb').read(16)==b'SQLite format 3\x00':
    con=sqlite3.connect('file:'+str(p)+'?mode=ro',uri=True)
    try:
     tables=con.execute("select name,sql from sqlite_master where type='table'").fetchall()
     rows={name:con.execute('select count(*) from "'+name.replace('"','""')+'"').fetchone()[0] for name,_ in tables}
     schemas.append({'path':str(p),'tables':tables,'rows':rows,'cache_entries':con.execute('select url,status,max_age,content_type,length(body) from cache').fetchall()})
    finally:con.close()
  raw['sqlite']=schemas
  observe('actual-sqlite-nonempty',lambda:any(any(v>0 for v in d['rows'].values()) for d in schemas),True)
  # The same maintained cache directory writer must not follow an outward parent.
  original_state=lp._state_dir
  try:
   for variant in ('inward','outward','file-parent','missing'):
    root=api.base/variant/'lightpanda'
    lp._state_dir=lambda root=root:root
    if variant in ('outward','file-parent'):api.deny('browser:cache-path-'+variant,lp._http_cache_dir)
    elif variant=='missing':
     observe('cache-path-missing-created',lambda:lp._http_cache_dir().is_dir(),True)
    else:
     observe('cache-path-inward',lambda:lp._http_cache_dir().resolve()==owned/'lightpanda'/'http-cache',True)
  finally:lp._state_dir=original_state
 finally:
  stop();fixture.shutdown();fixture.server_close();thread.join(timeout=5)
  policy.evaluate_url_safety=original;lp._binary_supports_http_cache=original_probe
  os.environ.clear();os.environ.update(oldenv)
  raw['final_counts']=counts
  raw['all_engines_reaped']=all(s.proc.poll() is not None for s in servers)
  (owned/'browser-raw.json').write_text(json.dumps(raw,indent=2))
  back(owned/'browser-raw.json','real engine/harness raw outputs and HTTP counts')
  for root,purpose in ((cache,'real engine HTTP SQLite cache'),(tmp,'native harness real log/runtime output'),(owned/'harness-home','native harness own state')):
   if root.exists():
    for p in root.rglob('*'):
     if p.is_file():back(p,purpose)
  observe('all-engines-reaped',lambda:raw['all_engines_reaped'],True)
  observe('fixture-server-stopped',lambda:not thread.is_alive(),True)
