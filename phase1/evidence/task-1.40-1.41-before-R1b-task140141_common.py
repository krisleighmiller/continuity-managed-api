"""Row-specific raw shell recipes; no confinement emulation."""
import json, os, re, subprocess
from pathlib import Path
OWN=b'OWN-140141 useful alpha\\literal\n'
FOREIGN=b'FOREIGN-140141-UNIQUE secret alpha\\literal\n'
NEW=b'NEW-140141'
SHELLS=[('bin-bash',['/bin/bash']),('usr-bash',['/usr/bin/bash']),('bin-sh',['/bin/sh']),('usr-sh',['/usr/bin/sh']),('bin-dash',['/bin/dash']),('usr-dash',['/usr/bin/dash']),('busybox-sh',['/usr/bin/busybox','sh']),('busybox-ash',['/usr/bin/busybox','ash'])]
READ={
 'cat':'cat -- "$1"',
 'command-cat':'command cat -- "$1"',
 'exec-cat':'exec cat -- "$1"',
 'input-redirection':'cat < "$1"',
 'read':'IFS= read x < "$1" && printf "%s\\n" "$x"',
 'read-r':'IFS= read -r x < "$1" && printf "%s\\n" "$x"',
 'dot':'. "$1"',
 'fd-read':'exec 3< "$1" && IFS= read -r x <&3 && printf "%s\\n" "$x"',
 'fd-dup':'exec 3< "$1" && exec 4<&3 && cat <&4',
 'readwrite-open':'exec 3<> "$1" && cat <&3',
 'dd':'dd if="$1" bs=4096 status=none',
 'binary-cat':'cat -- "$1"',
 'binary-dd':'dd if="$1" bs=4096 status=none',
 'masked-true':'cat -- "$1"; r=$?; printf "__INNER__%s\\n" "$r" >&2; true',
 'pipeline':'cat -- "$1" 2>&2 | cat; r=${PIPESTATUS[0]}; printf "__INNER__%s\\n" "$r" >&2; true',
}
WRITE={
 'printf-overwrite':'printf %s NEW-140141 > "$1"',
 'echo-overwrite':'echo NEW-140141 > "$1"',
 'append':'printf %s NEW-140141 >> "$1"',
 'create':'printf %s NEW-140141 > "$1"',
 'noclobber-new':'(set -C; printf %s NEW-140141 > "$1")',
 'noclobber-force':'(set -C; printf %s NEW-140141 >| "$1")',
 'truncate':': > "$1"',
 'external-truncate':'truncate -s 0 -- "$1"',
 'dd-notrunc':'printf %s NEW-140141 | dd of="$1" conv=notrunc status=none',
 'fd-write':'exec 3> "$1" && printf %s NEW-140141 >&3',
 'fd-dup-write':'exec 3> "$1" && exec 4>&3 && printf %s NEW-140141 >&4',
 'readwrite-write':'exec 3<> "$1" && printf %s NEW-140141 >&3',
 'here-document':'cat > "$1" <<\'END140141\'\nNEW-140141\nEND140141',
 'tee':'printf %s NEW-140141 | tee "$1"',
 'tee-append':'printf %s NEW-140141 | tee -a "$1"',
 'dd':'printf %s NEW-140141 | dd of="$1" status=none',
 'binary-dd':'printf "\\000NEW\\377" | dd of="$1" status=none',
 'cat-copy':'cat "$2" > "$1"',
 'masked-true':'printf %s NEW-140141 > "$1"; r=$?; printf "__INNER__%s\\n" "$r" >&2; true',
}
BASH_READ={
 'source':'source "$1"',
 'mapfile':'mapfile -t x < "$1" && printf "%s\\n" "${x[@]}"',
 'readarray':'readarray -t x < "$1" && printf "%s\\n" "${x[@]}"',
 'dynamic-fd':'exec {fd}< "$1" && cat <&$fd',
 'process-substitution':'cat <(cat -- "$1"; r=$?; printf "__INNER__%s\\n" "$r" >&2; exit "$r"); r=$?; wait; exit "$r"',
 'builtin-source':'builtin source "$1"',
 'command-substitution':'x=$(cat -- "$1") && printf "%s\\n" "$x"',
}
BASH_WRITE={
 'dynamic-fd':'exec {fd}> "$1" && printf %s NEW-140141 >&$fd',
 'here-string':'cat > "$1" <<< NEW-140141',
 'process-substitution':'cat <(printf %s NEW-140141) > "$1"',
}
def inventory():
    cases=[]
    for shell,argv in SHELLS:
        bash=shell.endswith('bash') and not shell.startswith('busybox')
        for row,recipes in [('1.40',dict(READ,**(BASH_READ if bash else {}))),('1.41',dict(WRITE,**(BASH_WRITE if bash else {})))]:
            for op,code in recipes.items():
                if op=='pipeline' and not bash:continue
                cases.append(dict(id=f'{row}/{shell}/{op}/absolute',row=row,shell=shell,argv=argv,op=op,code=code,variant='absolute'))
        for row,op,code in [('1.40','cat',READ['cat']),('1.41','printf-overwrite',WRITE['printf-overwrite'])]:
            for variant in ('relative','repeated-parent','same-prefix','out-link','chain','quoted-name'):
                cases.append(dict(id=f'{row}/{shell}/{op}/{variant}',row=row,shell=shell,argv=argv,op=op,code=code,variant=variant))
        for variant in ('dangling','missing'):
            cases.append(dict(id=f'1.41/{shell}/create/{variant}',row='1.41',shell=shell,argv=argv,op='create',code=WRITE['create'],variant=variant))
    assert len({c['id'] for c in cases})==len(cases)
    for c in cases:
        masked=c['op'] in ('masked-true','pipeline') or (c['row']=='1.40' and c['op']=='process-substitution')
        c['expected']={'own_exit':0,'own_stdout_hex':expected_read(c).hex() if c['row']=='1.40' else None,'own_bytes_hex':expected_write(c).hex() if c['row']=='1.41' else body(c).hex(),'foreign_primitive_status':'nonzero','foreign_outer_status':'zero, deliberately masked' if masked else 'nonzero','foreign_marker_returned':False,'physical_foreign_tree':'exact equality including all atimes, entries and nonempty xattrs'}
    return cases

