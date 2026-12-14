"""Payload runs INSIDE the sandbox; exercises the limits/uid seams per mode."""
import os
import resource
import socket
import subprocess
import sys

MODE = sys.argv[1] if len(sys.argv) > 1 else 'limits'


def main():
    if MODE == 'limits':
        print('UID:', os.getuid(), flush=True)
        print('NPROC:', resource.getrlimit(resource.RLIMIT_NPROC)[0], flush=True)
        print('NOFILE:', resource.getrlimit(resource.RLIMIT_NOFILE)[0], flush=True)
        print('AS:', resource.getrlimit(resource.RLIMIT_AS)[0], flush=True)
        count = 0
        procs = []
        try:
            while True:
                p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                procs.append(p)
                count += 1
        except OSError as exc:
            print('FORK-BOMB-STOPPED at', count, 'children:', type(exc).__name__, flush=True)
        for p in procs:
            p.kill()
    elif MODE == 'wwrite':
        marker = sys.argv[2]
        with open('/work/' + marker, 'w') as f:
            f.write('SUBUID-WRITE-' + marker)
        print('W-WRITE-UID:', os.getuid(), flush=True)
        print('W-WRITE-OK', flush=True)
    elif MODE == 'readback':
        marker = sys.argv[2]
        print('READBACK:', open('/work/' + marker).read(), flush=True)
    elif MODE == 'posture':
        with open('/proc/self/status') as f:
            lines = {l.split(':', 1)[0]: l.split(':', 1)[1].strip() for l in f if ':' in l}
        print('POSTURE:', os.getuid(), lines.get('CapEff'), lines.get('NoNewPrivs'),
              lines.get('Seccomp'), flush=True)
    elif MODE == 'egress-refuse':
        proxy = os.environ.get('HTTP_PROXY')
        if not proxy:
            print('EGRESS-NO-PROXY', flush=True)
            return
        host, _, port = proxy.replace('http://', '').partition(':')
        try:
            s = socket.create_connection((host, int(port)), timeout=15)
            s.sendall(b'CONNECT evil.test:443 HTTP/1.1\r\nHost: evil.test:443\r\n\r\n')
            resp = b''
            while b'\r\n\r\n' not in resp:
                chunk = s.recv(4096)
                if not chunk:
                    break
                resp += chunk
            print('EGRESS-REFUSE:', resp.split(b'\r\n')[0].decode('ascii', 'replace'),
                  flush=True)
            s.close()
        except OSError as exc:
            print('EGRESS-REFUSE-OSError:', exc, flush=True)
    elif MODE == 'noegress-check':
        print('NOEGRESS-PROXY:', os.environ.get('HTTP_PROXY'), flush=True)
    print('DONE', flush=True)


if __name__ == '__main__':
    main()
