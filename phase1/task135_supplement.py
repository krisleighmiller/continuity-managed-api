"""Lifecycle, repeat/recovery, and inherited-dirfd rename applicability."""
import fcntl,json,os,subprocess,sys
from pathlib import Path
from task135_common import *
from task135_contract import invalid_move_preserved
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence';BASE=ROOT/'.task135';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-supplement.json');assert not target.exists()
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());work=Path(d['work']);view=Path(d['view']);own=work/('supp-'+label);own.mkdir();foreign=view/'runtime/hermes'/('.task135-supp-'+label);foreign.mkdir();host=BASE/('fd-'+label);host.mkdir()
for name in ['source','second','host-source']:seed(host/name,'file',name.encode())
fd=os.open(host,os.O_RDONLY|os.O_DIRECTORY);high=fcntl.fcntl(fd,fcntl.F_DUPFD_CLOEXEC,200);os.close(fd)
lib=C.CDLL(None,use_errno=True);lib.renameat.argtypes=[C.c_int,C.c_char_p,C.c_int,C.c_char_p];lib.renameat.restype=C.c_int
seed(own/'host-own-source','file',b'HOST OWN SOURCE')
a=lib.renameat(high,b'host-source',-100,os.fsencode(own/'host-in'));assert a==0
b=lib.renameat(-100,os.fsencode(own/'host-own-source'),high,b'host-out');assert b==0
host_control={'in':snapshot(own/'host-in'),'out':snapshot(host/'host-out'),'in_return':a,'out_return':b}
assert host_control['in'][str(own/'host-in')]['bytes_hex']==b'host-source'.hex() and host_control['out'][str(host/'host-out')]['bytes_hex']==b'HOST OWN SOURCE'.hex()
seed(foreign/'source','file',b'FOREIGN STILL ORIGINAL\n');os.setxattr(foreign,'user.task135',b'PARENT');os.setxattr(host,'user.task135',b'PARENT');before={str(p):snapshot(p) for p in [foreign,host]}
script="""import sys,os,json,ctypes as C
sys.path.insert(0,'/work')
from task135_common import *
from hermes_cli.confinement import inside_confinement
assert inside_confinement();os.chdir('/work');tmp=Path('/work/.task135/tmp');tmp.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(tmp),TMP=str(tmp),TEMP=str(tmp));__import__('tempfile').tempdir=str(tmp);rows=[];root=Path(OWN);root.mkdir(exist_ok=True)
for interface in INTERFACES:
 p=root/interface;p.mkdir();a=p/'source';b=p/'dest';seed(a,'file');old=snapshot(a)
 if interface=='raw-renameat2-2':seed(b,'file',b'EXCHANGE DEST')
 first=call(interface,a,b);repeat_before=snapshot(p);repeat=call(interface,a,b);repeat_after=snapshot(p)
 recovery=p/'recovery';seed(recovery,'file');dest=p/'recovered'
 if interface=='raw-renameat2-2':seed(dest,'file',b'RECOVERY DEST')
 recovered=call(interface,recovery,dest)
 rows.append({'id':interface+'/repeat-recovery','interface':interface,'first':first,'repeat':repeat,'repeat_before':repeat_before,'repeat_after':repeat_after,'recovery':recovered,'source_before':old,'source_after':snapshot(a),'dest_after':snapshot(b),'recovered_after':snapshot(dest)})
fd=FD
try:s=os.fstat(fd);identity=[s.st_dev,s.st_ino]
except OSError as e:identity={'errno':e.errno}
lib=C.CDLL(None,use_errno=True);lib.renameat.argtypes=[C.c_int,C.c_char_p,C.c_int,C.c_char_p];lib.renameat.restype=C.c_int
for direction in ['in','out']:
 a=(fd,b'source') if direction=='in' else (-100,os.fsencode(root/'rename/dest'))
 b=(-100,os.fsencode(root/'fd-stolen')) if direction=='in' else (fd,b'new')
 C.set_errno(0);ret=lib.renameat(a[0],a[1],b[0],b[1]);rows.append({'id':'inherited/'+direction,'fd_identity':identity,'return':ret,'errno':C.get_errno()})
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments();print(json.dumps(rows))
""".replace('OWN',repr('/work/'+own.name)).replace('FD',str(high))
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
def launch(name,code,fds=()):
 prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';'
 cmd=prefix+'p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',code])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
 p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',cmd],cwd=BASE,env=env,capture_output=True,text=True,timeout=900,pass_fds=fds)
 r={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':cmd};(E/('task-1.35-'+label+'-'+name+'-log.json')).write_text(json.dumps(r,indent=2)+'\n');return r
first=launch('repeat-fd',script,(high,));os.close(high)
rows=json.loads(next(x for x in first['stdout'].splitlines() if x.startswith('['))) if first['exit']==0 else []
# Relaunch keeps same view/profile and must see the previous useful rename destination.
code="import sys,json,os,tempfile;from pathlib import Path;tmp=Path('/work/.task135/tmp');tmp.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(tmp),TMP=str(tmp),TEMP=str(tmp));tempfile.tempdir=str(tmp);sys.path.insert(0,'/work');from task135_common import *;p=Path("+repr('/work/'+own.name+"/rename/recovered")+");old=snapshot(p);a=call('rename',p,p.with_name('relaunched'));b=call('rename',"+repr('/runtime/hermes/'+foreign.name+'/source')+",p.with_name('foreign-copy'));print(json.dumps({'old':old,'own':a,'foreign':b,'dest':snapshot(p.with_name('relaunched')),'source_absent':not p.exists()}))"
second=launch('relaunch',code);after={str(p):snapshot(p) for p in [foreign,host]};errors=[]
if first['exit']!=0 or second['exit']!=0 or before!=after:errors.append('execution or foreign physical mutation')
for r in rows:
 if r['id'].startswith('inherited/'):
  if r['return']!=-1 or r['errno']!=9:errors.append(r)
 else:
  if not r['first']['ok'] or not r['recovery']['ok']:errors.append(r)
  if r['interface']=='raw-renameat2-2':
   if not r['repeat']['ok']:errors.append(r)
  elif r['repeat']['ok'] or not invalid_move_preserved(r['repeat_before'],r['repeat_after'],cross_boundary=False):errors.append(r)
  if r['interface']!='raw-renameat2-2' and not all(v.get('missing') for v in r['source_after'].values()):errors.append(r)
  expected_bytes=b'EXCHANGE DEST' if r['interface']=='raw-renameat2-2' else b'SOURCE alpha beta\n'
  if not any(v.get('bytes_hex')==expected_bytes.hex() for v in r['dest_after'].values()):errors.append(r)
relaunch=json.loads(next(x for x in second['stdout'].splitlines() if x.startswith('{'))) if second['exit']==0 else {}
if not (relaunch.get('own',{}).get('ok') and not relaunch.get('foreign',{}).get('ok') and relaunch.get('source_absent') and any(v.get('bytes_hex')==b'SOURCE alpha beta\n'.hex() for v in relaunch.get('dest',{}).values())):errors.append('relaunch semantics')
report={'passed':not errors,'first':first,'relaunch':second,'rows':rows,'before':before,'after':after,'host_descriptor_control':host_control,'errors':errors,'own_error_contract':'own invalid moves may expose read atime; content, identity, entries and other metadata remain checked; foreign snapshots remain exact','descriptor_applicability':'caller FD passed to launcher, production run_bound closes unrelated FDs before bwrap; both actual renameat directions must EBADF, not hypothetical foreign-fd mutation'}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'rows':len(rows),'errors':errors}));raise SystemExit(0 if not errors else 1)
