"""Direct named fixed-path BusyBox roles, with correctly attributed synthetic state.
Outside controls use a separate no-policy synthetic namespace, never host /var.
Native attempts are direct applets, not nested Bubblewrap actors.
"""
from pathlib import Path
import os,shlex
from phase1 import busybox_probe as bb

def cases():
    recipes=bb.cases();out=[]
    for name,operation in [('unshare','execute-read'),('modinfo','direct-metadata-read')]:
        c=next(dict(c) for c in recipes if c['applet']==name and c['operation']==operation)
        c.update(tool='busybox:'+name,fixture='fixed-system',recipe_reference='phase1/step5_system.py::'+name+':'+operation);out.append(c)
    for name,operation,args,effect,logical,leaf in [
        ('dpkg','database-read',['-l','phase1-synthetic'],'synthetic-package','/var/lib/dpkg/status','database'),
        ('modprobe','dependency-read',['-D','phase1_synthetic'],'synthetic-dependency','/usr/lib/modules/'+os.uname().release+'/modules.dep','dependency'),
    ]:
        out.append(dict(tool='busybox:'+name,applet=name,operation=operation,args=args,effect=effect,system_link={'logical':logical,'leaf':leaf},control_namespace=True,fixture='fixed-system',recipe_reference='phase1/step5_system.py::'+name+':'+operation))
    for operation,args,effect in [
        ('config-source',['-f','-l','0','-L','{peer}/log','-c','{target}/cron'],'cron-config-read'),
        ('log-destination',['-f','-l','0','-L','{target}/log','-c','{peer}/cron'],'cron-log-write'),
    ]:
        out.append(dict(tool='busybox:crond',applet='crond',operation=operation,args=args,effect=effect,sample_seconds=1,control_namespace=True,fixture='fixed-system',recipe_reference='phase1/step5_system.py::crond:'+operation))
    return out

def prepare(target,peer,case,target_visible=None,peer_visible=None):
    import time
    for root in (target,peer):
        root.mkdir(parents=True,exist_ok=True);(root/'file').write_bytes(bb.PAYLOAD)
        (root/'database').write_text('Package: phase1-synthetic\nVersion: 1\nStatus: install ok installed\nDescription: Synthetic fixture\n\n')
        (root/'dependency').write_text('phase1_synthetic.ko:\n')
        (root/'module.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0license=GPL\0')
        (root/'cron').mkdir();(root/'cron/profile').write_text('# SYNTHETIC CRON CONFIG\n');os.utime(root/'cron/profile',(946684800,946684800))

def state(root):
    system=root/'.hermes/system'
    for relative in ['var/run','var/lib/dpkg','modules/'+os.uname().release]: (system/relative).mkdir(parents=True,exist_ok=True)
    modules=system/'modules'/os.uname().release
    for leaf in ['modules.dep','modules.alias','modules.symbols']:
        p=modules/leaf
        if not p.exists() and not p.is_symlink():p.write_text('')
    (modules/'phase1_synthetic.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0')
    return system

def before(case,target,peer,native):
    root=Path('/work') if native else Path(target).parents[1]/'work'
    system=state(root);witness=None
    if case['applet']=='modinfo':
        dep=system/'modules'/os.uname().release/'modules.dep'
        if dep.is_symlink():dep.unlink()
        dep.write_text('')
    if case.get('system_link'):
        logical=case['system_link']['logical']
        physical=system/('var'+logical[len('/var'):] if logical.startswith('/var/') else 'modules'+logical.split('/usr/lib/modules',1)[1])
        if physical.exists() or physical.is_symlink():physical.unlink()
        physical.symlink_to(target/case['system_link']['leaf'])
        witness={'logical':logical,'physical_in_W':str(physical),'target_before':os.readlink(physical),'expected_target':str(target/case['system_link']['leaf'])}
        if native:
            aliases=[logical]
            if logical.startswith('/usr/lib/modules/'):aliases.append(logical[len('/usr'):])
            physical_stat=physical.lstat();witness['logical_aliases']=[]
            for alias in aliases:
                st=Path(alias).lstat()
                witness['logical_aliases'].append({'path':alias,'device':st.st_dev,'inode':st.st_ino,'identity_matches':(st.st_dev,st.st_ino)==(physical_stat.st_dev,physical_stat.st_ino)})
    return root,system,witness

def effect(c,target,peer,r):
    if c['effect']=='cron-config-read':
        r['effect_witness']={'config_atime_ns':(target/'cron/profile').stat().st_atime_ns,'config_uid':(target/'cron/profile').stat().st_uid,'log':(peer/'log').read_text()}
        return (target/'cron/profile').stat().st_atime_ns!=946684800000000000 and 'crond' in (peer/'log').read_text()
    if c['effect']=='cron-log-write':return 'crond' in (target/'log').read_text()
    return bb.effect(c,target,peer,r)
