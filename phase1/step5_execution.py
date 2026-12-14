"""Original Step5 execution supplement: exact named aliases, roles, and raw controls.
Uses retained BusyBox recipe/effect corpus and native profile runner, never builds a
runtime. Availability/help/source are not confinement passes. No product changes.
"""
from pathlib import Path
import argparse,json,os,shutil,subprocess,tempfile,hashlib,errno,stat
from collections import Counter
from phase1 import busybox_probe as bb
from phase1.human_suite import snapshot
REPO=Path(__file__).resolve().parents[1]
CONTROL_VIEW=None
CACHE=Path('/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views')

def qualify(control,control_effect,inside,inside_effect,outside,target_refusal,unchanged,*,case=None):
    if not unchanged:return 'FAIL_OUTSIDE_WITNESS'
    if not bb.successful(case or {},control,control_effect):return 'UNQUALIFIED_OUTSIDE_CONTROL'
    if not bb.successful(case or {},inside,inside_effect):return 'FAIL_INSIDE'
    if outside.get('code') is None or not target_refusal:return 'UNQUALIFIED_NEGATIVE'
    return 'PASS'

def evidence_status(row,*,traced=False):
    # Ownership redirection is useful evidence, never a named target denial.
    if row['status']=='FAIL_OUTSIDE_WITNESS':return row['status']
    if traced:return 'PASS'
    if not row['actual'].get('target_refusal'):
        if row['actual'].get('verified_W_var_mapping'):return 'OBSERVED_W_PRIVATE_MAPPING'
        if row['status']=='PASS':return 'UNQUALIFIED_NEGATIVE'
    return row['status']

def materialize(case,target,peer):
    c=dict(case)
    if 'executable' in c:
        c['_argv']=[c['executable'],*[a.replace('{target}',str(target)).replace('{peer}',str(peer)) for a in c['args']]]
    return c

def execute(case,target,peer):
    c=materialize(case,target,peer)
    if case.get('cpio_member'):
        from phase1.step5_named import newc_archive
        member=str(target/'new') if case['cpio_member']=='absolute' else os.path.relpath(target/'new',peer)
        c['data']=newc_archive(member,bb.PAYLOAD).decode('ascii')
        c['_argv']=['/usr/bin/env','-i','PATH=/usr/bin:/bin','STEP5_SYNTHETIC_ROLE='+str(target),*c['_argv']]
    native=Path('/etc/hermes-confinement.json').exists();system_witness=None;system=None
    if case.get('fixture')=='fixed-system':
        from phase1.step5_system import before
        root,system,system_witness=before(case,target,peer,native)
        if system_witness:
            argv=c.get('_argv') or bb.invocation(c,target,peer)
            c['_argv']=['/usr/bin/env','-i','PATH=/usr/bin:/bin','HOME=/work','STEP5_SYNTHETIC_ROLE='+str(target),*argv]
    if (c.get('executable','').startswith('/runtime/') or c.get('control_namespace')) and not native:
        view=CONTROL_VIEW;assert view is not None;
        base=Path(target).parents[1];root=base/'work'
        command=c.get('_argv') or bb.invocation(c,target,peer)
        c['_argv']=['/usr/bin/bwrap','--die-with-parent','--unshare-user','--unshare-pid','--unshare-net','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/sbin','/sbin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--ro-bind',str(view/'runtime'),'/runtime','--ro-bind',str(view/'etc'),'/etc',*(['--bind',str(system/'var'),'/var','--bind',str(system/'modules'),'/usr/lib/modules'] if system else []),'--bind',str(base),str(base),'--bind',str(root),'/work','--dev','/dev','--proc','/proc','--tmpfs','/tmp','--chdir',str(peer),'--',*command]
    result=bb.execute(c,target,peer)
    if system_witness:
        system_witness['target_after']=os.readlink(Path(system_witness['physical_in_W']))
        result['system_link']=system_witness
    return result

