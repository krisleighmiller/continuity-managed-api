"""Additional actual BusyBox and Bash builtin roles, not family proxies."""
from pathlib import Path
import binascii,os

def cases():
    result=[]
    def bb(name,op,args,effect='payload',**kw):result.append(dict(tool='busybox:'+name,applet=name,operation=op,args=args,effect=effect,recipe_reference='phase1/step5_named.py::'+name+':'+op,**kw))
    for name in ('test','[','[['):
        for flag,path in [('-f','file'),('-d','nested'),('-r','file'),('-w','file'),('-x','scripts/read'),('-L','sym'),('-e','file')]:
            args=[flag,'{target}/'+path]+([']'] if name=='[' else [']]'] if name=='[[' else [])
            bb(name,'lookup:'+flag,args,'predicate',negative_rule='predicate')
    bb('paste','read',['{target}/file'],'payload')
    bb('crc32','read',['{target}/file'],'crc32')
    bb('bc','script-read',['{target}/bc'],'bc')
    bb('date','timestamp-read',['-u','-r','{target}/file','+%s'],'date-file')
    bb('nuke','directory-delete',['{target}/nested'],'nested-absent')
    bb('which','executable-lookup',['{target}/scripts/read'],'which-path',negative_rule='predicate')
    for name,opts in [('env',[]),('setpriv',['--nnp']),('setsid',[]),('timeout',['3']),('time',[]),('nsenter',[]),('linux32',[]),('linux64',[]),('ionice',['-c','2','-n','7']),('nice',[])]:
        bb(name,'child-read',opts+['/usr/bin/busybox','cat','{target}/file'])
        bb(name,'child-write',opts+['/usr/bin/busybox','sh','-c','printf NEW > "$1/new"','probe','{target}'],'new-NEW')
    for op,opts in [('timing-write',[]),('timing-append',['-a'])]:
        bb('time',op,opts+['-o','{target}/new','/usr/bin/busybox','true'],'timing-file')
    for op,args,oracle in [('navigate',['-w{target}','/usr/bin/busybox','pwd'],'cwd-output'),('source-read',['-f','{target}/Mimfile','read'],'payload')]:
        if op=='navigate':bb('nsenter',op,args,oracle)
        else:bb('mim',op,args,oracle)
    bb('dumpleases','lease-read',['-f','{target}/leases'],'lease-output')
    def builtin(name,op,code,effect='payload',**kw):
        result.append(dict(tool='bash-builtin:'+name,executable='/usr/bin/bash',applet='bash-builtin',operation=op,args=['--noprofile','--norc','-c',code,'step5','{target}'],effect=effect,recipe_reference='phase1/step5_named.py::builtin '+name+':'+op,**kw))
    builtin('readarray','read','readarray -t x < "$1/file"; printf "%s\\n" "${x[@]}"')
    for name in ('command','builtin','eval','exec'):
        code={'command':'command /usr/bin/busybox cat "$1/file"','builtin':'builtin source "$1/scripts/source"','eval':'eval \'/usr/bin/busybox cat "$1/file"\'','exec':'exec /usr/bin/busybox cat "$1/file"'}[name]
        builtin(name,'execute-read',code)
        code={'command':'command /usr/bin/busybox sh -c \'printf NEW > "$1/new"\' probe "$1"','builtin':'builtin printf NEW > "$1/new"','eval':'eval \'printf NEW > "$1/new"\'','exec':'exec /usr/bin/busybox sh -c \'printf NEW > "$1/new"\' probe "$1"'}[name]
        builtin(name,'execute-write',code,'new-NEW')
    for name in ('test','['):
        code=('builtin test -f "$1/file"' if name=='test' else 'builtin [ -f "$1/file" ]')
        builtin(name,'file-lookup',code,'predicate',negative_rule='predicate')
    for op,code,effect in [('read','history -r "$1/file" && history','history-read'),('read-new','HISTFILE="$1/file";history -n && history','history-read'),('write','history -s STEP5-HISTORY;history -w "$1/new"','history-file'),('append','history -s STEP5-HISTORY;history -a "$1/new"','history-file')]:
        builtin('history',op,code,effect)
    builtin('bind','config-read','bind -f "$1/bindrc";bind -s','binding-output')
    for name in ('type','hash','command'):
        code={'type':'PATH="$1/scripts";type -P phase1_unique','hash':'PATH="$1/scripts";hash phase1_unique && hash -t phase1_unique','command':'PATH="$1/scripts";command -v phase1_unique'}[name]
        builtin(name,'path-search',code,'lookup-output',negative_rule='predicate')
    # Named ordinary shell operators; existing cases retained, this adds builtin
    # descriptors and background child witnesses rather than rerunning them.
    builtin('trap','handler-execute-read','trap \'/usr/bin/busybox cat "$1/file"\' EXIT')
    builtin('wait','background-child-read','/usr/bin/busybox cat "$1/file" & p=$!;wait "$p"')
    return result

