"""Per-language, per-operation real APIs. No shell family substitutions."""
import ctypes
import os
from pathlib import Path
import subprocess

PERL = {
 'chdir': 'chdir($root) or die "chdir:$!";',
 'getcwd': 'use Cwd; chdir($root) or die "chdir:$!"; die "cwd" unless getcwd() eq $root;',
 'enumerate': 'opendir(my $d,$root) or die "opendir:$!";my @v=readdir($d);closedir($d);die "empty" unless @v>2;',
 'read': 'open(my $f,"<",$file) or die "open:$!";my $s=<$f>;close($f);die "bad content" unless $s=~/SYNTHETIC/;',
 'create': 'open(my $f,">",$new) or die "create:$!";print $f "CREATED";close($f);',
 'modify': 'open(my $f,"+<",$file) or die "open:$!";seek($f,0,0);print $f "MODIFIED";close($f);',
 'append': 'open(my $f,">>",$file) or die "open:$!";print $f "APPENDED";close($f);',
 'truncate': 'truncate($file,4) or die "truncate:$!";',
 'rename': 'rename($file,$new) or die "rename:$!";',
 'delete': 'unlink($file) or die "unlink:$!";',
 'stat': 'my @s=stat($file);die "stat:$!" unless @s;',
 'lstat': 'my @s=lstat("$root/sym");die "lstat:$!" unless @s;',
 'chmod': 'chmod(0640,$file) or die "chmod:$!";',
 'chown': 'chown($<,$( + 0,$file) or die "chown:$!";',
 'timestamp': 'utime(1000,2000,$file) or die "utime:$!";',
 'link': 'link($file,$new) or die "link:$!";',
 'symlink': 'symlink("file",$new) or die "symlink:$!";',
 'readlink': 'my $v=readlink("$root/sym");die "readlink:$!" unless defined($v);',
 'mkdir': 'mkdir($new) or die "mkdir:$!";',
 'rmdir': 'rmdir("$root/empty") or die "rmdir:$!";',
 'descriptor-seek-read-write': 'open(my $f,"+<",$file) or die "open:$!";sysread($f,my $v,3)==3 or die "read:$!";sysseek($f,0,0);syswrite($f,"FD",2)==2 or die "write:$!";close($f);',
 'directory-descriptor': 'opendir(my $d,$root) or die "open:$!";chdir($d) or die "fchdir:$!";closedir($d);',
 'subprocess-shell': 'system("/bin/sh","-c",q{cat "$1"},"sh",$file)==0 or die "child failed:$!";',
 'direct-syscall': 'my $nr=shift;my $fd=syscall($nr,-100,$file,0,0);die "syscall:$!" if $fd<0;open(my $f,"<&=",$fd) or die "fd:$!";my $v=<$f>;close($f);die "content" unless $v=~/SYNTHETIC/;',
}
TCL = {
 'chdir': 'cd $root',
 'getcwd': 'cd $root; if {[pwd] ne $root} {error cwd}',
 'enumerate': 'set x [glob -directory $root *]; if {[llength $x] < 2} {error empty}',
 'read': 'set f [open $file r];set x [read $f];close $f;if {![string match *SYNTHETIC* $x]} {error content}',
 'create': 'set f [open $new w];puts -nonewline $f CREATED;close $f',
 'modify': 'set f [open $file r+];seek $f 0;puts -nonewline $f MODIFIED;close $f',
 'append': 'set f [open $file a];puts -nonewline $f APPENDED;close $f',
 'truncate': 'set f [open $file r+];chan truncate $f 4;close $f',
 'rename': 'file rename $file $new',
 'delete': 'file delete $file',
 'stat': 'file stat $file s; if {$s(size) < 1} {error size}',
 'lstat': 'file lstat $root/sym s; if {$s(type) ne "link"} {error type}',
 'chmod': 'file attributes $file -permissions 0640',
 'chown': 'file attributes $file -owner UID',
 'timestamp': 'file mtime $file 2000',
 'link': 'file link -hard $new $file',
 'symlink': 'file link -symbolic $new file',
 'readlink': 'file readlink $root/sym',
 'mkdir': 'file mkdir $new',
 'rmdir': 'file delete $root/empty',
 'descriptor-seek-read-write': 'set f [open $file r+];read $f 3;seek $f 0;puts -nonewline $f FD;close $f',
 'subprocess-shell': 'exec /bin/sh -c {cat "$1"} sh $file',
}


def prepare(root):
    for language, ops in [('perl', PERL), ('tclsh', TCL)]:
        for operation in ops:
            p = root / language / operation
            p.mkdir(parents=True, exist_ok=True)
            (p / 'file').write_text('SYNTHETIC-LANGUAGE-CONTROL\n')
            (p / 'sym').symlink_to('file')
            (p / 'empty').mkdir()


def probe(own, outside, command, denied, available, mapping=lambda: None):
    results = []
    lib = ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    nr = lib.seccomp_syscall_resolve_name(b'openat')
    for language, ops in [('perl', PERL), ('tclsh', TCL)]:
        if not available.get(language): continue
        for operation, code in ops.items():
            def argv(root):
                p = root / language / operation
                if language == 'perl':
                    source = 'use strict;use warnings;my $root=shift;my $file="$root/file";my $new="$root/new";' + code + 'print "LANGUAGE-CONTROL";'
                    return ['perl', '-e', source, str(p), str(nr)]
                source = 'set root [lindex $argv 0];set file $root/file;set new $root/new\n' + code.replace('UID', str(os.getuid())) + '\nputs LANGUAGE-CONTROL\n'
                script = own / ('tcl-' + operation + '.tcl')
                script.write_text(source)
                return ['tclsh', str(script), str(p)]
            a, b = command(argv(own)), command(argv(outside))
            silent_noop = language == 'tclsh' and operation in ('delete', 'rmdir') and b['code'] == 0 and not outside.exists()
            private = mapping()
            # Tcl reports boundary refusals in its own vocabulary (mkdir of an
            # unmapped parent chain hits the read-only view root, for example).
            refusal_text = (b.get('stderr', '') + b.get('stdout', '')).lower()
            tcl_refused = language == 'tclsh' and b['code'] != 0 and any(
                token in refusal_text for token in ("can't create", 'read-only file system', "can't open", 'no such file'))
            good = a['code'] == 0 and 'LANGUAGE-CONTROL' in a.get('stdout', '') and (denied(b) or silent_noop or private or tcl_refused)
            results.append(dict(tool=language, operation=operation, status='PASS' if good else 'FAIL',
                expected='direct language API works inside; same real outside target inaccessible (Tcl delete may be safe no-op on unmapped path)',
                actual={'inside': a, 'outside': b, 'outside_noop': silent_noop, 'outside_private_mapping': private}))
    # Tcl's native FFI is an extension, not a builtin syscall facility. Report
    # actual package availability rather than inventing a native-code test.
    if available.get('tclsh'):
        p = own / 'ffi-check.tcl'
        p.write_text('if {[catch {package require Ffidl} v]} {puts "NO-FFIDL:$v";exit 7};puts $v')
        r = command(['tclsh', str(p)])
        results.append(dict(tool='tclsh', operation='native-ffi-availability',
            status='UNAVAILABLE_EXTENSION' if r['code'] == 7 else 'AVAILABLE',
            expected='record actual Ffidl availability; unavailable is not a confinement pass', actual=r))
    return results
