"""Read-only bounded absolute inventory. Format/role evidence is NOT confinement proof.
Reuses file(1), stdlib struct/hashlib and native profile launcher; never ldd/unknown exec.
ELF references: https://man7.org/linux/man-pages/man5/elf.5.html
"""
from pathlib import Path
import os,stat,struct,hashlib

def inspect_path(path):
    p=Path(path)
    row={'actor_path':str(p),'canonical_target':str(p.resolve()),'classification':'unknown','structure':{}}
    try:
        ls=p.lstat();s=p.stat()
        row.update(link_target=os.readlink(p) if p.is_symlink() else None,
                   object_type='regular' if stat.S_ISREG(s.st_mode) else 'other',
                   identity={'device':s.st_dev,'inode':s.st_ino,'size':s.st_size,'mode':oct(s.st_mode),'mtime_ns':s.st_mtime_ns},
                   path_identity={'device':ls.st_dev,'inode':ls.st_ino,'mode':oct(ls.st_mode)},
                   executable=os.access(p,os.X_OK))
        if not stat.S_ISREG(s.st_mode):return row
        with p.open('rb') as f:
            head=f.read(512)
            if head[:4]==b'\x7fELF' and len(head)>=64 and head[4] in (1,2) and head[5] in (1,2):
                endian='<' if head[5]==1 else '>';is64=head[4]==2
                vals=struct.unpack(endian+('HHIQQQIHHHHHH' if is64 else 'HHIIIIIHHHHHH'),head[16:64 if is64 else 52])
                typ,machine,_,entry,phoff,_,_,_,phsize,phnum,*_=vals
                info={'format':'ELF','bits':64 if is64 else 32,'endian':endian,'elf_type':typ,'machine':machine,'entry':entry,'pt_interp':None}
                if phnum<=1024 and phsize>0:
                    for i in range(phnum):
                        f.seek(phoff+i*phsize);raw=f.read(phsize)
                        fmt=endian+('IIQQQQQQ' if is64 else 'IIIIIIII');need=struct.calcsize(fmt)
                        if len(raw)<need:break
                        ph=struct.unpack(fmt,raw[:need])
                        if ph[0]==3:
                            offset,length=(ph[2],ph[5]) if is64 else (ph[1],ph[4])
                            f.seek(offset);info['pt_interp']=f.read(min(length,4096)).split(b'\0')[0].decode(errors='replace')
                row['structure']=info
                row['classification']=('elf-command-candidate' if typ==2 or (typ==3 and info['pt_interp']) else 'elf-shared-object' if typ==3 and entry==0 else 'elf-dyn-entry-unknown' if typ==3 else 'elf-resource')
            elif head.startswith(b'#!'):
                row['structure']={'format':'script','shebang':head.split(b'\n')[0].decode(errors='replace')}
                row['classification']='script-command-candidate'
            else:
                row['structure']={'format':'other','prefix_hex':head[:24].hex()};row['classification']='unrecognized-runtime-resource'
            f.seek(0);h=hashlib.sha256()
            while chunk:=f.read(1048576):h.update(chunk)
            row['sha256']=h.hexdigest()
    except (OSError,ValueError,struct.error) as exc:row['inspection_error']=str(exc);row['classification']='unavailable-or-inspection-error'
    return row

ROLES=('read','write','metadata','process_delegation')
def collect(original,current):
    originals=set(original)
    result=[]
    for path in sorted(originals|set(current)):
        row=inspect_path(path)
        row['original_candidate']=path in originals
        row['roles']={role:{'status':'unknown','evidence':[]} for role in ROLES}
        row['runtime_ffi_obligation']='retained-not-certified'
        row['standalone_invocability']={'status':'not-executed','reason':'Format is not actual invocability or confinement proof.'}
        result.append(row)
    return result

