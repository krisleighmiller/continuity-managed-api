"""Payload runs INSIDE the sandbox; exercises the egress boundary per mode."""
import os
import signal
import socket
import ssl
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
    if MODE == 'allow':
        target = sys.argv[2]
        s, resp = proxy_connect(target)
        if s is None:
            print('ALLOW-NO-PROXY', flush=True)
            return
        s.sendall(b'HELLO-1B02')
        data = s.recv(4096)
        print('ALLOW-RESP:', resp.split(b'\r\n')[0].decode('ascii', 'replace'), flush=True)
        print('ALLOW-DATA:', data.decode('utf-8', 'replace'), flush=True)
        s.close()
    elif MODE == 'refuse':
        print('REFUSE-RESP:', status_line(sys.argv[2]), flush=True)
    elif MODE == 'concurrent':
        for target in sys.argv[2:4]:
            print('CONCURRENT', target, '->', status_line(target), flush=True)
    elif MODE == 'dnsless':
        print('RESOLVCONF-EXISTS:', os.path.exists('/etc/resolv.conf'), flush=True)
        try:
            socket.getaddrinfo('example.com', 443)
            print('GAI-FAILED: False', flush=True)
        except OSError:
            print('GAI-FAILED: True', flush=True)
    elif MODE == 'netns':
        for port in (9119, 22):
            try:
                s = socket.create_connection(('127.0.0.1', port), timeout=5)
                print('NETNS-%d: OK (BAD)' % port, flush=True)
                s.close()
            except OSError as exc:
                print('NETNS-%d: refused %s' % (port, exc), flush=True)
    elif MODE == 'env':
        print('EGRESS_FD-in-env:', 'EGRESS_FD' in os.environ, flush=True)
        print('HTTP_PROXY:', os.environ.get('HTTP_PROXY'), flush=True)
        print('NO_PROXY:', repr(os.environ.get('NO_PROXY')),
              repr(os.environ.get('no_proxy')), flush=True)
        print('SSL_CERT_FILE:', os.environ.get('SSL_CERT_FILE'), flush=True)
        try:
            ctx = ssl.create_default_context()
            print('CA-CERTS:', len(ctx.get_ca_certs()), flush=True)
        except Exception as exc:
            print('CA-ERROR:', exc, flush=True)
        with open('/proc/self/status') as f:
            lines = {l.split(':', 1)[0]: l.split(':', 1)[1].strip()
                     for l in f if ':' in l}
        print('POSTURE:', os.getuid(), lines.get('CapEff'), lines.get('NoNewPrivs'),
              lines.get('Seccomp'), flush=True)
    elif MODE == 'exit7':
        raise SystemExit(7)
    elif MODE == 'sig15':
        os.kill(os.getpid(), signal.SIGTERM)
        raise SystemExit(99)
    elif MODE == 'writes-marker':
        with open('/work/should-not-exist', 'w') as f:
            f.write('BAD')
        print('MARKER-WRITTEN', flush=True)


if __name__ == '__main__':
    main()
