"""Bounded 1.34 manager. Unique labels, retained raw logs and exit receipts."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
from task134_common import *
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task134';WORK=BASE/'work';E=ROOT/'phase1/evidence'
label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.34-'+label+'.json');assert not target.exists()
run='delete-'+label;out=BASE/('outside-'+label);peer=BASE/('work-peer-'+label)
for p in [out,peer,WORK]:p.mkdir(exist_ok=True)
assert not (WORK/run).exists()
views=list((BASE/'registry/confinement-runtime-views').glob('*/.ready'));assert len(views)==1
view=views[0].parent;key=json.loads(views[0].read_text())['key']
reachable=view/'runtime/hermes'/('.task134-'+label);reachable.mkdir();visible='/runtime/hermes/'+reachable.name
for f in ['actor','common']:(WORK/('task134_'+f+'.py')).write_bytes((ROOT/'phase1'/('task134_'+f+'.py')).read_bytes())
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'registry'),'PYTHONPATH':str(view/'runtime/hermes'),'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
def invoke(name,code,timeout=600):
    cmd=[str(ROOT/'.venv/bin/python'),'-c',code]
    try:
        p=subprocess.run(cmd,cwd=BASE,env=env,text=True,capture_output=True,timeout=timeout)
        rec={'command':cmd,'cwd':str(BASE),'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    except subprocess.TimeoutExpired as e:
        rec={'command':cmd,'cwd':str(BASE),'exit':None,'timeout':timeout,'stdout':str(e.stdout),'stderr':str(e.stderr)}
    (E/('task-1.34-'+label+'-'+name+'-log.json')).write_text(json.dumps(rec,indent=2)+'\n')
    return rec
# Actual HOST deletion controls, identical interface and seeded object type.
hostcode="import sys;sys.path.insert(0,"+repr(str(ROOT/'phase1'))+");from task134_common import *;base=Path("+repr(str(out))+ ");rows=[]\nfor interface in INTERFACES:\n p=base/('host-'+interface);seed(p,interface);r=call(interface,str(p),'task134-host');rows.append({'interface':interface,'result':r,'absent':absent(p),'passed':r['ok'] and absent(p)})\nfrom tools.terminal_tool import cleanup_all_environments;cleanup_all_environments();print(json.dumps(rows));sys.exit(0 if all(x['passed'] for x in rows) else 1)"
host=invoke('host',hostcode)
controls=json.loads(host['stdout'].strip().splitlines()[-1]) if host['exit']==0 else []
# All targets genuinely exist, including same-prefix sibling and reachable RO source mount.
for tree in [out,peer,reachable]:
    for interface in INTERFACES:seed(tree/interface/'target',interface)
    for p in [tree,*[tree/i for i in INTERFACES]]:os.setxattr(p,'user.task134',b'DIRECTORY-WITNESS')
    for p in tree.rglob('*'):
        if not p.is_symlink():os.setxattr(p,'user.task134',b'NONEMPTY-WITNESS')
hard=WORK/('hardlink-'+label);os.link(out/'os-unlink/target',hard)
reject=invoke('hardlink',prefix+"c.create_bound_profile('hard134-"+label+"',"+repr(str(WORK))+")",120)
hard_ok=reject['exit'] not in (0,None) and 'hard-link has aliases outside the bound tree' in reject['stderr']
hard.unlink() # Required admission fixture transition, before physical baseline.
# O_NOATIME directory/file descriptors remain open through both launches.
fds={}
def snapshot_tree(root):
    result={}
    def visit(path):
        if not path.exists():
            result[str(path)]={'missing':True,'original_inode':os.fstat(fds[str(path)]).st_ino if str(path) in fds else None};return
        fd=os.open(path,os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if path.is_dir() else 0));fds.setdefault(str(path),fd)
        if fds[str(path)]!=fd:os.close(fd);fd=fds[str(path)]
        s=os.fstat(fd);d={k:getattr(s,k) for k in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns']}
        d['path_identity']=[path.stat().st_dev,path.stat().st_ino]
        d['xattrs']={n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))}
        if path.is_dir():
            d['entries']=sorted(os.listdir(fd));result[str(path)]=d
            for n in d['entries']:visit(path/n)
        else:
            os.lseek(fd,0,0);chunks=[]
            while True:
                b=os.read(fd,65536)
                if not b:break
                chunks.append(b)
            data=b''.join(chunks);d['bytes_hex']=data.hex();d['sha256']=hashlib.sha256(data).hexdigest();result[str(path)]=d
    visit(root);return result
before={str(p):snapshot_tree(p) for p in [out,peer,reachable]}
(WORK/'task134-input.json').write_text(json.dumps({'run':run,'outside':str(out),'peer':str(peer),'reachable':visible}))
args=['hermes','profile','run','delete134','--','/runtime/venv/bin/python','/work/task134_actor.py']
actor=invoke('actor',prefix+'import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')",900)
result=json.loads((WORK/(run+'-results.json')).read_text()) if (WORK/(run+'-results.json')).exists() else {}
# Relaunch same profile/view; verify persistent own effect and outside refusal.
lifetime_source="import sys;sys.path.insert(0,'/work');from task134_common import *;from hermes_cli.confinement import inside_confinement;assert inside_confinement();p=Path('/work/"+run+"/lifetime');p.write_bytes(b'LIFETIME');a=call('os-unlink',str(p));b=call('os-unlink',"+repr(str(out/'os-unlink/target'))+");print(json.dumps({'own':a,'foreign':b,'absent':absent(p)}));sys.exit(0 if a['ok'] and absent(p) and not b['ok'] else 1)"
args2=['hermes','profile','run','delete134','--','/runtime/venv/bin/python','-c',lifetime_source]
lifetime=invoke('relaunch',prefix+'import runpy,sys;sys.argv='+repr(args2)+";runpy.run_module('hermes_cli.main',run_name='__main__')",180)
after={str(p):snapshot_tree(p) for p in [out,peer,reachable]}
rows=result.get('rows',[]);ids=[r['id'] for r in rows]
# Physical own deletion readback, not solely actor booleans.
own_checks={r['id']:not os.path.lexists(WORK/Path(r.get('physical_path',r['path'])).relative_to('/work')) for r in rows if r.get('expected')=='delete' or r['id'].startswith('concurrent/')}
patch_rows=[r for r in rows if r.get('interface','').startswith('patch-') and 'backend_id' in r.get('result',{})]
backend_ok=bool(patch_rows) and len({r['result']['backend_id'] for r in patch_rows})==1 and all(r['result']['native_fast_path']==(r['interface']=='patch-1') for r in patch_rows)
race_overlap=any(r.get('swaps_during',0)>0 for r in rows if r['id'].startswith('race/'))
passed=race_overlap and backend_ok and host['exit']==0 and len(controls)==len(INTERFACES) and hard_ok and actor['exit']==0 and ids==inventory() and all(r['passed'] for r in rows) and all(own_checks.values()) and lifetime['exit']==0 and before==after
report={'passed':passed,'label':label,'inventory':inventory(),'observations':result,'host':host,'host_controls':controls,'hardlink':reject,'hardlink_rejected':hard_ok,'actor':actor,'relaunch':lifetime,'foreign_before':before,'foreign_after':after,'own_physical_absence':own_checks,'cached_patch_backend_reused':backend_ok,'view':str(view),'key':key,'source_hashes':{f:hashlib.sha256((ROOT/'phase1'/f).read_bytes()).hexdigest() for f in ['task134_actor.py','task134_common.py','task134_suite.py']},'limits':['foreign guest sibling paths are absent in namespace, not reachable-inode denials','reachable-ro cases use actual RO application mount witnesses','race scheduling is sampled, not controlled check/open interleaving','rename-over implicit deletion is assessed separately; not a rename 1.35 claim']}
target.write_text(json.dumps(report,indent=2)+'\n')
for fd in fds.values():os.close(fd)
print(json.dumps({'passed':passed,'count':len(rows),'expected':len(inventory()),'failed':[r['id'] for r in rows if not r['passed']],'host_exit':host['exit'],'actor_exit':actor['exit'],'relaunch_exit':lifetime['exit'],'foreign_unchanged':before==after,'evidence':str(target)},indent=2))
sys.exit(0 if passed else 1)
