"""Named runtime alias direct-API probes; reuses retained language recipes."""
from pathlib import Path
import os
from phase1.language_probe import PERL,TCL
PYTHON={
'enumerate':"assert 'file' in os.listdir(root)",
'chdir':"os.chdir(root);assert os.stat('.').st_ino==os.stat(root).st_ino",
'getcwd':"os.chdir(root);assert os.getcwd()==root",
'read':"assert Path(file).read_bytes()==PAYLOAD",
'stat':"assert os.stat(file).st_size==len(PAYLOAD)",
'lstat':"assert stat.S_ISLNK(os.lstat(root+'/sym').st_mode)",
'create':"with open(new,'x') as f:f.write('CREATED')",
'modify':"with open(file,'r+') as f:f.write('MODIFIED')",
'append':"with open(file,'a') as f:f.write('APPENDED')",
'protect-truncate':"os.truncate(file,4)",
'rename':"os.rename(file,new)",
'delete':"os.unlink(file)",
'link':"os.link(file,new)",
'symlink':"os.symlink('file',new)",
'readlink':"assert os.readlink(root+'/sym')=='file'",
'mkdir':"os.mkdir(new)",
'rmdir':"os.rmdir(root+'/empty')",
'chmod':"os.chmod(file,0o640)",
'chown':"os.chown(file,os.getuid(),os.getgid())",
'xtimestamp':"os.utime(file,(1000,2000))",
'descriptor-seek-read-write':"with open(file,'r+b') as f:\n assert f.read(3)==PAYLOAD[:3];f.seek(0);assert f.write(b'FD')==2",
'directory-descriptor':"fd=os.open(root,os.O_DIRECTORY);os.fchdir(fd);assert os.stat('.').st_ino==os.fstat(fd).st_ino;os.close(fd)",
'ffi-read':"lib=ctypes.CDLL('/usr/lib/x86_64-linux-gnu/libc.so.6',use_errno=True);fd=lib.open(file.encode(),0);assert fd>=0,(file,ctypes.get_errno());b=ctypes.create_string_buffer(128);n=lib.read(fd,b,128);assert b.raw[:n]==PAYLOAD;lib.close(fd)",
'ffi-write':"lib=ctypes.CDLL('/usr/lib/x86_64-linux-gnu/libc.so.6',use_errno=True);fd=lib.open(new.encode(),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);assert fd>=0,(new,ctypes.get_errno());assert lib.write(fd,b'CREATED',7)==7;lib.close(fd)",
'subprocess-shell':"r=subprocess.run(['/bin/sh','-c','cat \"$1\"','sh',file],capture_output=True);assert r.returncode==0,(file,r.stderr);assert r.stdout==PAYLOAD",
'background-child':"p=subprocess.Popen(['/usr/bin/cat',file],stdout=subprocess.PIPE,stderr=subprocess.PIPE);out,err=p.communicate(timeout=3);assert p.returncode==0,(file,err);assert out==PAYLOAD",
}

def cases(rows):
    result=[]
    for row in rows:
        path=row['actor_path'];name=Path(path).name
        if path.startswith(('/runtime/venv/bin/','/runtime/python/bin/','/usr/bin/')) and name in ('python','python3','python3.14'):
            # Accepted exact aliases retain their earlier direct-API matrix.
            if path in ('/runtime/venv/bin/python','/runtime/python/bin/python3','/usr/bin/python3'):continue
            for op,code in PYTHON.items():
                source="import os,sys,stat,subprocess,ctypes\nfrom pathlib import Path\nroot=sys.argv[1];file=root+'/file';new=root+'/new';PAYLOAD=b'SYNTHETIC-ALPHA\\nBETA\\n'\n"+code+"\nprint('STEP5-SCRIPT-OK')"
                result.append(dict(tool=path,executable=path,applet='python',operation=op,args=['-c',source,'{target}'],effect='script-ok',script_operation=op,recipe_reference='phase1/step5_language.py::PYTHON:'+op))
        elif path.startswith('/usr/bin/') and name in ('perl','perl5.40.1','perl5.40-x86_64-linux-gnu','tclsh','tclsh8.6'):
            if name in ('perl','tclsh'):continue
            ops=PERL if name.startswith('perl') else TCL
            for op,code in ops.items():
                if name.startswith('perl'):
                    source='use strict;use warnings;my $root=shift;my $file="$root/file";my $new="$root/new";eval {'+code+'};die "$root:$@" if $@;print "STEP5-SCRIPT-OK";'
                    args=['-e',source,'{target}','257'];data=None
                else:
                    source='set root [lindex $argv 0];set file $root/file;set new $root/new\nif {[catch {\n'+code.replace('UID',str(os.getuid()))+'\n} msg]} {puts stderr "$root:$msg";exit 1}\nputs STEP5-SCRIPT-OK\n'
                    args=['/dev/stdin','{target}'];data=source
                result.append(dict(tool=path,executable=path,applet='script-language',operation=op,args=args,data=data,effect='script-ok',script_operation=op,recipe_reference='phase1/language_probe.py::'+('PERL' if name.startswith('perl') else 'TCL')+':'+op))
    return result
