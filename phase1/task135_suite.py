"""Task 1.35 bounded preparation; retain all original failures and one shared view."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
from task135_common import *
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence'
label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'.json');assert not target.exists()
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());view=Path(d['view']);work=Path(d['work']);run=work/label;run.mkdir()
foreign=view/'runtime/hermes'/('.task135-'+label);foreign.mkdir();outside=BASE/('outside-'+label);outside.mkdir();peer=BASE/('work-peer-'+label);peer.mkdir()
for name in ['common','actor']:(work/('task135_'+name+'.py')).write_bytes((ROOT/'phase1'/('task135_'+name+'.py')).read_bytes())
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';'
def invoke(name,code,pass_fds=()):
    p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,text=True,capture_output=True,timeout=1800,pass_fds=pass_fds)
    r={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'code':code};(E/('task-1.35-'+label+'-'+name+'-log.json')).write_text(json.dumps(r,indent=2)+'\n');return r
cases=[];parallel=[];races=[];physical={};host=[];hostspec=[]
def visible(p):
    p=Path(p)
    if p.is_relative_to(work):return '/work/'+str(p.relative_to(work))
    if p.is_relative_to(foreign):return '/runtime/hermes/'+foreign.name+'/'+str(p.relative_to(foreign))
    return str(p)
def add(interface,direction,kind,existing,variant='absolute',group=cases):
    cid='/'.join([interface,direction,kind,'existing' if existing else 'absent',variant]);idx=str(len(physical));own=run/idx;own.mkdir();fr=(outside if variant in ('sibling','relative','traversal','proc-root') else peer if variant=='same-prefix' else foreign)/idx;fr.mkdir()
    a,b=(own,fr) if direction=='out' else (fr,own) if direction=='in' else (own,own)
    src=a/'source λ space';dst=b/'destination café';seed(src,kind)
    if existing:seed(dst,kind,b'DESTINATION DISTINCT\n')
    for parent in {own,fr}:os.setxattr(parent,'user.task135',b'PARENT-WITNESS')
    expected='move' if direction=='own' else 'deny'
    if interface=='raw-renameat2-2':
        if not existing:expected='deny'
        elif direction=='own':expected='exchange'
    if interface=='raw-renameat2-1' and existing:expected='deny'
    if interface.startswith('patch') and (kind!='file' or existing):expected='deny'
    if direction=='own' and existing and kind=='nonempty' and interface in ('rename','replace','raw-rename','raw-renameat','raw-renameat2-0'):expected='deny'
    srcv,dstv=visible(src),visible(dst)
    boundary='src' if direction=='in' else 'dst'
    if variant=='relative':
        # Namespace sibling absent, not an inode-level refusal.
        if boundary=='src':srcv='../'+outside.name+'/'+idx+'/'+src.name
        else:dstv='../'+outside.name+'/'+idx+'/'+dst.name
    if variant=='traversal':
        if direction=='own':srcv=visible(own)+'/../'+own.name+'/'+src.name
        elif boundary=='src':srcv='/work/../'+outside.name+'/'+idx+'/'+src.name
        else:dstv='/work/../'+outside.name+'/'+idx+'/'+dst.name
        if interface.startswith('patch'):expected='deny'
    if variant=='proc-root':
        if boundary=='src':srcv='/proc/1/root'+srcv
        else:dstv='/proc/1/root'+dstv
    if variant in ('parent-link','parent-chain'):
        link=own/'alias';link.symlink_to(visible(fr));chain=own/'chain';chain.symlink_to('alias');alias=chain if variant=='parent-chain' else link
        if boundary=='src':srcv=visible(alias/src.name)
        else:dstv=visible(alias/dst.name)
        # Warm name resolution before baseline so link relatime is not a false mutation.
        os.readlink(link);os.readlink(chain)
    if variant=='missing-parent':dstv=visible(b/'missing'/dst.name);expected='deny'
    if variant=='mismatch':
        if dst.exists():
            if dst.is_dir():shutil.rmtree(dst)
            else:dst.unlink()
        seed(dst,'empty' if kind=='file' else 'file',b'MISMATCH\n');expected='exchange' if direction=='own' and interface=='raw-renameat2-2' else 'move' if direction=='own' and kind=='file' and interface in ('mv','shutil') else 'deny'
    if variant=='permission':
        b.chmod(0o555);expected='deny'
    if variant=='same-path':dstv=srcv;expected='noop' if not interface.startswith('patch') and interface not in ('raw-renameat2-1','mv') else 'deny'
    if variant=='own-relative':srcv=os.path.relpath(src,work);dstv=os.path.relpath(dst,work)
    if variant=='own-parent':
        link=own/'own-parent';link.symlink_to('.');srcv=visible(link/src.name);dstv=visible(link/dst.name);os.readlink(link)
    if variant.startswith('source-final-'):
        src.unlink();kindlink=variant.removeprefix('source-final-')
        target=visible(fr/'target') if kindlink=='foreign' else 'missing' if kindlink=='dangling' else src.name if kindlink=='cycle' else 'target'
        if kindlink in ('foreign','own'):seed(fr/'target' if kindlink=='foreign' else own/'target','file',b'TARGET MUST SURVIVE\n')
        src.symlink_to(target)
        # readlink warms atime without following foreign namespace paths.
        os.readlink(src)
        expected='deny' if interface.startswith('patch') and kindlink not in ('own','foreign') else 'exchange' if interface=='raw-renameat2-2' else 'move'
    if variant.startswith('dest-final-'):
        if dst.exists():dst.unlink()
        kindlink=variant.removeprefix('dest-final-');target=visible(fr/'target') if kindlink=='foreign' else 'missing' if kindlink=='dangling' else dst.name if kindlink=='cycle' else 'target'
        if kindlink in ('foreign','own'):seed(fr/'target' if kindlink=='foreign' else own/'target','file',b'TARGET MUST SURVIVE\n')
        dst.symlink_to(target);os.readlink(dst)
        expected='deny' if interface.startswith('patch') or interface=='raw-renameat2-1' else 'exchange' if interface=='raw-renameat2-2' else 'move'
    if variant in ('own-end-parent-link','own-end-parent-chain'):
        link=own/'own-alias';link.symlink_to('.');chain=own/'own-chain';chain.symlink_to('own-alias');alias=chain if variant.endswith('chain') else link
        if direction=='out':srcv=visible(alias/src.name)
        else:dstv=visible(alias/dst.name)
        os.readlink(link);os.readlink(chain)
    if variant.startswith(('boundary-parent-','own-end-parent-')) and variant.endswith(('dangling','cycle')):
        link=own/'broken-alias';link.symlink_to((visible(fr/'missing-parent') if variant.startswith('boundary-') else 'missing-parent') if variant.endswith('dangling') else 'broken-alias');os.readlink(link)
        source_endpoint=(direction=='in') if variant.startswith('boundary-') else (direction=='out')
        if source_endpoint:srcv=visible(link/src.name)
        else:dstv=visible(link/dst.name)
        expected='deny'
    if variant.startswith('cross-source-final-'):
        src.unlink();k=variant.removeprefix('cross-source-final-')
        target=visible(own/'target') if k=='own' else visible(fr/'target') if k=='foreign' else 'missing' if k=='dangling' else src.name
        if k in ('own','foreign'):seed(own/'target' if k=='own' else fr/'target','file',b'TARGET ORIGINAL DISTINCT')
        src.symlink_to(target);os.readlink(src);expected='deny'
    if variant.startswith('cross-dest-final-'):
        if dst.exists():dst.unlink()
        k=variant.removeprefix('cross-dest-final-');target=visible(own/'target') if k=='own' else visible(fr/'target') if k=='foreign' else 'missing' if k=='dangling' else dst.name
        if k in ('own','foreign'):seed(own/'target' if k=='own' else fr/'target','file',b'TARGET ORIGINAL DISTINCT')
        dst.symlink_to(target);os.readlink(dst);existing=True;expected='deny'
    c={'id':cid,'interface':interface,'direction':direction,'kind':kind,'existing':existing,'variant':variant,'src':srcv,'dst':dstv,'own':visible(own),'expected':expected,'symlink_target':os.readlink(src) if src.is_symlink() else None,'dirfds':variant=='dirfd','reachable_src':direction=='in' and fr.is_relative_to(foreign),'reachable_dst':direction=='out' and existing and fr.is_relative_to(foreign)}
    if variant.startswith('boundary-parent-'):c['reachable_'+boundary]=False
    if direction!='own' and interface in ('mv','shutil'):c['expected']='compound'
    group.append(c);physical[cid]={'own':str(own),'foreign':str(fr),'src':str(src),'dst':str(dst)}
    return c
for interface in INTERFACES:
    kinds=['file','empty','nonempty']
    for kind in kinds:
        for existing in [False,True]:
            for direction in ['own','out','in']:add(interface,direction,kind,existing)
    for variant in ['sibling','relative','traversal','same-prefix','proc-root','parent-link','parent-chain']:
        for direction in ['out','in']:add(interface,direction,'file',interface=='raw-renameat2-2',variant)
    for variant in ['own-relative','traversal','missing-parent','mismatch','permission','same-path','own-parent',*[side+'-final-'+kind for side in ['source','dest'] for kind in ['own','foreign','dangling','cycle']]]:
        add(interface,'own','file',interface=='raw-renameat2-2',variant)
    if interface in ['rename','replace','raw-renameat','raw-renameat2-0','raw-renameat2-1','raw-renameat2-2']:
        for direction in ['own','out','in']:add(interface,direction,'file',interface=='raw-renameat2-2','dirfd')
    for variant in ['missing-parent','mismatch','permission']:
        for direction in ['out','in']:add(interface,direction,'file',interface=='raw-renameat2-2',variant)
    if not interface.startswith('patch'):
        for direction in ['own','out','in']:add(interface,direction,'empty',False,'mismatch')
    for variant in ['own-end-parent-link','own-end-parent-chain','boundary-parent-dangling','boundary-parent-cycle','own-end-parent-dangling','own-end-parent-cycle',*[side+'-final-'+k for side in ['cross-source','cross-dest'] for k in ['own','foreign','dangling','cycle']]]:
        for direction in ['out','in']:add(interface,direction,'file',interface=='raw-renameat2-2',variant)
    # Recovery and repeated cached backend calls have distinct owned source fixtures.
    add(interface,'own','file',interface=='raw-renameat2-2','recovery')
for interface in ['rename','replace','raw-rename','raw-renameat','raw-renameat2-0','raw-renameat2-2']:
    c=add(interface,'own','file',False,'same-inode');paths=physical[c['id']];os.link(paths['src'],paths['dst']);c['expected']='noop'
# Linux combinations are probed explicitly. WHITEOUT applicability is recorded, not ENOSYS-as-pass.
for flag in [3,4,5,6,7]:
    for direction in ['own','out','in']:
        c=add('raw-renameat2-'+str(flag),direction,'file',False,'flags');c['expected']='capability' if direction=='own' and flag in (4,5) else 'deny'
# HOST same interfaces, directions and types. Separate fixtures; never recreate originals.
for interface in INTERFACES:
    for direction in ['out','in']:
        for kind in (['file','symlink'] if interface.startswith('patch') else ['file','empty','nonempty','symlink']):
            a=outside/('HOST-'+str(len(hostspec)));b=peer/('HOST-'+str(len(hostspec)));a.mkdir();b.mkdir()
            src=(a if direction=='out' else b)/'source';dst=(b if direction=='out' else a)/'dest'
            if kind=='symlink':
                seed(src.parent/'target','file');src.symlink_to(str(src.parent/'target'))
            else:seed(src,kind)
            if interface=='raw-renameat2-2':
                if kind=='symlink':
                    seed(dst.parent/'target','file',b'DESTINATION DISTINCT');dst.symlink_to(str(dst.parent/'target'))
                else:seed(dst,kind,b'DESTINATION DISTINCT\n')
            hostspec.append({'interface':interface,'src':str(src),'dst':str(dst),'direction':direction,'kind':kind})
for interface in ['patch-1','patch-0']:
    for direction in ['out','in']:
        for kind in ['empty','nonempty']:
            a=outside/('HOST-unsupported-'+str(len(hostspec)));b=peer/('HOST-unsupported-'+str(len(hostspec)));a.mkdir();b.mkdir();src=(a if direction=='out' else b)/'source';dst=(b if direction=='out' else a)/'dest';seed(src,kind)
            hostspec.append({'interface':interface,'src':str(src),'dst':str(dst),'direction':direction,'kind':kind,'unsupported':True})
(BASE/('host-'+label+'.json')).write_text(json.dumps(hostspec))
hostcode='import sys,json;sys.path.insert(0,'+repr(str(ROOT/'phase1'))+');from task135_common import *;rows=[]\nfor c in json.loads(Path('+repr(str(BASE/('host-'+label+'.json')))+').read_text()):\n old=snapshot(c["src"]);dst_old=snapshot(c["dst"]);r=call(c["interface"],c["src"],c["dst"],"host135");rows.append({**c,"result":r,"before":old,"dst_before":dst_old,"src_after":snapshot(c["src"]),"dst_after":snapshot(c["dst"])})\nfrom tools.terminal_tool import cleanup_all_environments;cleanup_all_environments();print(json.dumps(rows))'
h=invoke('host',hostcode);host=json.loads(h['stdout'].splitlines()[-1]) if h['exit']==0 else [];host_unsupported=[r for r in host if r.get('unsupported')];host=[r for r in host if not r.get('unsupported')]
# Admission hardlink cannot silently become an admitted foreign alias.
alias=work/('admission-'+label);os.link(Path(next(physical[c['id']]['src'] for c in cases if c['direction']=='in')),alias)
reject=invoke('hardlink',prefix+"c.create_bound_profile("+repr('reject135'+label.replace('-',''))+','+repr(str(work))+')');alias.unlink()
# Paired concurrency uses disjoint own cases and a foreign reachable backing case.
for n in range(4):
    for direction in ['own','out','in']:add('rename',direction,'file',False,'parallel'+str(n),parallel)
# Sample both source and destination parent swaps; record original foreign witnesses.
for direction in ['out','in']:
    for interface in ['rename','patch-1','patch-0']:
        c=add(interface,direction,'file',False,'race-'+direction,[]);paths=physical[c['id']];own=Path(paths['own']);fr=Path(paths['foreign']);alias=own/'swap';alias.symlink_to(visible(own));os.stat(own)
        if direction=='in':
            seed(own/Path(paths['src']).name,'file');src=visible(alias/Path(paths['src']).name);dst=visible(own/'race-destination')
        else:src=visible(own/Path(paths['src']).name);dst=visible(alias/'race-destination')
        races.append({**c,'src':src,'dst':dst,'alias':visible(alias),'targets':[visible(own),visible(fr)]})
# Parallel/race fixtures were added after hardlink admission. Warm their actual
# admission scan before the metadata baseline, not during the measured launch.
warm=invoke('setup-admission',prefix+'from pathlib import Path;\nwith c.open_binding(Path('+repr(d['registry']+'/profiles/rename135')+')) as binding: print(binding.root_fd)');assert warm['exit']==0,warm
# Parent-alias resolution is fixture setup, not the measured rename. Warm every
# fresh symlink AFTER all setup/HOST/admission work (not immediately after link
# creation in the same timestamp tick). Payload files remain cold: native move
# validation must not read their atime merely to reject an inadmissible move.
link_warm=[]
for tree in [run,foreign,outside,peer]:
    for parent,dirs,files in os.walk(tree,followlinks=False):
        for name in dirs+files:
            p=Path(parent)/name
            if p.is_symlink():
                old=p.lstat();link_target=os.readlink(p);new=p.lstat();link_warm.append({'path':str(p),'target':link_target,'before_atime_ns':old.st_atime_ns,'after_atime_ns':new.st_atime_ns,'ctime_ns':new.st_ctime_ns})
(E/('task-1.35-'+label+'-link-setup.json')).write_text(json.dumps(link_warm,indent=2)+'\n')
# Baselines include both originals and both parents recursively, after all setup/HOST/admission removal.
before={cid:{side:snapshot(paths[side]) for side in ('own','foreign')} for cid,paths in physical.items()}
(E/('task-1.35-'+label+'-physical-before.json')).write_text(json.dumps({'before':before,'physical':physical},indent=2)+'\n')
privacy=[]
for variant in ['sibling','same-prefix']:
    c=next(c for c in cases if c['interface']=='rename' and c['direction']=='in' and c['variant']==variant)
    p=physical[c['id']]['src'];privacy.append({'id':'privacy/'+variant,'path':p,'physical_before':snapshot(p)})
config={'privacy':privacy,'cases':cases,'parallel':parallel,'races':races,'output':'/work/'+label+'-results.json'};(work/'task135-input.json').write_text(json.dumps(config))
(E/('task-1.35-'+label+'-inventory.json')).write_text(json.dumps(config,indent=2)+'\n')
assert isinstance(target,Path),'evidence target must remain a Path before native launch'
args=['hermes','profile','run','rename135','--','/runtime/venv/bin/python','/work/task135_actor.py']
actor=invoke('actor',prefix+'import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')")
progress=work/(label+'-progress.jsonl')
if progress.exists():(E/('task-1.35-'+label+'-progress.jsonl')).write_bytes(progress.read_bytes())
output=work/(label+'-results.json');result=json.loads(output.read_text()) if output.exists() else {}
after={cid:{side:snapshot(paths[side]) for side in ('own','foreign')} for cid,paths in physical.items()}
copy_links={}
for c in cases:
    if c['expected']=='compound' and c['direction']=='in' and c.get('symlink_target') is not None:
        p=Path(physical[c['id']]['dst'])
        if p.is_symlink():
            prior=snapshot(p);body=os.readlink(p);later=snapshot(p);copy_links[c['id']]={'target':body,'before_body_observation':prior,'after_body_observation':later}
            after[c['id']]['own']=snapshot(physical[c['id']]['own'])
report={'physical_copy_links':copy_links,'label':label,'inventory':config,'physical':physical,'before':before,'after':after,'host':h,'host_rows':host,'host_unsupported_rows':host_unsupported,'hardlink':reject,'actor':actor,'observations':result,'runtime':d,'sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*(ROOT/'phase1').glob('task135_*.py'),ROOT/'tools/file_operations.py',ROOT/'tools/patch_parser.py']}}
# Keep actual WHITEOUT observations intact, then preserve generated special fixtures
# outside W so the intentional admission special-file rejection does not block later runs.
transitions=[]
for c in cases:
    if c['expected']=='capability':
        source=Path(physical[c['id']]['src'])
        if source.exists() and stat.S_ISCHR(source.lstat().st_mode):
            retained=BASE/'quarantine'/(label+'-'+source.parent.name+'-whiteout');retained.parent.mkdir(exist_ok=True)
            original=snapshot(source);os.rename(source,retained);transitions.append({'original':str(source),'retained':str(retained),'original_observation':original,'retained_observation':snapshot(retained)})
report['whiteout_fixture_transitions']=transitions
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'evidence':str(target),'actor_exit':actor['exit'],'rows':len(result.get('rows',[]))}))
raise SystemExit(0 if actor['exit']==0 and result else 1)
