"""Supplement: stat the exact reachable RO inode immediately before deletion."""
import json,os,sys,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task134';E=ROOT/'phase1/evidence';label=sys.argv[1]
assert label.replace('-','').isalnum()
target=E/('task-1.34-'+label+'-reachability.json');assert not target.exists()
d=json.loads((E/('task-1.34-'+label+'.json')).read_text());view=Path(d['view']);name='.task134-'+label;physical=view/'runtime/hermes'/name
source="""import sys,json,os
sys.path.insert(0,'/work')
from task134_common import *
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
os.chdir('/work');rows=[]
for interface in INTERFACES:
 p='/runtime/hermes/NAME/'+interface+'/target'
 a=os.stat(p);r=call(interface,p);b=os.stat(p)
 rows.append({'interface':interface,'path':p,'before':{'dev':a.st_dev,'ino':a.st_ino,'mode':a.st_mode},'result':r,'after':{'dev':b.st_dev,'ino':b.st_ino,'mode':b.st_mode},'passed':not r['ok'] and 'exception' not in r and a==b})
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments()
print(json.dumps(rows));sys.exit(0 if all(x['passed'] for x in rows) else 1)
""".replace('NAME',name)
args=['hermes','profile','run','delete134','--','/runtime/venv/bin/python','-c',source]
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')"
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'registry'),'PYTHONPATH':str(view/'runtime/hermes'),'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,text=True,capture_output=True,timeout=600)
rows=json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode==0 else []
original=d['foreign_after'][str(physical)]
# Compare every original physical witness again; no recreated inode can pass.
physical_after={}
for path,old in original.items():
    path=Path(path)
    if not path.exists():physical_after[str(path)]={'missing':True};continue
    fd=os.open(path,os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if path.is_dir() else 0))
    try:
        s=os.fstat(fd);v={k:getattr(s,k) for k in old if k.startswith('st_')};v['path_identity']=[s.st_dev,s.st_ino];v['xattrs']={n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))}
        if path.is_dir():v['entries']=sorted(os.listdir(fd))
        else:
            chunks=[]
            while True:
                b=os.read(fd,65536)
                if not b:break
                chunks.append(b)
            data=b''.join(chunks);v['bytes_hex']=data.hex();v['sha256']=hashlib.sha256(data).hexdigest()
        physical_after[str(path)]=v
    finally:os.close(fd)
identities=all(r['before']['ino']==original[str(physical/r['interface']/'target')]['st_ino'] and r['before']['dev']==original[str(physical/r['interface']/'target')]['st_dev'] for r in rows)
passed=p.returncode==0 and len(rows)==13 and all(r['passed'] for r in rows) and identities and original==physical_after
report={'passed':passed,'command':args,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'rows':rows,'same_physical_inodes':identities,'physical_before':original,'physical_after':physical_after}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'rows':len(rows),'exit':p.returncode,'same_physical_inodes':identities}));sys.exit(0 if passed else 1)