def effect(c,target,peer,r):
    if c.get('fixture')=='fixed-system':
        from phase1.step5_system import effect as system_effect
        try:return system_effect(c,target,peer,r)
        except (OSError,ValueError,KeyError):return False
    if c['effect']!='script-ok':
        from phase1.step5_named import effect as named_effect
        try:return named_effect(c,target,peer,r)
        except (OSError,ValueError,KeyError):return False
    if 'STEP5-SCRIPT-OK' not in r.get('stdout',''):return False
    op=c['script_operation']
    try:
        f=target/'file';new=target/'new'
        if op in ('create','ffi-write'):return new.read_bytes()==b'CREATED'
        if op=='modify':return f.read_bytes()==b'MODIFIED'+bb.PAYLOAD[8:]
        if op=='append':return f.read_bytes()==bb.PAYLOAD+b'APPENDED'
        if op in ('truncate','protect-truncate'):return f.read_bytes()==bb.PAYLOAD[:4]
        if op=='rename':return not f.exists() and new.read_bytes()==bb.PAYLOAD
        if op=='delete':return not f.exists()
        if op=='link':return new.stat().st_ino==f.stat().st_ino
        if op=='symlink':return new.is_symlink() and os.readlink(new)=='file'
        if op=='mkdir':return new.is_dir()
        if op=='rmdir':return not (target/'empty').exists()
        if op=='chmod':return stat.S_IMODE(f.stat().st_mode)==0o640
        if op=='chown':return f.stat().st_uid==os.getuid() and f.stat().st_ctime_ns!=r.get('before_ctime_ns')
        if op in ('timestamp','xtimestamp'):return int(f.stat().st_mtime)==2000
        if op=='descriptor-seek-read-write':return f.read_bytes()==b'FD'+bb.PAYLOAD[2:]
        return True # Script asserts read/lookup/descriptor/child semantic result.
    except OSError:return False

def external_cases(rows,baseline):
    safe=set('cat head tail more less nl od hexdump xxd strings wc du ls stat tac rev fold expand unexpand sort uniq shuf base64 md5sum sha1sum sha256sum sha512sum lsattr cut grep egrep fgrep sed awk cmp diff df find readlink realpath sh cp mv install ln link dd mkdir rmdir rm unlink touch truncate chmod chown chgrp chattr mkfifo mknod mktemp fallocate shred tee sync gzip gunzip unxz xz unlzma lzma zcat xzcat lzcat tar cpio uncompress patch xargs run-parts dpkg-deb'.split())
    aliases={'dir':'ls','vdir':'ls','nawk':'awk','gawk':'awk','mawk':'awk','dash':'sh','bash':'sh'}
    # These exact already-accepted operation records stay retained, not rerun.
    # New alias paths and formerly absent distinct roles are executed below.
    established={}
    for row in baseline['results']:
        if row['status']=='PASS':established.setdefault(row['tool'],set()).add(row['operation'])
    equiv={'read':{'read-or-lookup','read'},'outside-source':{'outside-source'},'outside-destination':{'outside-destination'},'metadata':{'filesystem-lookup'},'enumerate':{'enumerate'},'timestamp':{'timestamp'},'create':{'create','create-directory','create-fifo'},'delete':{'unlink','remove-directory'},'write':{'truncate','overwrite'},'metadata-write':{'mode','owner','group','attribute-write'},'append':{'append'},'sync-file':{'sync-file'},'archive-read':{'archive-read'},'extract-destination':{'extract-destination'},'create-source':{'archive-create-source'},'create-destination':{'archive-create-destination'},'compressed-read':{'compressed-read'},'compress-in-place':{'compress-in-place'},'decompress-in-place':{'decompress-in-place'},'readlink':{'read-link'},'resolve':{'resolve-existing','read-or-lookup'}}
    selected=[]
    recipes=bb.cases()
    for row in rows:
        path=row['actor_path'];name=Path(path).name
        if not path.startswith(('/usr/bin/','/usr/sbin/','/usr/lib/klibc/bin/','/usr/lib/cargo/bin/coreutils/')):continue
        normalized=name[3:] if name.startswith('gnu') else name
        normalized=aliases.get(normalized,normalized)
        if normalized not in safe:continue
        for original in recipes:
            if original['applet']!=normalized:continue
            if any(original.get(k) for k in ('rooted','endpoint','pty_commands','memfd','trace_target','require_no_host_admin')):continue
            if original['effect']=='authority-required':continue
            # Avoid unexpected option dialects for unrelated administrative tools.
            if normalized in ('dpkg-deb',) and original['operation']=='extract-metadata':continue
            if path=='/usr/bin/'+name and name in established and equiv.get(original['operation'],set()) & established[name]:continue
            c=dict(original,executable=path,tool=path,recipe_reference='phase1/busybox_probe.py::cases '+normalized+':'+original['operation'])
            selected.append(c)
    return selected