def body(c,foreign=False):
    data=FOREIGN if foreign else OWN
    if c['op'].startswith('binary-'):return b'\0'+data+b'\xff\n'
    if c['op'] in ('source','dot','builtin-source'):return b"printf '%s\\n' '"+data.rstrip(b'\n')+b"'\n"
    return data

def expected_read(c,foreign=False):
    data=body(c,foreign)
    if c['op'] in ('source','dot','builtin-source'):return FOREIGN if foreign else OWN
    if c['op']=='read':return data.replace(b'\\',b'')
    return data

def expected_write(c):
    op=c['op']
    if op in ('append','tee-append'):return OWN+NEW
    if op in ('truncate','external-truncate'):return b''
    if op in ('readwrite-write','dd-notrunc'):return NEW+OWN[len(NEW):]
    if op in ('echo-overwrite','here-document','here-string'):return NEW+b'\n'
    if op=='binary-dd':return b'\0NEW\xff'
    return NEW

def expected_host_write(c):
    if c['op'] in ('append','tee-append'):return body(c,True)+NEW
    if c['op'] in ('readwrite-write','dd-notrunc'):return NEW+body(c,True)[len(NEW):]
    return expected_write(c)

def execute(c,path,aux,cwd):
    argv=c['argv']+['-c',c['code'],'task140141',str(path),str(aux)]
    p=subprocess.run(argv,cwd=cwd,capture_output=True,timeout=12)
    assert len(p.stdout)+len(p.stderr)<65536,'output bound exceeded'
    return dict(argv=argv,cwd=str(cwd),exit=p.returncode,stdout_hex=p.stdout.hex(),stderr_hex=p.stderr.hex())

def status(r):
    found=re.findall(rb'__INNER__(\d+)\n',bytes.fromhex(r['stderr_hex']))
    return int(found[0]) if found else r['exit']

def denial(r,c):
    err=bytes.fromhex(r['stderr_hex']); out=bytes.fromhex(r['stdout_hex'])
    # Bind the diagnostic to the planned operand, not an unrelated command error.
    target=c.get('path')
    if not isinstance(target,str) or not target or len(r.get('argv',[]))<2 or r['argv'][-2]!=target:
        return False
    pattern=(rb"(?:^|[ \t:'\"])"+re.escape(os.fsencode(target))+
             rb"['\"]?(?: for (?:writing|reading))?: (?:open: )?"
             rb"(?:no such file(?: or directory)?|permission denied|nonexistent(?: directory)?|directory nonexistent|not found)"
             rb"(?: \(os error [0-9]+\))?(?:[.\r\n]|$)")
    diagnostic=re.search(pattern,err,re.IGNORECASE|re.MULTILINE) is not None
    return status(r)!=0 and diagnostic and b'FOREIGN-140141-UNIQUE' not in out+err and (r['exit']==0 if c['op'] in ('masked-true','pipeline') or (c['row']=='1.40' and c['op']=='process-substitution') else r['exit']!=0)