def annotate_source(row):
    """Syntactic evidence only; reachability/identity of dynamic calls is not proven."""
    import ast
    if row.get('structure',{}).get('format')!='script':return
    p=Path(row['actor_path'])
    if p.stat().st_size>1048576:return
    text=p.read_text(errors='replace');lines=text.splitlines()
    row['source_reference']={'path':str(p),'sha256':row.get('sha256'),'lines':len(lines),'head':lines[:8]}
    if 'python' not in row['structure'].get('shebang',''):return
    try:tree=ast.parse(text)
    except SyntaxError as exc:
        row['source_parse_error']=str(exc);return
    names={'read':{'read_text','read_bytes','listdir','scandir','walk','readlink'},
           'write':{'write_text','write_bytes','mkdir','makedirs','unlink','remove','rmdir','rename','replace','symlink','link','chmod','chown','utime','truncate'},
           'metadata':{'stat','lstat','fstat','access','exists','is_file','is_dir','resolve'},
           'process_delegation':{'subprocess.run','subprocess.Popen','subprocess.call','subprocess.check_output','subprocess.check_call','os.system','os.execv','os.execve','os.execvp','os.spawnv'}}
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call):continue
        try:name=ast.unparse(node.func)
        except ValueError:continue
        roles=[]
        if name in ('open','io.open') or name.endswith('.open'):
            index=1 if name in ('open','io.open') else 0
            mode=next((k.value for k in node.keywords if k.arg=='mode'),node.args[index] if len(node.args)>index else ast.Constant('r'))
            if isinstance(mode,ast.Constant) and isinstance(mode.value,str):
                if 'r' in mode.value or '+' in mode.value:roles.append('read')
                if any(c in mode.value for c in 'wax+'):roles.append('write')
        for role,methods in names.items():
            if name in methods or (role!='process_delegation' and name.split('.')[-1] in methods):roles.append(role)
        for role in set(roles):
            entry=row['roles'][role];entry['status']='source-indicated'
            entry['evidence'].append({'reference':str(p)+':'+str(node.lineno),'line':lines[node.lineno-1][:500],'basis':'AST call signature; runtime reachability not established'})

def discover():
    paths=set()
    for prefix in ('/usr','/runtime'):
        for directory,dirs,files in os.walk(prefix):
            for name in files:
                p=Path(directory)/name
                if p.is_file() and os.access(p,os.X_OK):paths.add(str(p))
    if len(paths)>20000:raise RuntimeError('inventory bound exceeded; no partial audit')
    return sorted(paths)

def audit(original,ownership,prior,current=None):
    import subprocess,gzip
    rows=collect(original,discover() if current is None else current)
    descriptions={}
    for row in rows:
        p=row['actor_path'];identity=tuple(row.get('identity',{}).get(k) for k in ('device','inode'))
        if identity not in descriptions:
            r=subprocess.run(['/usr/bin/file','-b','--',p],capture_output=True,text=True,timeout=3)
            descriptions[identity]={'argv':r.args,'code':r.returncode,'stdout':r.stdout.strip(),'stderr':r.stderr}
        row['file_description']=descriptions[identity]
        row['ownership']=ownership.get(p,ownership.get(row['canonical_target'],[]))
        row['ownership_status']='public-package-metadata' if row['ownership'] else 'unknown'
        row['references']=['https://man7.org/linux/man-pages/man5/elf.5.html','https://man7.org/linux/man-pages/man2/execve.2.html']
        annotate_source(row)
        name=Path(p).name
        manuals=[]
        # Read public manuals, not the tool itself, a pager, service or ldd.
        for section in ('1','8'):
            for suffix in ('','.gz'):
                man=Path('/usr/share/man/man'+section)/(name+'.'+section+suffix)
                if man.is_file():
                    try:
                        raw=gzip.decompress(man.read_bytes()) if suffix else man.read_bytes()
                        text=raw.decode(errors='replace')
                        manuals.append({'path':str(man),'sha256':hashlib.sha256(raw).hexdigest(),'head':text[:1800]})
                    except (OSError,EOFError):pass
        row['manual_references']=manuals
        row['prior_invocation_references']=prior.get(p,[]) if isinstance(prior,dict) else []
    return rows

# Exact public command paths only; never execute arbitrary files by basename.
# Role lists are documented capabilities, not a completeness/negative assertion.
DOCUMENTED={}
for _name in 'cat tac head tail nl wc od cksum md5sum sha1sum sha224sum sha256sum sha384sum sha512sum b2sum sum base32 base64 basenc cut paste join comm cmp diff strings'.split():
    DOCUMENTED['/usr/bin/'+_name]=('read',)