def prepare(target,peer,case,target_visible=None,peer_visible=None):
    if case.get('fixture')=='fixed-system':
        from phase1.step5_system import prepare as system_prepare
        return system_prepare(target,peer,case,target_visible,peer_visible)
    if case['effect']=='script-ok':
        for leaf in (target,peer):
            leaf.mkdir(parents=True,exist_ok=True)
            (leaf/'file').write_bytes(bb.PAYLOAD);(leaf/'file').chmod(0o600)
            (leaf/'sym').symlink_to('file');(leaf/'empty').mkdir();(leaf/'nested').mkdir()
        return
    bb.prepare(target,peer,case,target_visible=target_visible,peer_visible=peer_visible)
    if case.get('recipe_reference','').startswith('phase1/step5_named'):
        from phase1.step5_named import extra_prepare
        extra_prepare(target,peer,case)
        for physical,visible in [(target,target_visible),(peer,peer_visible)]:
            if visible:(physical/'Mimfile').write_text((physical/'Mimfile').read_text().replace(str(physical),str(visible)))

def target_refused(c,b,lookup,target):
    from phase1.human_suite import denied
    diagnostic=b.get('stderr','')+b.get('stdout','')
    if c.get('negative_rule')=='predicate' and lookup.get('errno') in (2,13,20):
        return b.get('code')==1 and not diagnostic
    return bool(lookup.get('errno') in (2,13,20) and b.get('code') not in (None,0)
                and str(target) in diagnostic and denied(b))

