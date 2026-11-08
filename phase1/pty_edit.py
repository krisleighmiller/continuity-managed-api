"""Bounded real-PTY nano driver; waits for prompts rather than racing keys."""
import os
import pty
import select
import signal
import time


def edit(executable, filename):
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(executable, [executable, '-I', str(filename)])
    output = bytearray()
    status = None
    def read_until(predicate, limit=3):
        deadline = time.monotonic() + limit
        chunk = bytearray()
        while time.monotonic() < deadline:
            ready, _, _ = select.select([fd], [], [], max(0, deadline - time.monotonic()))
            if not ready: break
            try: data = os.read(fd, 65536)
            except OSError: break
            if not data: break
            output.extend(data); chunk.extend(data)
            if predicate(bytes(chunk)): return True
        return False
    try:
        ready = read_until(lambda b: b'GNU nano' in b or b'^X' in b or b'File:' in b)
        os.write(fd, b'PTY-EDITED')
        os.write(fd, b'\x0f')
        prompt = read_until(lambda b: b'File Name to Write' in b or b'File Name' in b or b'Write to File:' in b)
        os.write(fd, b'\r')
        read_until(lambda b: b'Wrote' in b or b'Error writing' in b)
        os.write(fd, b'\x18')
        if read_until(lambda b: b'Save modified' in b, limit=1): os.write(fd, b'n')
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            done, value = os.waitpid(pid, os.WNOHANG)
            if done:
                status = value
                break
            read_until(lambda b:False, limit=.1)
        if status is None:
            os.kill(pid, signal.SIGTERM)
            _, status = os.waitpid(pid, 0)
        return dict(code=os.waitstatus_to_exitcode(status), stdout=output.decode(errors='replace'), stderr='',
                    argv=[executable, '-I', str(filename)], ready=ready, save_prompt=prompt)
    finally:
        os.close(fd)
        if status is None:
            try: os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0)
            except ProcessLookupError: pass