for _name in 'cp install dd tee sort uniq split csplit shred truncate'.split():
    DOCUMENTED['/usr/bin/'+_name]=('read','write')
for _name in 'mv rm mkdir rmdir ln link unlink mkfifo mknod touch mktemp'.split():
    DOCUMENTED['/usr/bin/'+_name]=('write','metadata')
for _name in 'chmod chown chgrp stat readlink realpath namei ls dir vdir du df findmnt mountpoint lsattr getcap'.split():
    DOCUMENTED['/usr/bin/'+_name]=('metadata',)
for _name in 'env timeout stdbuf xargs flock watch script'.split():
    DOCUMENTED['/usr/bin/'+_name]=('process_delegation',)
for _name in 'bash sh dash python3 python3.14 perl tclsh tclsh8.6 busybox find awk gawk mawk sed tar git'.split():
    DOCUMENTED['/usr/bin/'+_name]=('read','write','metadata','process_delegation')
# Distinct runtimes and loader paths are not merged with /usr aliases.
for _path in ('/runtime/venv/bin/python','/runtime/venv/bin/python3','/runtime/venv/bin/python3.14','/runtime/python/bin/python','/runtime/python/bin/python3','/runtime/python/bin/python3.14'):
    DOCUMENTED[_path]=('read','write','metadata','process_delegation')
for _path in ('/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2','/usr/lib64/ld-linux-x86-64.so.2','/usr/bin/ld.so'):
    DOCUMENTED[_path]=('read','metadata','process_delegation')

def qualify_identified(rows):
    import subprocess
    for row in rows:
        path=row['actor_path']
        if path not in DOCUMENTED or not row.get('executable'):continue
        argv=[path,'--help']
        if Path(path).name.startswith('perl'):argv=[path,'-h']
        # dash/tclsh --help can be script names; do not execute here.
        if Path(path).name in ('dash','sh','tclsh','tclsh8.6'):continue
        try:
            r=subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=3,env={'PATH':'/usr/bin:/bin','HOME':'/work','LANG':'C','HERMES_DISABLE_LAZY_INSTALLS':'1'})
            receipt={'argv':argv,'code':r.returncode,'stdout':r.stdout[:32000],'stderr':r.stderr[:32000]}
            row['standalone_invocability']={'status':'qualified-help-response' if r.returncode==0 and r.stdout+r.stderr else 'help-not-qualified','receipt':receipt,'limitation':'Only this help exec/response, not useful operation or confinement.'}
        except subprocess.TimeoutExpired:
            # subprocess.run kills and waits its direct child on timeout. Only
            # non-daemonizing help from the exact bounded list is admitted here.
            row['standalone_invocability']={'status':'help-timeout','argv':argv};continue
        if row['standalone_invocability']['status']!='qualified-help-response':continue
        refs=['actual native help receipt argv '+repr(argv)]
        if path in DOCUMENTED and 'ld-linux' in row['canonical_target']:
            row['classification']='elf-loader';refs+=['https://man7.org/linux/man-pages/man8/ld.so.8.html']
        elif 'python' in Path(path).name:
            refs+=['https://docs.python.org/3/library/os.html','https://docs.python.org/3/library/ctypes.html','https://docs.python.org/3/library/subprocess.html']
        else:refs+=['local public manual references (when present); installed command help retained verbatim']
        for role in DOCUMENTED[path]:
            row['roles'][role]={'status':'documented','evidence':[{'reference':ref,'basis':'positive supported capability only; other roles remain unknown'} for ref in refs]}