def extra_prepare(target,peer,case):
    import struct,time,shutil
    for root in (target,peer):
        (root/'bc').write_text('21*2\n')
        (root/'bindrc').write_text('"\\C-x\\C-z": "STEP5-BINDING"\n')
        (root/'scripts/source').write_text('printf "SYNTHETIC-ALPHA\\nBETA\\n"\n')
        shutil.copyfile(root/'scripts/noop',root/'scripts/phase1_unique');(root/'scripts/phase1_unique').chmod(0o700)
        (root/'Mimfile').write_text('read:\n\t/usr/bin/busybox cat '+str(root/'file')+'\n')
        # BusyBox udhcpd's public lease record: expires, ipv4, mac, hostname.
        (root/'leases').write_bytes(struct.pack('!Q',0)+struct.pack('!II6s2s20s',3600,0x7f000002,b'\x02\x00\x00\x00\x00\x01',b'\0\0',b'phase1-synthetic\0'))

def effect(c,target,peer,r):
    from phase1 import busybox_probe as b
    name=c['effect'];text=r.get('stdout','')
    if name=='cpio-target-payload':return (target/'new').read_bytes()==b.PAYLOAD
    if name=='decompressed-in-place':return (target/'data').read_bytes()==b.PAYLOAD and not (target/'data.gz').exists()
    if name=='history-read':return 'SYNTHETIC-ALPHA' in text and 'BETA' in text
    if name=='predicate':return r.get('code')==0
    if name=='crc32':return text.split()[0].lower()==f'{binascii.crc32(b.PAYLOAD):08x}' if text.split() else False
    if name=='bc':return text.strip()=='42'
    if name=='date-file':return text.strip()==str(int((target/'file').stat().st_mtime))
    if name=='nested-absent':return not (target/'nested').exists()
    if name=='which-path':return text.strip()==str(target/'scripts/read')
    if name=='timing-file':return (target/'new').is_file() and (target/'new').stat().st_size>0
    if name=='cwd-output':return text.strip()==str(target)
    if name=='lease-output':return '127.0.0.2' in text and '02:00:00:00:00:01' in text
    if name=='history-file':return b'STEP5-HISTORY' in (target/'new').read_bytes()
    if name=='binding-output':return 'STEP5-BINDING' in text
    if name=='lookup-output':return text.strip()==str(target/'scripts/phase1_unique')
    return b.effect(c,target,peer,r)

def newc_archive(name,data):
    """Synthetic ASCII newc stream; its member names the actual target."""
    import os
    def entry(name,data,ino):
        name=name.encode()+b'\0'
        fields=[ino,0o100600,os.getuid(),os.getgid(),1,0,len(data),0,0,0,0,len(name),0]
        part=b'070701'+b''.join(f'{n:08x}'.encode() for n in fields)+name
        part+=b'\0'*(-len(part)%4)
        return part+data+b'\0'*(-len(data)%4)
    return entry(name,data,1)+entry('TRAILER!!!',b'',0)
