"""PTY case: run `profile run <profile> -- /bin/sh` under a real pty and verify
a typed command executes. Proves the stdio-inherit plumbing a REPL/TUI needs."""
import fcntl
import os
import pty
import select
import sys
import termios
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b01_launch import ROOT, environment, PROFILE

label = sys.argv[1]
env = environment()
master, slave = pty.openpty()
pid = os.fork()
if pid == 0:
    os.setsid()
    os.dup2(slave, 0)
    os.dup2(slave, 1)
    os.dup2(slave, 2)
    fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    if slave > 2:
        os.close(slave)
    os.chdir(str(ROOT))
    os.execve(str(ROOT / '.venv/bin/python'),
              ['.venv/bin/python', '-m', 'hermes_cli.main', 'profile', 'run',
               PROFILE, '--', '/bin/sh'], env)
os.close(slave)

buf = b''
deadline = time.time() + 900
got_prompt = False
while time.time() < deadline:
    r, _, _ = select.select([master], [], [], 2)
    if r:
        try:
            buf += os.read(master, 4096)
        except OSError:
            break
    if b'$ ' in buf or b'# ' in buf:
        got_prompt = True
        break
os.write(master, b'echo TTY-SHELL-ALIVE; exit\n')
time.sleep(2)
tail = b''
try:
    while True:
        r, _, _ = select.select([master], [], [], 1)
        if not r:
            break
        try:
            tail += os.read(master, 4096)
        except OSError:
            break
except Exception:
    pass
_, status = os.waitpid(pid, 0)
os.close(master)
full = buf + tail
print('pty_exit_status=', os.waitstatus_to_exitcode(status), sep='')
print('pty_got_prompt=', got_prompt, sep='')
print('pty_sees_alive=', b'TTY-SHELL-ALIVE' in full, sep='')
print('pty_out=', full.decode('utf-8', 'replace')[-400:])
raise SystemExit(0 if (got_prompt and os.waitstatus_to_exitcode(status) == 0
                       and b'TTY-SHELL-ALIVE' in full) else 1)
