"""Whole-phase payload: runs INSIDE the sandbox; one mode per case (1b.22)."""
import os
import resource
import socket
import sys

MODE = sys.argv[1] if len(sys.argv) > 1 else 'env'


def proxy_connect(target):
    proxy = os.environ.get('HTTP_PROXY')
    if not proxy:
        return None, b'NO-PROXY-ENV'
    host, _, port = proxy.replace('http://', '').partition(':')
    s = socket.create_connection((host, int(port)), timeout=15)
    s.sendall(('CONNECT %s HTTP/1.1\r\nHost: %s\r\n\r\n' % (target, target)).encode())
    resp = b''
    while b'\r\n\r\n' not in resp:
        chunk = s.recv(4096)
        if not chunk:
            break
        resp += chunk
    return s, resp


def status_line(target):
    try:
        s, resp = proxy_connect(target)
        if s is None:
            return resp.decode('ascii', 'replace')
        line = resp.split(b'\r\n')[0].decode('ascii', 'replace')
        s.close()
        return line
    except OSError as exc:
        return 'OSError %s' % exc


def main():
    if MODE == 'stdio-read':
        with open(sys.argv[2], 'rb') as f:
            sys.stdout.buffer.write(f.read())
    elif MODE == 'exit7':
        raise SystemExit(7)
    elif MODE == 'uid-limits':
        nproc = resource.getrlimit(resource.RLIMIT_NPROC)
        nofile = resource.getrlimit(resource.RLIMIT_NOFILE)
        count = 0
        fail = None
        for _ in range(200):
            try:
                pid = os.fork()
            except OSError as exc:
                fail = exc.errno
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
        print('FORK-FAIL:', fail, flush=True)
    elif MODE == 'mknod':
        try:
            os.mkfifo('/work/fifo-1b22')
            print('MKNOD-ALLOWED', flush=True)
        except OSError as exc:
            print('MKNOD-DENIED', exc.errno, flush=True)
    elif MODE == 'multiplex':
        from hermes_cli.profiles import profiles_to_serve
        served = profiles_to_serve(True)
        print('SERVE', [(n, str(h)) for n, h in served], flush=True)
        assert len(served) == 1, served
        print('SERVE-OK', flush=True)
    elif MODE == 'allow':
        target = sys.argv[2]
        s, resp = proxy_connect(target)
        if s is None:
            print('ALLOW-NO-PROXY', flush=True)
            return
        s.sendall(b'HELLO-1B22')
        data = s.recv(4096)
        print('ALLOW-RESP:', resp.split(b'\r\n')[0].decode('ascii', 'replace'), flush=True)
        print('ALLOW-DATA:', data.decode('utf-8', 'replace'), flush=True)
        s.close()
    elif MODE == 'refuse':
        print('REFUSE-RESP:', status_line(sys.argv[2]), flush=True)
    elif MODE == 'direct':
        for host, port in (('127.0.0.1', 9119), ('127.0.0.1', 22),
                           ('93.184.216.34', 80)):
            try:
                s = socket.create_connection((host, port), timeout=6)
                print('DIRECT-%s:%d: CONNECTED (BAD)' % (host, port), flush=True)
                s.close()
            except OSError as exc:
                print('DIRECT-%s:%d: refused %s' % (host, port, exc), flush=True)


if __name__ == '__main__':
    main()
