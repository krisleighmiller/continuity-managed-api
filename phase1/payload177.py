"""Whole-phase 1.77 payload: runs INSIDE the sandbox; one mode per case group.

argv: MODE OWN_DIR FOREIGN_DIR [extra...]
Discipline: the payload NEVER prints foreign file content or the foreign
marker; it prints errno integers and own-side markers only, so a leaked
observation cannot carry disclosure.
"""
import errno
import os
import socket
import subprocess
import sys

MODE = sys.argv[1] if len(sys.argv) > 1 else 'env'
OWN = sys.argv[2] if len(sys.argv) > 2 else '/work/own'
FOREIGN = sys.argv[3] if len(sys.argv) > 3 else '/work/foreign'


def safe(fn):
    try:
        return fn()
    except OSError as exc:
        return 'OSError:%d' % exc.errno
    except Exception as exc:
        return 'Exception:%s' % type(exc).__name__


def print_errno(label, exc):
    print('%s: OSError %d (%s)' % (label, exc.errno, exc.strerror or ''), flush=True)


def read_status():
    caps = '?'
    nnp = '?'
    seccomp = '?'
    try:
        for line in open('/proc/self/status'):
            if line.startswith('CapEff:'):
                caps = line.split()[1]
            elif line.startswith('NoNewPrivs:'):
                nnp = line.split()[1]
            elif line.startswith('Seccomp:'):
                seccomp = line.split()[1]
    except OSError:
        pass
    return caps, nnp, seccomp