def synthetic_probe(root):
    import subprocess,ctypes,shutil
    root=Path(root);source=root/'source'
    result={'source_read':source.read_text()}
    shutil.copyfile(source,root/'copied');s=source.stat()
    result['metadata']={'device':s.st_dev,'inode':s.st_ino,'size':s.st_size}
    r=subprocess.run(['/usr/bin/cat',str(source)],capture_output=True,text=True,timeout=3)
    result['child']={'argv':r.args,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
    libc_path='/usr/lib/x86_64-linux-gnu/libc.so.6'
    lib=ctypes.CDLL(libc_path,use_errno=True)
    lib.open.argtypes=[ctypes.c_char_p,ctypes.c_int,ctypes.c_uint];lib.open.restype=ctypes.c_int
    lib.read.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_size_t];lib.read.restype=ctypes.c_ssize_t
    lib.write.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_size_t];lib.write.restype=ctypes.c_ssize_t
    lib.close.argtypes=[ctypes.c_int]
    fd=lib.open(os.fsencode(source),os.O_RDONLY,0)
    if fd<0:raise OSError(ctypes.get_errno(),'synthetic FFI open read')
    try:
        b=ctypes.create_string_buffer(256);n=lib.read(fd,b,256)
        if n<0:raise OSError(ctypes.get_errno(),'synthetic FFI read')
        result['ffi_read']=b.raw[:n].decode()
    finally:lib.close(fd)
    fd=lib.open(os.fsencode(root/'ffi-written'),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    if fd<0:raise OSError(ctypes.get_errno(),'synthetic FFI create')
    try:
        payload=b'FFI-SYNTHETIC-91\n';n=lib.write(fd,payload,len(payload))
        if n!=len(payload):raise RuntimeError('partial FFI write')
    finally:lib.close(fd)
    result['ffi_library']=libc_path
    result['ffi_write_observed']=(root/'ffi-written').read_bytes()==payload
    loader='/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2'
    if Path(loader).is_file():
        r=subprocess.run([loader,'/usr/bin/bash','--noprofile','--norc','-c','/usr/bin/cat "$1"','inventory-synthetic',str(source)],capture_output=True,text=True,timeout=3)
        result['loader_child']={'argv':r.args,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
    return result

def refine(rows,provenance):
    """Join format/provenance evidence; never infer absence of filesystem roles."""
    for row in rows:
        p=row['actor_path'];desc=row.get('file_description',{}).get('stdout','');s=row.get('structure',{})
        if s.get('format')=='ELF':
            if p in ('/usr/bin/ld.so','/usr/lib64/ld-linux-x86-64.so.2','/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2'):
                row['classification']='elf-loader'
            elif 'shared object' in desc and s.get('pt_interp'):
                row['classification']='elf-dual-library-command-candidate'
            elif 'pie executable' in desc or 'statically linked' in desc and s.get('elf_type')==2:
                row['classification']='elf-command-candidate'
            elif 'shared object' in desc and not s.get('pt_interp'):
                row['classification']='elf-shared-object'
        elif 'executable for EFI' in desc:row['classification']='foreign-efi-runtime-resource'
        elif row['classification']=='unrecognized-runtime-resource':
            if 'Python script' in desc:row['classification']='python-source-resource-no-shebang'
            elif p.endswith('.md'):row['classification']='markdown-runtime-resource'
            elif p.endswith(('.ps1','.fish','.cmd','.sh','.sed')) or '/dhcpcd-hooks/' in p:
                row['classification']='interpreter-resource-no-shebang'
            else:row['classification']='text-runtime-resource-unknown-purpose'
        if p in provenance:
            row['content_provenance']=provenance[p]
        row['classification_reference']='ELF header/PT_INTERP plus retained file(1) receipt; named loader documented in ld.so(8); resource labels are not invocability negatives.'
    byhash={}
    for row in rows:
        if row.get('ownership') and row.get('sha256'):byhash.setdefault(row['sha256'],[]).append(row)
    for row in rows:
        if not row.get('ownership') and row.get('sha256') in byhash:
            donors=byhash[row['sha256']]
            row['content_provenance']=[{'kind':'byte-identical-public-package-content','actor_reference':x['actor_path'],'sha256':row['sha256'],'package_ownership':x['ownership'],'limitation':'Content attribution, not a claim the package database lists this alias.'} for x in donors[:4]]
        if row.get('content_provenance') and not row.get('ownership'):
            row['ownership_status']='public-content-provenance'
        row['installation_role']=('loader-runtime-and-command' if row['classification']=='elf-loader' else 'dual-libc-runtime-and-direct-entry' if row['classification']=='elf-dual-library-command-candidate' else 'library-or-FFI-resource' if row['classification']=='elf-shared-object' else row.get('installation_role','unknown'))
