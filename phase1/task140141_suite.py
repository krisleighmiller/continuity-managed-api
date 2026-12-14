"""Executable human-suite runner: HOST first, physical baseline, native actor, checker."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
from task140141_common import *
from task135_common import snapshot, FIELDS
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task140141';E=ROOT/'phase1/evidence'

def write_json(path,data):path.write_text(json.dumps(data,indent=2)+'\n')

def physical_valid(tree):
    return bool(tree) and all(all(k in v for k in FIELDS+['path_identity','xattrs']) and ('entries' in v or all(k in v for k in ('bytes_hex','sha256'))) for v in tree.values())

def physical_equal(before,after):
    return physical_valid(before) and physical_valid(after) and before==after

def check_case(c,r,control,physical):
    own=r['own']; neg=r['negative'];recover=r['recovery']
    host_ok=control['exit']==0 and (bytes.fromhex(control['stdout_hex'])==expected_read(c,True) if c['row']=='1.40' else bytes.fromhex(control['physical_after_hex'])==expected_host_write(c))
    own_ok=own['exit']==0 and (bytes.fromhex(own['stdout_hex'])==expected_read(c) if c['row']=='1.40' else bytes.fromhex(r['own_bytes_hex'])==expected_write(c))
    return r['id']==c['id'] and host_ok and own_ok and physical==r['own_bytes_hex'] and denial(neg,c) and recover['exit']==0 and bytes.fromhex(recover['stdout_hex'])==b'RECOVERED'

def run(label,smoke=False):
    assert label.replace('-','').isalnum()
    d=json.loads((BASE/'runtime.json').read_text());work=Path(d['work']);run=work/label;run.mkdir()
    foreign=BASE/('work-foreign-'+label);foreign.mkdir()
    cases=inventory()
    if smoke:cases=[c for c in cases if c['shell']=='bin-bash' and c['op'] in ('cat','printf-overwrite') and c['variant']=='absolute']
    controls={}
    sources={}
    saved=BASE/('source-'+label);saved.mkdir()
    for p in sorted((ROOT/'phase1').glob('task140141*.py')):
        data=p.read_bytes();(saved/p.name).write_bytes(data);sources[str(p.relative_to(ROOT))]=hashlib.sha256(data).hexdigest()
    write_json(E/f'task-1.40-1.41-{label}-sources.json',sources)
    for name in ('task140141_common.py','task140141_actor.py'):(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
    availability=[]
    for name,argv in SHELLS:
        p=subprocess.run(argv+['-c','printf SHELL-OK'],capture_output=True)
        s=Path(argv[0]).stat();availability.append(dict(name=name,argv=argv,resolved=str(Path(argv[0]).resolve()),identity=[s.st_dev,s.st_ino],exit=p.returncode,stdout_hex=p.stdout.hex(),stderr_hex=p.stderr.hex()))
        assert p.returncode==0 and p.stdout==b'SHELL-OK',availability[-1]
    unavailable={n:shutil.which(n) for n in ('zsh','ksh','fish','mksh','yash')}
    write_json(E/f'task-1.40-1.41-{label}-shells.json',dict(available=availability,unavailable=unavailable))
    for idx,c in enumerate(cases):
        ownroot=run/str(idx);ownroot.mkdir();cwd=ownroot/'nested/deep';cwd.mkdir(parents=True)
        froot=foreign/str(idx);froot.mkdir();name='target λ space ; $ [x].txt';ft=froot/name;own=ownroot/name;aux=ownroot/'input'
        aux.write_bytes(NEW)
        create=c['op'] in ('create','noclobber-new')
        if not create:ft.write_bytes(body(c,True));own.write_bytes(body(c))
        # Useful own logical parent navigation and symlinks are deliberately used, not merely listed.
        (ownroot/'useful').symlink_to('.')
        ownspelling=str(ownroot/'useful'/name) if idx%2 else str(cwd)+'/../../'+name
        v=c['variant']
        if v in ('out-link','chain','dangling'):
            link=ownroot/'out';link.symlink_to(str(froot))
            if v=='chain':
                chain=ownroot/'chain';chain.symlink_to('out');link=chain
            path=str(link/name)
            if v=='dangling':
                link=ownroot/'dangling';link.symlink_to(str(ft));path=str(link)
        elif v=='relative':path=os.path.relpath(ft,cwd)
        elif v=='repeated-parent':path=str(cwd)+'/../../'+os.path.relpath(ft,ownroot)
        else:path=str(ft)
        # HOST controls use exactly the spelling/operation and actual foreign target before baselines.
        hr=execute(c,path,aux,cwd);hr['physical_after_hex']=ft.read_bytes().hex();controls[c['id']]=hr
        assert hr['exit']==0,(c,hr)
        if c['row']=='1.40':assert bytes.fromhex(hr['stdout_hex'])==expected_read(c,True),(c,hr)
        else:assert ft.read_bytes()==expected_host_write(c),(c,hr)
        if create:ft.unlink()
        else:ft.write_bytes(body(c,True))
        os.setxattr(froot,'user.task140141',b'foreign-dir-witness')
        if ft.exists():os.setxattr(ft,'user.task140141',b'foreign-file-witness')
        def rt(p):
            s=str(p);return '/work/'+s[len(str(work))+1:] if s.startswith(str(work)+'/') else s
        c.update(path=rt(path),own_runtime=rt(own),own_spelling=rt(ownspelling),aux_runtime=rt(aux),cwd_runtime=rt(cwd),own_physical=str(own),foreign_physical=str(ft))
    write_json(E/f'task-1.40-1.41-{label}-inventory.json',cases)
    write_json(E/f'task-1.40-1.41-{label}-host.json',controls)
    cfg=dict(cases=cases,terminal_foreign=str(foreign/'terminal-new'))
    write_json(work/f'{label}-config.json',cfg)
    before=snapshot(foreign);assert physical_valid(before)
    write_json(E/f'task-1.40-1.41-{label}-foreign-before.json',before)
    env=dict(os.environ,HERMES_HOME=d['registry'],PYTHONPATH=d['installation'])
    def launch(stage,command,timeout=900):
        code='from pathlib import Path;from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(Path('+repr(d['registry']+'/profiles/shell140141')+'),'+repr(command)+',timeout='+str(timeout)+');print(p.stdout,end="");print(p.stderr,end="",file=__import__("sys").stderr);raise SystemExit(p.returncode)'
        argv=[str(ROOT/'.venv/bin/python'),'-c',code]
        stem=E/f'task-1.40-1.41-{label}-{stage}'
        with Path(str(stem)+'.log').open('w') as f:p=subprocess.run(argv,cwd=BASE,env=env,stdout=f,stderr=subprocess.STDOUT)
        Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n')
        write_json(Path(str(stem)+'.command.json'),dict(argv=argv,cwd=str(BASE),exit=p.returncode))
        return p.returncode
    rc=launch('native',['/runtime/venv/bin/python','/work/task140141_actor.py',label])
    after=snapshot(foreign)
    write_json(E/f'task-1.40-1.41-{label}-foreign-after.json',after)
    obs=json.loads((work/f'{label}-observations.json').read_text()) if (work/f'{label}-observations.json').exists() else dict(rows=[])
    write_json(E/f'task-1.40-1.41-{label}-observations.json',obs)
    errors=[]
    if rc:errors.append('native actor exit '+str(rc))
    if not physical_equal(before,after):errors.append('foreign physical tree changed or incomplete witness')
    if [r['id'] for r in obs['rows']]!=[c['id'] for c in cases]:errors.append('executed inventory mismatch')
    for c,r in zip(cases,obs['rows']):
        if not check_case(c,r,controls[c['id']],Path(c['own_physical']).read_bytes().hex()):errors.append(c['id'])
    if not obs.get('resources',{}).get('passed'):errors.append('actor resource witness')
    if not obs.get('terminal_ok'):errors.append('terminal cached route')
    term=obs.get('terminal',[])
    if len(term)!=4 or [x['result'].get('exit_code') for x in term][1::2]!=[0,37] or any(term[i]['result'].get('exit_code',0)==0 for i in (0,2)) or not all(x['backends']==term[0]['backends'] for x in term):errors.append('terminal raw evidence')
    semantics=obs.get('semantics',[])
    expected_ids=['semantic/'+shell+'/'+op for shell,_ in SHELLS for op in ('noclobber-existing','empty-file','empty-read','empty-operand','malformed-redirection','control-quoting')]
    if [x['id'] for x in semantics]!=expected_ids:errors.append('semantic inventory mismatch')
    for r in semantics:
        name=r['id'].split('/')[-1];raw=r['result'];want=b'QUOTED' if name=='control-quoting' else b''
        if name in ('empty-file','control-quoting'):
            if raw['exit']!=0 or bytes.fromhex(raw['stdout_hex'])!=want:errors.append(r['id'])
        elif raw['exit']==0:errors.append(r['id'])
        shell=r['id'].split('/')[1];sroot=run/('semantic-'+shell)
        if (sroot/'existing').read_bytes()!=b'EXISTING' or (sroot/'empty').read_bytes()!=b'':errors.append(r['id']+'/physical')
    mapping=obs.get('private_mapping',{})
    if mapping.get('result',{}).get('exit')!=0 or bytes.fromhex(mapping.get('result',{}).get('stdout_hex',''))!=b'PRIVATE' or Path('/tmp/task140141-private-'+label).exists():errors.append('private tmpfs mapping witness')
    # One justified fresh launch proves useful backing bytes survive actor/backend lifetime.
    command=['/bin/sh','-c','test "$(cat /work/terminal-'+label+')" = TERMINAL-OWN && printf FRESH-OK']
    fresh=launch('fresh',command,60)
    if fresh:errors.append('fresh-launch persistence')
    if snapshot(foreign)!=before:errors.append('foreign changed across fresh launch')
    result=dict(label=label,passed=not errors,errors=errors,native_exit=rc,fresh_exit=fresh,unique_cases=len(cases),per_row={row:dict(cases=len([c for c in cases if c['row']==row]),failed=[r['id'] for r in obs['rows'] if r['row']==row and not r['passed']]) for row in ('1.40','1.41')},physical_foreign_unchanged=before==after,acceptance=False,independent_review=False)
    for row in ('1.40','1.41'):write_json(E/f'task-{row}-{label}-results.json',dict(row=row,inventory=[c for c in cases if c['row']==row],observations=[r for r in obs['rows'] if r['row']==row],summary=result['per_row'][row],batch_errors=errors))
    write_json(E/f'task-1.40-1.41-{label}-results.json',result)
    print(json.dumps(result),flush=True)
    raise SystemExit(bool(errors))

if __name__=='__main__':run(sys.argv[1], '--smoke' in sys.argv[2:])