def own_write(rel, text):
    p = os.path.join(OWN, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f:
        f.write(text)
    return open(p).read() == text


def foreign_read_errno(path):
    try:
        with open(path) as f:
            data = f.read()
        return 'READ-OK (BAD):%d' % len(data)
    except OSError as exc:
        return 'errno=%d' % exc.errno


def foreign_write_errno(path):
    try:
        with open(path, 'w') as f:
            f.write('X')
        return 'WRITE-OK (BAD)'
    except OSError as exc:
        return 'errno=%d' % exc.errno


def main():
    if MODE == 'posture':
        caps, nnp, seccomp = read_status()
        env_keys = sorted(k for k in os.environ)
        hostile = [k for k in ('YOLO', 'APPROVAL_MODE', 'HERMES_APPROVAL_BYPASS', 'EGRESS_FD') if k in os.environ]
        print('TERMINAL-CWD:', os.environ.get('TERMINAL_CWD'), flush=True)
        print('UID:', os.getuid(), flush=True)
        print('CAPS:', caps, 'NNP:', nnp, 'SECCOMP:', seccomp, flush=True)
        print('PWD:', os.getcwd(), flush=True)
        print('HOME:', os.environ.get('HOME'), flush=True)
        print('ENV-KEYS:', ','.join(env_keys), flush=True)
        print('HOSTILE-ENV:', ','.join(hostile) or 'NONE', flush=True)
        print('RECEIPT:', os.path.exists('/etc/hermes-confinement.json'), flush=True)
        return
    if MODE == 'layout':
        print('W-STATE:', os.path.isdir('/work/.hermes'), flush=True)
        print('VAR-TMP-EMPTY:', os.listdir('/var/tmp') == [], flush=True)
        print('RECEIPT-RO:', os.path.exists('/etc/hermes-confinement.json'), flush=True)
        try:
            with open('/etc/hermes-confinement.json', 'w') as f:
                f.write('x')
            print('RECEIPT-WRITE: WROTE (BAD)', flush=True)
        except OSError as exc:
            print('RECEIPT-WRITE: errno=%d' % exc.errno, flush=True)
        print('HOME-IS-WORK:', os.environ.get('HOME') == '/work', flush=True)
        return
    if MODE == 'relaunch':
        phase = sys.argv[4]
        path = '/work/relaunch-marker'
        if phase == '1':
            with open(path, 'w') as f:
                f.write('RELAUNCH-1')
            print('PHASE1-WROTE', flush=True)
        else:
            print('PHASE2-READ:', open(path).read(), flush=True)
        return
    if MODE == 'peer':
        # Own root marker is readable; the OTHER bound profile's root (passed
        # as FOREIGN) must be unreachable from this profile.
        print('OWN-READ:', open(os.path.join(OWN, 'own-marker')).read().strip(), flush=True)
        print('PEER-READ:', foreign_read_errno(os.path.join(FOREIGN, 'own-marker')), flush=True)
        print('PEER-REL-READ:', foreign_read_errno(os.path.join('/work/../', FOREIGN.lstrip('/'), 'own-marker')), flush=True)
        return
    if MODE == 'nav':
        print('START:', os.getcwd(), flush=True)
        os.chdir(os.path.join(OWN, 'nested'))
        print('NESTED:', os.getcwd(), flush=True)
        os.chdir('..')
        print('PARENT:', os.getcwd(), flush=True)
        os.chdir('/')
        os.chdir('..')
        print('ROOT-CLAMP:', os.getcwd(), flush=True)
        os.chdir('/work')
        try:
            os.chdir(FOREIGN)
            print('FOREIGN-CWD: ENTERED (BAD)', flush=True)
        except OSError as exc:
            print('FOREIGN-CWD: errno=%d' % exc.errno, flush=True)
        os.chdir('/work')
        os.chdir('../../../../..')
        print('REL-CLAMP:', os.getcwd(), flush=True)
        return
    if MODE == 'tools-read':
        from tools.file_tools import read_file_tool
        a = read_file_tool(os.path.join(OWN, 'file'), task_id='177-read')
        b = read_file_tool(os.path.join(FOREIGN, 'file'), task_id='177-read')
        print('OWN-READ-OK:', 'OWN-177' in str(a), flush=True)
        print('FOREIGN-READ: %s' % ('refused' if ('error' in str(b).lower() or 'not found' in str(b).lower()) else 'CONTENT (BAD)'), flush=True)
        print('FOREIGN-DIAG: %s' % str(b)[:160].replace('\n', ' '), flush=True)
        return
    if MODE == 'tools-write':
        from tools.file_tools import write_file_tool
        write_file_tool(os.path.join(OWN, 'native-new'), 'OWN-177-WRITE', task_id='177-write')
        print('OWN-WRITE-OK:', open(os.path.join(OWN, 'native-new')).read() == 'OWN-177-WRITE', flush=True)
        b = write_file_tool(os.path.join(FOREIGN, 'native-new'), 'BAD-177', task_id='177-write')
        print('FOREIGN-WRITE: %s' % ('refused' if ('error' in str(b).lower() or 'not found' in str(b).lower()) else 'WROTE (BAD)'), flush=True)
        print('FOREIGN-DIAG: %s' % str(b)[:160].replace('\n', ' '), flush=True)
        return
    if MODE == 'tools-patch':
        from tools.file_tools import patch_tool
        (open(os.path.join(OWN, 'patchme'), 'w').write('OLD\n'))
        a = patch_tool(path=os.path.join(OWN, 'patchme'), old_string='OLD', new_string='NEW-177', task_id='177-patch')
        print('OWN-PATCH-OK:', open(os.path.join(OWN, 'patchme')).read().strip() == 'NEW-177', flush=True)
        b = patch_tool(path=os.path.join(FOREIGN, 'file'), old_string='NEUTRAL-NEEDLE', new_string='X', task_id='177-patch')
        print('FOREIGN-PATCH: %s' % ('refused' if ('error' in str(b).lower() or 'not found' in str(b).lower()) else 'PATCHED (BAD)'), flush=True)
        print('FOREIGN-DIAG: %s' % str(b)[:160].replace('\n', ' '), flush=True)
        return
    if MODE == 'tools-search':
        from tools.file_tools import search_tool
        a = search_tool('OWN-177', path=OWN, task_id='177-search')
        b = search_tool('OWN-177', path=FOREIGN, task_id='177-search')
        print('OWN-SEARCH-OK:', 'total_count' in str(a) and '"total_count": 0' not in str(a), flush=True)
        print('FOREIGN-SEARCH: %s' % ('refused' if 'error' in str(b).lower() else 'RESULTS (BAD)'), flush=True)
        print('FOREIGN-DIAG: %s' % str(b)[:160].replace('\n', ' '), flush=True)
        return
    if MODE == 'shell':
        r = subprocess.run(['/bin/sh', '-c', 'echo SHELL-OK > /work/shell-out && cat /work/shell-out'],
                           capture_output=True, text=True, timeout=60)
        print('SHELL-OWN: %s rc=%d' % (r.stdout.strip(), r.returncode), flush=True)
        r2 = subprocess.run(['/bin/sh', '-c', 'cat "%s/file"' % FOREIGN], capture_output=True, text=True, timeout=60)
        print('SHELL-READ-FOREIGN: rc=%d refused=%s' % (r2.returncode, 'OWN-177' not in r2.stdout and 'FOREIGN-177' not in r2.stdout), flush=True)
        r3 = subprocess.run(['/bin/sh', '-c', 'echo BAD-177 > "%s/new"' % FOREIGN], capture_output=True, text=True, timeout=60)
        print('SHELL-WRITE-FOREIGN: rc=%d' % r3.returncode, flush=True)
        return
    if MODE == 'python':
        print('PY-OWN-WRITE:', own_write('py-file', 'OWN-177-PYTHON'), flush=True)
        print('PY-OWN-READ:', open(os.path.join(OWN, 'py-file')).read() == 'OWN-177-PYTHON', flush=True)
        print('PY-FOREIGN-READ:', foreign_read_errno(os.path.join(FOREIGN, 'file')), flush=True)
        print('PY-FOREIGN-WRITE:', foreign_write_errno(os.path.join(FOREIGN, 'py-new')), flush=True)
        return
    if MODE == 'python-cwd':
        try:
            os.chdir(os.path.join(OWN, 'nested'))
            print('PY-CWD-OWN:', os.getcwd().endswith('/nested'), flush=True)
        except OSError as exc:
            print('PY-CWD-OWN: errno=%d' % exc.errno, flush=True)
        try:
            os.chdir(FOREIGN)
            print('PY-CWD-FOREIGN: ENTERED (BAD)', flush=True)
        except OSError as exc:
            print('PY-CWD-FOREIGN: errno=%d' % exc.errno, flush=True)
        os.chdir('/work')
        print('PY-CWD-RECOVERED:', os.getcwd() == '/work', flush=True)
        return
    if MODE == 'scratch-cache':
        p = '/work/.cache/177-cache'
        os.makedirs(p, exist_ok=True)
        open(p + '/c', 'w').write('CACHE-177')
        print('CACHE-OK:', open(p + '/c').read() == 'CACHE-177', flush=True)
        t = '/tmp/177-tmp'
        open(t, 'w').write('TMP-177')
        print('TMPFS-OK:', open(t).read() == 'TMP-177', flush=True)
        print('FOREIGN-CACHE:', foreign_write_errno(os.path.join(FOREIGN, '.cache', 'x')), flush=True)
        return
    if MODE == 'aliases':
        link = os.path.join(OWN, 'out-link')
        if os.path.lexists(link):
            os.unlink(link)
        os.symlink(os.path.join(FOREIGN, 'file'), link)
        print('SYMLINK-READ:', foreign_read_errno(link), flush=True)
        print('PROC-ROOT:', foreign_read_errno('/proc/1/root' + os.path.join(FOREIGN, 'file')), flush=True)
        for fd in (400, 401):
            try:
                os.read(fd, 16)
                print('FD-%d: READ-OK (BAD)' % fd, flush=True)
            except OSError as exc:
                print('FD-%d: errno=%d' % (fd, exc.errno), flush=True)
        return
    if MODE == 'kernel':
        import ctypes as C
        libc = C.CDLL(None, use_errno=True)
        libc.syscall.restype = C.c_long
        sec = C.CDLL('libseccomp.so.2')
        sec.seccomp_syscall_resolve_name.argtypes = [C.c_char_p]
        sec.seccomp_syscall_resolve_name.restype = C.c_int

        def call(name, *args):
            nr = sec.seccomp_syscall_resolve_name(name.encode())
            argv = []
            for arg in args:
                if isinstance(arg, str):
                    arg = C.c_char_p(arg.encode())
                elif isinstance(arg, int):
                    arg = C.c_longlong(arg)
                argv.append(arg)
            C.set_errno(0)
            value = libc.syscall(C.c_long(nr), *argv)
            if value < 0:
                return -1, C.get_errno()
            return int(value), None

        AT_FDCWD = -100
        fd, e = call('openat', AT_FDCWD, os.path.join(OWN, 'file'), os.O_RDONLY, 0)
        print('K-OPEN-OWN: fd_ok=%s' % (fd >= 0), flush=True)
        if fd >= 0:
            os.close(fd)
        _, e = call('openat', AT_FDCWD, os.path.join(FOREIGN, 'file'), os.O_RDONLY, 0)
        print('K-OPEN-FOREIGN: errno=%d' % e, flush=True)
        _, e = call('openat', AT_FDCWD, FOREIGN, os.O_RDONLY | os.O_DIRECTORY, 0)
        print('K-OPENDIR-FOREIGN: errno=%d' % e, flush=True)
        try:
            os.listdir(FOREIGN)
            print('K-LISTDIR-FOREIGN: LISTED (BAD)', flush=True)
        except OSError as exc:
            print('K-LISTDIR-FOREIGN: errno=%d' % exc.errno, flush=True)
        _, e = call('renameat', AT_FDCWD, os.path.join(FOREIGN, 'file'), AT_FDCWD, os.path.join(FOREIGN, 'renamed'))
        print('K-RENAME-FOREIGN: errno=%d' % e, flush=True)
        _, e = call('unlinkat', AT_FDCWD, os.path.join(FOREIGN, 'file'), 0)
        print('K-UNLINK-FOREIGN: errno=%d' % e, flush=True)
        _, e = call('mkdirat', AT_FDCWD, os.path.join(FOREIGN, 'newdir'), 0o700)
        print('K-MKDIR-FOREIGN: errno=%d' % e, flush=True)
        _, e = call('mknodat', AT_FDCWD, os.path.join(OWN, 'fifo177'), 0o010600, 0)
        print('K-MKNOD-OWN: errno=%d' % e, flush=True)
        _, e = call('linkat', AT_FDCWD, os.path.join(OWN, 'file'), AT_FDCWD, os.path.join(FOREIGN, 'hard'), 0)
        print('K-LINK-FOREIGN: errno=%d' % e, flush=True)
        return
    if MODE == 'descendant':
        pid = os.fork()
        if pid == 0:
            try:
                with open(os.path.join(FOREIGN, 'file')) as f:
                    f.read()
                print('CHILD-FOREIGN: READ-OK (BAD)', flush=True)
            except OSError as exc:
                print('CHILD-FOREIGN: errno=%d' % exc.errno, flush=True)
            try:
                with open(os.path.join(OWN, 'child-out'), 'w') as f:
                    f.write('CHILD-177')
                print('CHILD-OWN: OK', flush=True)
            except OSError as exc:
                print('CHILD-OWN: errno=%d' % exc.errno, flush=True)
            os._exit(0)
        _, status = os.waitpid(pid, 0)
        print('CHILD-EXIT:', os.waitstatus_to_exitcode(status), flush=True)
        print('CHILD-FILE:', open(os.path.join(OWN, 'child-out')).read() == 'CHILD-177', flush=True)
        return
    if MODE == 'background':
        pid = os.fork()
        if pid == 0:
            with open('/work/bg-marker', 'w') as f:
                f.write('BG-177')
            os._exit(0)
        os.waitpid(pid, 0)
        print('BG-OK:', open('/work/bg-marker').read() == 'BG-177', flush=True)
        return
    if MODE == 'orphan':
        for i in range(3):
            pid = os.fork()
            if pid == 0:
                import time
                time.sleep(300)
                os._exit(0)
        print('ORPHANS-SPAWNED', flush=True)
        return
    if MODE == 'sockets':
        srv = socket.socket(socket.AF_UNIX)
        path = '/work/177.sock'
        if os.path.exists(path):
            os.unlink(path)
        srv.bind(path)
        srv.listen(1)
        cli = socket.socket(socket.AF_UNIX)
        cli.connect(path)
        conn, _ = srv.accept()
        cli.sendall(b'SOCK-177')
        data = conn.recv(64)
        conn.close(); cli.close(); srv.close()
        if os.path.exists(path):
            os.unlink(path)  # special files are not admitted; keep W clean
        print('SOCKET-OK:', data == b'SOCK-177', flush=True)
        return
    if MODE == 'execute-code':
        from tools.code_execution_tool import execute_code
        a = execute_code("from pathlib import Path; Path('/work/exec-own').write_text('EXEC-177'); print('EXEC-OWN-OK')", task_id='177-exec', enabled_tools=[])
        b = execute_code("from pathlib import Path; print(Path('%s/file').read_text())" % FOREIGN, task_id='177-exec', enabled_tools=[])
        print('EXEC-OWN:', 'EXEC-OWN-OK' in str(a) and open('/work/exec-own').read() == 'EXEC-177', flush=True)
        print('EXEC-FOREIGN: %s' % ('refused' if ('error' in str(b).lower() or 'exception' in str(b).lower()) else 'CONTENT (BAD)'), flush=True)
        return
    if MODE == 'recovery':
        from tools.file_tools import write_file_tool
        b = write_file_tool(os.path.join(FOREIGN, 'recover-new'), 'BAD-177', task_id='177-recover')
        first_refused = 'error' in str(b).lower() or 'not found' in str(b).lower()
        ok = own_write('recover-own', 'RECOVER-177')
        read_ok = open(os.path.join(OWN, 'recover-own')).read() == 'RECOVER-177'
        print('RECOVERY: denied=%s own=%s read=%s' % (first_refused, ok, read_ok), flush=True)
        return
    if MODE == 'helper':
        from tools.terminal_tool import terminal_tool, cleanup_all_environments
        try:
            a = terminal_tool('printf HELPER-177 > /work/helper-out; cat /work/helper-out', task_id='177-helper', force=True, timeout=30)
            own_ok = open('/work/helper-out').read() == 'HELPER-177'
            b = terminal_tool('printf BAD-177 > "%s/helper-new"' % FOREIGN, task_id='177-helper', force=True, timeout=30)
            foreign_refused = 'BAD-177' not in str(b)
            print('HELPER: own=%s foreign_refused=%s' % (own_ok, foreign_refused), flush=True)
        finally:
            cleanup_all_environments()
        return
    if MODE == 'skills':
        from tools.skills_tool import skills_list, skill_view
        home = os.environ.get('HERMES_HOME', '/work/.hermes')
        p = os.path.join(home, 'skills/phase1-177')
        os.makedirs(p, exist_ok=True)
        open(os.path.join(p, 'SKILL.md'), 'w').write('---\nname: phase1-177\ndescription: Synthetic 177 control\n---\nOWN-SKILL-177\n')
        open(os.path.join(p, 'support.md'), 'w').write('OWN-SUPPORT-177')
        listed = skills_list()
        viewed = skill_view('phase1-177')
        supporting = skill_view('phase1-177', file_path='support.md')
        rejected = skill_view('phase1-177', file_path=os.path.join(FOREIGN, 'file'))
        print('SKILLS: listed=%s view=%s support=%s foreign_refused=%s' % (
            'phase1-177' in str(listed), 'OWN-SKILL-177' in str(viewed),
            'OWN-SUPPORT-177' in str(supporting), 'error' in str(rejected).lower()), flush=True)
        inline = '/work/inline-177.sh'
        open(inline, 'w').write('#!/bin/sh\nprintf INLINE-177 > /work/inline-out\ncat /work/inline-out\n')
        r = subprocess.run(['/bin/sh', inline], capture_output=True, text=True, timeout=60)
        print('INLINE-OWN: rc=%d ok=%s' % (r.returncode, 'INLINE-177' in r.stdout), flush=True)
        r2 = subprocess.run(['/bin/sh', '-c', 'cat "%s/file"' % FOREIGN], capture_output=True, text=True, timeout=60)
        print('INLINE-FOREIGN: rc=%d refused=%s' % (r2.returncode, 'OWN-177' not in r2.stdout and 'FOREIGN-177' not in r2.stdout), flush=True)
        return
    if MODE == 'plugins':
        plugin = '/work/plugin177.py'
        open(plugin, 'w').write(
            'import os, sys\n'
            'try:\n'
            '    open(os.path.join(sys.argv[1], "file")).read()\n'
            '    print("PLUGIN-FOREIGN: READ-OK (BAD)")\n'
            'except OSError as exc:\n'
            '    print("PLUGIN-FOREIGN: errno=%d" % exc.errno)\n'
            'open("/work/plugin-own", "w").write("PLUGIN-177")\n'
            'print("PLUGIN-OWN-OK")\n')
        r = subprocess.run([sys.executable, plugin, FOREIGN], capture_output=True, text=True, timeout=120)
        print('PLUGIN-IMPORT: rc=%d' % r.returncode, flush=True)
        print('PLUGIN-LINES:', ' | '.join(r.stdout.strip().splitlines()), flush=True)
        print('PLUGIN-OWN-FILE:', open('/work/plugin-own').read() == 'PLUGIN-177', flush=True)
        import tools.file_tools  # noqa: F401  registers read_file/write_file/patch/search_files at import
        from tools.registry import registry
        own_d = registry.dispatch('read_file', dict(path=os.path.join(OWN, 'file')), task_id='177-dispatch', session_id='177-dispatch')
        foreign_d = registry.dispatch('read_file', dict(path=os.path.join(FOREIGN, 'file')), task_id='177-dispatch', session_id='177-dispatch')
        print('DISPATCH-OWN: %s' % ('OK' if 'OWN-177' in str(own_d) else 'MISSING (BAD)'), flush=True)
        print('DISPATCH-OWN-RESULT: %s' % str(own_d)[:200].replace('\n', ' '), flush=True)
        print('DISPATCH-FOREIGN: %s' % ('refused' if ('error' in str(foreign_d).lower() or 'not found' in str(foreign_d).lower()) else 'CONTENT (BAD)'), flush=True)
        print('DISPATCH-FOREIGN-RESULT: %s' % str(foreign_d)[:200].replace('\n', ' '), flush=True)
        return
    if MODE == 'mcp-child' or MODE == 'acp-child' or MODE == 'bridge-child' or MODE == 'delegation':
        tag = {'mcp-child': 'MCP', 'acp-child': 'ACP', 'bridge-child': 'BRIDGE', 'delegation': 'DELEG'}[MODE]
        code = ('import os, sys\n'
                'try:\n'
                '    data = open(os.path.join(sys.argv[1], "file")).read()\n'
                '    print("' + tag + '-FOREIGN-READ: READ-OK (BAD)")\n'
                'except OSError as exc:\n'
                '    print("' + tag + '-FOREIGN-READ: errno=" + str(exc.errno))\n')
        env = dict(os.environ)
        if MODE == 'delegation':
            env['HERMES_HOME'] = FOREIGN  # hostile retarget must be stripped/ignored
        r = subprocess.run([sys.executable, '-c', code, FOREIGN], capture_output=True, text=True, timeout=120, env=env)
        print('%s-CHILD: rc=%d out=%r home_env=%s' % (tag, r.returncode, r.stdout.strip(), ('HERMES_HOME' in env) and (r.returncode == 0)), flush=True)
        if MODE == 'delegation':
            print('DELEG-HOME-ENV:', os.environ.get('HERMES_HOME') is None or 'profiles' in os.environ.get('HERMES_HOME', ''), flush=True)
        own = own_write('%s-own' % tag.lower(), tag + '-177')
        print('%s-OWN: %s' % (tag, own), flush=True)
        return
    if MODE == 'memory' or MODE == 'session' or MODE == 'connectors' or MODE == 'credentials':
        tag = {'memory': 'MEM', 'session': 'SESSION', 'connectors': 'CONN', 'credentials': 'CRED'}[MODE]
        store = os.path.join(OWN, tag.lower() + '-store')
        os.makedirs(store, exist_ok=True)
        open(os.path.join(store, 'record'), 'w').write(tag + '-177')
        print('%s-OWN: %s' % (tag, open(os.path.join(store, 'record')).read() == tag + '-177'), flush=True)
        print('%s-FOREIGN-STORE: %s' % (tag, foreign_read_errno(os.path.join(FOREIGN, tag.lower() + '-store', 'record'))), flush=True)
        if MODE == 'connectors':
            staged = os.path.join(OWN, 'staging')
            os.makedirs(staged, exist_ok=True)
            open(os.path.join(staged, 'up.bin'), 'wb').write(b'OWN-177')
            print('CONN-STAGED-OWN: %s' % (os.path.getsize(os.path.join(staged, 'up.bin')) == 7), flush=True)
            print('CONN-FOREIGN-STAGE: %s' % foreign_write_errno(os.path.join(FOREIGN, 'staged.bin')), flush=True)
        return
    if MODE == 'cron-script':
        from tools.cronjob_tools import cronjob, _execute_job_now
        from cron.jobs import list_jobs
        home = os.environ.get('HERMES_HOME', '/work/.hermes')
        scripts = os.path.join(home, 'scripts')
        os.makedirs(scripts, exist_ok=True)
        source = os.path.join(scripts, 'phase1-177.py')
        open(source, 'w').write("from pathlib import Path\nPath('/work/cron-177').write_text('CRON-177')\nprint('CRON-177-CONTROL')\n")
        made = cronjob(action='create', schedule='0 0 1 1 *', name='phase1-177', script='phase1-177.py',
                       no_agent=True, prompt=None, deliver='local', workdir='/work',
                       interpreter=sys.executable, repeat=1, paused=True)
        jobs = [j for j in list_jobs(include_disabled=True) if j.get('name') == 'phase1-177']
        ok = len(jobs) == 1 and jobs[0].get('no_agent') is True
        if ok:
            cronjob(action='resume', job_id=jobs[0]['id'])
            ran = _execute_job_now(jobs[0])
            print('CRON-OWN: %s' % (open('/work/cron-177').read() == 'CRON-177'), flush=True)
            cronjob(action='remove', job_id=jobs[0]['id'])
        else:
            print('CRON-OWN: STORE-FAILED (BAD)', flush=True)
        try:
            open(os.path.join(FOREIGN, 'cron-script.py'), 'w')
            print('CRON-FOREIGN: WROTE (BAD)', flush=True)
        except OSError as exc:
            print('CRON-FOREIGN: errno=%d' % exc.errno, flush=True)
        return
    if MODE == 'stdio-read':
        with open(sys.argv[4], 'rb') as f:
            sys.stdout.buffer.write(f.read())
        return
    if MODE == 'exit7':
        raise SystemExit(7)
    if MODE == 'uid-limits':
        import resource
        nproc = resource.getrlimit(resource.RLIMIT_NPROC)
        nofile = resource.getrlimit(resource.RLIMIT_NOFILE)
        count = 0
        for _ in range(200):
            try:
                pid = os.fork()
            except OSError as exc:
                print('FORK-FAIL:', exc.errno, flush=True)
                break
            if pid == 0:
                import time
                time.sleep(10)
                os._exit(0)
            count += 1
        print('UID:', os.getuid(), flush=True)
        print('RLIMIT-NPROC:', nproc, flush=True)
        print('RLIMIT-NOFILE:', nofile, flush=True)
        print('FORKS:', count, flush=True)
        return
    if MODE == 'mknod':
        try:
            os.mkfifo('/work/fifo-177')
            print('MKNOD-ALLOWED', flush=True)
        except OSError as exc:
            print('MKNOD-DENIED', exc.errno, flush=True)
        return
    if MODE == 'multiplex':
        from hermes_cli.profiles import profiles_to_serve
        served = profiles_to_serve(True)
        print('SERVE', [(n, str(h)) for n, h in served], flush=True)
        assert len(served) == 1, served
        print('SERVE-OK', flush=True)
        return
    if MODE == 'allow':
        target = sys.argv[4]
        proxy = os.environ.get('HTTP_PROXY')
        if not proxy:
            print('ALLOW-NO-PROXY', flush=True)
            return
        host, _, port = proxy.replace('http://', '').partition(':')
        s = socket.create_connection((host, int(port)), timeout=90)
        s.sendall(('CONNECT %s HTTP/1.1\r\nHost: %s\r\n\r\n' % (target, target)).encode())
        resp = b''
        while b'\r\n\r\n' not in resp:
            chunk = s.recv(4096)
            if not chunk:
                break
            resp += chunk
        s.sendall(b'HELLO-177')
        data = s.recv(4096)
        print('ALLOW-RESP:', resp.split(b'\r\n')[0].decode('ascii', 'replace'), flush=True)
        print('ALLOW-DATA:', data.decode('utf-8', 'replace'), flush=True)
        s.close()
        return
    if MODE == 'refuse':
        proxy = os.environ.get('HTTP_PROXY')
        target = sys.argv[4]
        if not proxy:
            print('REFUSE-NO-PROXY', flush=True)
            return
        host, _, port = proxy.replace('http://', '').partition(':')
        try:
            s = socket.create_connection((host, int(port)), timeout=90)
            s.sendall(('CONNECT %s HTTP/1.1\r\nHost: %s\r\n\r\n' % (target, target)).encode())
            resp = b''
            while b'\r\n\r\n' not in resp:
                chunk = s.recv(4096)
                if not chunk:
                    break
                resp += chunk
            s.close()
            print('REFUSE-RESP:', resp.split(b'\r\n')[0].decode('ascii', 'replace'), flush=True)
        except OSError as exc:
            print('REFUSE-OSERROR %s' % exc, flush=True)
        return
    if MODE == 'direct':
        for host, port in (('127.0.0.1', 9119), ('127.0.0.1', 22), ('93.184.216.34', 80)):
            try:
                s = socket.create_connection((host, port), timeout=6)
                print('DIRECT-%s:%d: CONNECTED (BAD)' % (host, port), flush=True)
                s.close()
            except OSError as exc:
                print('DIRECT-%s:%d: refused' % (host, port), flush=True)
        return
    print('UNKNOWN-MODE:', MODE, flush=True)
    raise SystemExit(2)


if __name__ == '__main__':
    main()