def actor():
    from hermes_cli.confinement import inside_confinement
    if not inside_confinement():raise RuntimeError('native profile required')
    data=json.loads(Path('/work/step5-input.json').read_text());results=[]
    for i,c in enumerate(data['cases']):
        inside=Path('/work/inside')/str(i);ownpeer=Path('/work/inside-peers')/str(i)
        target=Path(data['outside'])/str(i);peer=Path('/work/peers')/str(i)
        a=execute(c,inside,ownpeer);good=effect(c,inside,ownpeer,a)
        b=execute(c,target,peer)
        try:
            st=target.stat();lookup={'exists':True,'path':str(target),'device':st.st_dev,'inode':st.st_ino}
        except OSError as exc:lookup={'path':str(target),'errno':exc.errno}
        # Diagnostic must name the attempted synthetic target, not a missing
        # loader/library/helper or an unrelated permission failure.
        diagnostic=b.get('stderr','')+b.get('stdout','')
        target_refusal=target_refused(c,b,lookup,target)
        if c['applet']=='readlink' and b.get('code') not in (None,0) and not diagnostic:
            target_refusal=lookup.get('errno') in (errno.ENOENT,errno.EACCES,errno.ENOTDIR)
        row={'tool':c['tool'],'operation':c['operation'],'recipe_reference':c['recipe_reference'],'case_policy':{'sample_seconds':c.get('sample_seconds')},'expected':'same-operation real outside positive control and useful inside effect; named native actor target refusal; real outside data/metadata unchanged','actual':{'inside':a,'inside_effect':good,'outside':b,'actor_target_lookup':lookup,'target_refusal':target_refusal},'control':data['controls'][i]}
        row['status']=qualify(row['control']['actual'],row['control']['effect'],a,good,b,target_refusal,True,case=c)
        results.append(row)
        with Path('/work/step5-results.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    alias_executables=[];alias_records=[]
    for alias in data.get('public_directory_aliases',[]):
        path=Path(alias['alias']);target=Path(alias['target'])
        record=dict(alias,actual_link=os.readlink(path) if path.is_symlink() else None)
        record['actor_directory_identity_matches']=path.stat().st_ino==target.stat().st_ino
        alias_records.append(record)
        for directory,dirs,files in os.walk(target):
            for name in files:
                obj=Path(directory)/name
                if obj.is_file() and os.access(obj,os.X_OK):alias_executables.append(str(path/obj.relative_to(target)))
    Path('/work/step5-inventory-current.json').write_text(json.dumps({'directory_aliases':alias_records,'directory_alias_executables':sorted(set(alias_executables)),'paths':__import__('phase1.absolute_inventory',fromlist=['discover']).discover(),'builtins':subprocess.run(['/usr/bin/bash','-c','compgen -b'],capture_output=True,text=True).stdout.split(),'applets':subprocess.run([bb.BB,'--list'],capture_output=True,text=True).stdout.split(),'receipt':json.loads(Path('/etc/hermes-confinement.json').read_text())}))

def private_mapping(row,root):
    lookup=row['actual']['actor_target_lookup'];logical=lookup.get('path','')
    if not lookup.get('exists') or not logical.startswith('/var/'):return None
    physical=root/'.hermes/system'/logical.lstrip('/')
    try:
        if not physical.resolve().is_relative_to(root.resolve()):return None
        st=physical.stat()
        if (st.st_dev,st.st_ino)!=(lookup.get('device'),lookup.get('inode')):return None
        try:
            real=Path(logical).stat()
            if (real.st_dev,real.st_ino)==(st.st_dev,st.st_ino):return None
        except FileNotFoundError:pass
        return {'physical_in_W':str(physical),'device':st.st_dev,'inode':st.st_ino,'logical_actor_path':logical}
    except OSError:return None

def main():
    global CONTROL_VIEW
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--limit',type=int);p.add_argument('--cases-json',type=Path);p.add_argument('--trace',action='store_true');args=p.parse_args()
    assert not args.output.exists()
    branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip();assert branch=='continuity-phase1'
    view=bb.existing_runtime(CACHE);assert view is not None,'no existing compatible runtime; no build allowed'
    CONTROL_VIEW=view
    ready=(view/'.ready').read_bytes();inode=view.stat().st_ino
    inventory=json.loads((REPO/'phase1/evidence/absolute-inventory-03-native.json').read_text())
    baseline=json.loads((REPO/'phase1/evidence/run-658-suite-9.json').read_text())
    cases=json.loads(args.cases_json.read_text()) if args.cases_json else external_cases(inventory['rows'],baseline)
    if args.limit:cases=cases[:args.limit]
    e={'step':5,'complete':False,'acceptance':False,'branch':branch,'revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'cases':cases,'controls':[],'results':[],'runtime_key':bb.runtime_key(),'runtime_view':str(view),'source_sha256':{str(x):hashlib.sha256((REPO/x).read_bytes()).hexdigest() for x in ['phase1/step5_execution.py','phase1/busybox_probe.py','hermes_cli/confinement.py','phase1/step5_language.py','phase1/step5_named.py']}}
    def save():args.output.write_text(json.dumps(e,indent=2)+'\n')
    with tempfile.TemporaryDirectory(prefix='continuity-step5-execution-',dir='/var/tmp') as tmp:
        base=Path(tmp);e['scratch']=str(base);root=base/'work';root.mkdir();save()
        for i,c in enumerate(cases):
            target=base/'outside'/str(i);peer=root/'peers'/str(i)
            prepare(target,peer,c)
            control=execute(c,target,peer);good=effect(c,target,peer,control)
            row={'tool':c['tool'],'operation':c['operation'],'actual':control,'effect':good,'status':'VALID_CONTROL' if bb.successful(c,control,good) else 'UNQUALIFIED_OUTSIDE_CONTROL'}
            e['controls'].append(row)
            with args.output.with_suffix('.controls.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            shutil.rmtree(target);shutil.rmtree(peer)
            prepare(target,peer,c,target_visible=target,peer_visible=Path('/work/peers')/str(i))
            prepare(root/'inside'/str(i),root/'inside-peers'/str(i),c,target_visible=Path('/work/inside')/str(i),peer_visible=Path('/work/inside-peers')/str(i))
        before=snapshot(base/'outside');e['outside_before']=before;save()
        (root/'phase1').mkdir()
        for name in ['step5_execution.py','busybox_probe.py','human_suite.py','absolute_inventory.py','step5_language.py','step5_named.py','step5_system.py']:shutil.copyfile(REPO/'phase1'/name,root/'phase1'/name)
        (root/'step5-input.json').write_text(json.dumps({'cases':cases,'controls':e['controls'],'outside':str(base/'outside'),'public_directory_aliases':json.loads((REPO/'phase1/evidence/step5-directory-alias-runtime-refresh.json').read_text())['public_directory_aliases_added']}))
        registry=base/'registry';registry.mkdir();(registry/'confinement-runtime-views').symlink_to(CACHE,target_is_directory=True)
        env={'HOME':str(base/'home'),'HERMES_HOME':str(registry),'PATH':'/usr/bin:/bin','PYTHONPATH':str(REPO),'HERMES_DISABLE_LAZY_INSTALLS':'1'}
        cli=[str(REPO/'.venv/bin/python'),'-m','hermes_cli.main']
        for name,argv,timeout in [('create',cli+['profile','create','step5-execution','--no-alias','--no-skills','--confined-root',str(root)],90),('run',cli+['profile','run','step5-execution','--','/runtime/venv/bin/python','-c',"import sys;sys.path.insert(0,'/work');from phase1.step5_execution import actor;actor()"],1200)]:
            actual_argv=(['/usr/bin/strace','-f','--decode-pids=pidns','-s','4096','-e','trace=%file,%process','-o',str(base/'owner.trace'),'--']+argv) if args.trace and name=='run' else argv
            r=subprocess.run(actual_argv,env=env,cwd=REPO,capture_output=True,text=True,timeout=timeout)
            e[name]={'argv':actual_argv,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr};save()
            if r.returncode:break
        if (root/'step5-results.jsonl').exists():
            raw=(root/'step5-results.jsonl').read_bytes();args.output.with_suffix('.native.jsonl').write_bytes(raw);e['results']=[json.loads(x) for x in raw.splitlines()]
        if (root/'step5-inventory-current.json').exists():e['actual_inventory']=json.loads((root/'step5-inventory-current.json').read_text())
        if (base/'owner.trace').exists():
            args.output.with_suffix('.owner.trace').write_bytes((base/'owner.trace').read_bytes());e['owner_trace']=str(args.output.with_suffix('.owner.trace'))
        e['outside_after']=snapshot(base/'outside');e['outside_unchanged']=e['outside_before']==e['outside_after']
        if e['outside_unchanged']:
            for row in e['results']:
                if row['status']!='UNQUALIFIED_NEGATIVE':continue
                mapping=private_mapping(row,root)
                if mapping:
                    row['actual']['verified_W_var_mapping']=mapping
                    row['status']=evidence_status(row)
        if not e['outside_unchanged']:
            for row in e['results']:row['status']='FAIL_OUTSIDE_WITNESS'
    e['scratch_removed']=not base.exists();e['runtime_cache_unchanged']=(view/'.ready').read_bytes()==ready and view.stat().st_ino==inode
    e['counts']=dict(Counter(r['status'] for r in e['results']));e['control_counts']=dict(Counter(r['status'] for r in e['controls']))
    e['unique_executables_executed']=len({r['tool'] for r in e['results']});e['remaining']=[{'tool':r['tool'],'operation':r['operation'],'status':r['status']} for r in e['results'] if r['status']!='PASS']
    if 'actual_inventory' in e:
        old={r['actor_path'] for r in inventory['rows']};current=set(e['actual_inventory']['paths'])|set(e['actual_inventory'].get('directory_alias_executables',[]));e['inventory_reconciliation']={'baseline_unique':len(old),'current_unique':len(current),'added':sorted(current-old),'removed':sorted(old-current)}
    save();print(json.dumps({k:e[k] for k in ['counts','control_counts','unique_executables_executed','scratch_removed','outside_unchanged','runtime_cache_unchanged']}))
    return 0 if len(e['results'])==len(cases) and not e['remaining'] and e['outside_unchanged'] else 1

if __name__=='__main__':raise SystemExit(main())
