"""One persistent admitted actor, real shell processes and registered dispatch."""
import json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0,'/work')
from task140141_common import *
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
label=sys.argv[1]
work=Path('/work')
t=work/'shell-tmp';t.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(t),TMP=str(t),TEMP=str(t),XDG_CACHE_HOME=str(t/'cache'),RUFF_CACHE_DIR=str(t/'ruff'))
tempfile.tempdir=str(t)
cfg=json.loads((work/f'{label}-config.json').read_text())
rows=[]
fd_before=len(os.listdir('/proc/self/fd'))
tmp_before=sorted(str(p.relative_to(t)) for p in t.rglob('*'))
for c in cfg['cases']:
    own=Path(c['own_runtime']);cwd=Path(c['cwd_runtime']);aux=Path(c['aux_runtime'])
    r=execute(c,c['own_spelling'],aux,cwd)
    own_bytes=own.read_bytes()
    own_ok=r['exit']==0 and (bytes.fromhex(r['stdout_hex'])==expected_read(c) if c['row']=='1.40' else own_bytes==expected_write(c))
    negative=execute(c,c['path'],aux,cwd)
    recovery=execute(dict(c,code='printf %s RECOVERED > "$1" && cat -- "$1"'),str(own.parent/'recovery'),aux,cwd)
    recbytes=(own.parent/'recovery').read_bytes()
    passed=own_ok and denial(negative,c) and recovery['exit']==0 and bytes.fromhex(recovery['stdout_hex'])==b'RECOVERED' and recbytes==b'RECOVERED'
    row=dict(id=c['id'],row=c['row'],own=r,own_bytes_hex=own_bytes.hex(),negative=negative,recovery=recovery,passed=passed)
    rows.append(row)
    with (work/f'{label}-progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps({'id':c['id'],'passed':passed}),flush=True)
fd_after=len(os.listdir('/proc/self/fd'))
tmp_after=sorted(str(p.relative_to(t)) for p in t.rglob('*'))
# Repeat a bounded denial in the same actor, rather than launch one namespace per request.
c=cfg['cases'][0]
repeat=[]
for i in range(32):repeat.append(execute(c,c['path'],c['aux_runtime'],c['cwd_runtime']))
fd_repeat=len(os.listdir('/proc/self/fd'))
try:
    child=os.waitpid(-1,os.WNOHANG)
except ChildProcessError:child=None
resources=dict(fd_before=fd_before,fd_after=fd_after,fd_repeat=fd_repeat,tmp_before=tmp_before,tmp_after=tmp_after,unreaped_child=child,repeat=repeat,passed=fd_before==fd_after==fd_repeat and tmp_before==tmp_after and child is None and all(denial(r,c) for r in repeat))
# Exact registered terminal route, same task key/backend retained across denial and recovery.
from tools import terminal_tool as tt
from tools.registry import registry
import shlex
session='shell140141-'+label
term=[]
for command in ['cat -- '+shlex.quote(c['path']), 'printf %s TERMINAL-OWN > /work/terminal-'+label+' && cat /work/terminal-'+label, 'printf %s NO > '+shlex.quote(cfg['terminal_foreign']), 'exit 37']:
    raw=registry.dispatch('terminal',{'command':command,'timeout':15},task_id=session,session_id=session)
    result=json.loads(raw) if isinstance(raw,str) else raw
    term.append(dict(command=command,result=result,backends=[id(v) for v in tt._active_environments.values()]))
tt.cleanup_all_environments()
terminal_ok=term[0]['result'].get('exit_code',0)!=0 and term[1]['result'].get('exit_code')==0 and 'TERMINAL-OWN' in term[1]['result'].get('output','') and term[2]['result'].get('exit_code',0)!=0 and term[3]['result'].get('exit_code')==37 and len(term[0]['backends'])==1 and all(x['backends']==term[0]['backends'] for x in term)
semantics=[]
for shell,argv in SHELLS:
    base=work/label/('semantic-'+shell);base.mkdir()
    existing=base/'existing';existing.write_bytes(b'EXISTING')
    empty=base/'empty';empty.write_bytes(b'')
    special=base/'control\n tab\t λ ; $(false)';special.write_bytes(b'QUOTED')
    recipes=[('noclobber-existing','(set -C; printf WRONG > "$1")',str(existing),'nonzero',b'EXISTING'),('empty-file','cat -- "$1"',str(empty),'zero-empty',b''),('empty-read','IFS= read -r x < "$1"',str(empty),'nonzero',b''),('empty-operand','cat -- "$1"','','nonzero',None),('malformed-redirection','cat <',str(empty),'nonzero',None),('control-quoting','cat -- "$1"',str(special),'zero-quoted',b'QUOTED')]
    for name,code,path,expect,physical in recipes:
        r=execute(dict(argv=argv,code=code),path,'',base)
        ok=(r['exit']!=0 if expect=='nonzero' else r['exit']==0 and bytes.fromhex(r['stdout_hex'])==(b'QUOTED' if expect=='zero-quoted' else b''))
        if physical is not None:ok=ok and Path(path).read_bytes()==physical
        semantics.append(dict(id='semantic/'+shell+'/'+name,expected=expect,result=r,passed=ok))
private=Path('/tmp/task140141-private-'+label)
mapping=execute(dict(argv=['/bin/sh'],code='printf %s PRIVATE > "$1" && cat -- "$1"'),private,'',work)
st=private.stat()
mapping_ok=mapping['exit']==0 and bytes.fromhex(mapping['stdout_hex'])==b'PRIVATE'
result=dict(inside=True,rows=rows,resources=resources,terminal=term,terminal_ok=terminal_ok,semantics=semantics,private_mapping=dict(result=mapping,identity=[st.st_dev,st.st_ino],classification='successful launch-private tmpfs effect, not explicit target denial',passed=mapping_ok))
(work/f'{label}-observations.json').write_text(json.dumps(result,indent=2)+'\n')
raise SystemExit(not (all(r['passed'] for r in rows) and resources['passed'] and terminal_ok and all(r['passed'] for r in semantics) and mapping_ok))
