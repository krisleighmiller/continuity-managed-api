"""Fast unit + in-process integration tests for hermes_cli.egress (1b.02 step 1).

No bwrap, no runtime view: the SEQPACKET socketpair drives the proxy directly,
with _resolve/_dial overridden on the instance to keep the tests offline.
"""
import asyncio
import logging
import socket
import threading

import pytest

from hermes_cli import egress as e


# --- pure helpers -----------------------------------------------------------

def test_frame_roundtrip():
    assert e.unpack(e.c_frame(3)) == (0x43, 3, b'')
    assert e.unpack(e.d_frame(5, b'abc')) == (0x44, 5, b'abc')
    assert e.unpack(e.e_frame(7)) == (0x45, 7, b'')
    assert e.unpack(e.x_frame(9, b'no')) == (0x58, 9, b'no')
    assert e.unpack(b'\x00') == (None, None, b'')


def test_parse_connect():
    assert e.parse_connect(b'CONNECT api.example.com:443 HTTP/1.1\r\nHost: x\r\n\r\n') == \
        ('api.example.com', 443)
    assert e.parse_connect(b'GET / HTTP/1.1\r\n\r\n') is None
    assert e.parse_connect(b'CONNECT no-port HTTP/1.1\r\n\r\n') is None
    assert e.parse_connect(b'CONNECT host:notaport HTTP/1.1\r\n\r\n') is None
    assert e.parse_connect(b'CONNECT :443 HTTP/1.1\r\n\r\n') is None
    assert e.parse_connect(b'CONNECT only HTTP/1.1\r\n\r\n') is None


@pytest.mark.parametrize('ip', [
    '127.0.0.1', '127.8.8.8', '::1',
    '10.0.0.1', '172.16.5.5', '192.168.1.1',
    '169.254.169.254', '169.254.1.1',
    'fd12:3456::1', 'fc00::1',
    '224.0.0.1', '0.0.0.0', '::',
    '240.0.0.1', 'not-an-ip',
])
def test_ssrf_unsafe_blocks(ip):
    assert e.ssrf_unsafe(ip), ip


@pytest.mark.parametrize('ip', ['93.184.216.34', '8.8.8.8', '1.1.1.1', '2606:4700::1111'])
def test_ssrf_unsafe_allows_public(ip):
    assert not e.ssrf_unsafe(ip), ip


def test_allowlist_exact_match():
    a = e.EgressAllowlist([('api.example.com', 443)])
    assert a.allows('api.example.com', 443)
    assert not a.allows('api.example.com', 80)
    assert not a.allows('other.example.com', 443)
    assert not e.EgressAllowlist().allows('api.example.com', 443)


# --- async plumbing ---------------------------------------------------------

async def _recv(loop, sock):
    return await loop.sock_recv(sock, 65536)


async def _send(loop, sock, msg):
    await loop.sock_sendall(sock, msg)


async def stop_task(task):
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)


async def start_origin():
    hits = []

    async def handler(reader, writer):
        data = await reader.read(4096)
        hits.append(data)
        writer.write(b'ORIGIN-ECHO ' + data)
        await writer.drain()
        writer.close()

    server = await asyncio.start_server(handler, '127.0.0.1', 0)
    port = server.sockets[0].getsockname()[1]
    return server, port, hits


def make_pair():
    s1, s2 = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    # 3.14 pitfall: loop.sock_recv on a BLOCKING socket blocks the event-loop
    # thread (while sock_sendall uses the executor), deadlocking against a
    # peer that needs the loop to reply. Always drive loop.sock_* nonblocking.
    s1.setblocking(False)
    s2.setblocking(False)
    return s1, s2


async def start_proxy(fd, allowlist, **kw):
    proxy = e.EgressProxy(fd, allowlist, **kw)
    task = asyncio.ensure_future(proxy.run())
    return proxy, task


@pytest.mark.asyncio
async def test_allowed_connect_relays_bytes_and_logs(caplog):
    loop = asyncio.get_running_loop()
    caplog.set_level(logging.INFO, logger='hermes.egress')
    server, origin_port, hits = await start_origin()
    s1, s2 = make_pair()
    proxy, task = await start_proxy(
        s1.fileno(), e.EgressAllowlist([('provider.test', 443)]),
        profile='testprof')

    async def fake_resolve(host, port):
        assert (host, port) == ('provider.test', 443)
        return [('93.184.216.34', origin_port)]  # public-looking, offline test

    async def fake_dial(ip, port):
        return await asyncio.open_connection('127.0.0.1', origin_port)

    proxy._resolve = fake_resolve
    proxy._dial = fake_dial
    try:
        await _send(loop, s2, e.c_frame(7))
        await _send(loop, s2, e.d_frame(
            7, b'CONNECT provider.test:443 HTTP/1.1\r\nHost: provider.test:443\r\n\r\n'))
        t, cid, payload = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x44, 7) and payload.startswith(b'HTTP/1.1 200'), payload
        await _send(loop, s2, e.d_frame(7, b'hello'))
        t, cid, payload = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x44, 7) and payload == b'ORIGIN-ECHO hello', payload
        await _send(loop, s2, e.e_frame(7))
        t, cid, _ = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x45, 7)
        assert hits == [b'hello']
        # upstream close logs the byte summary
        await asyncio.sleep(0.1)
        assert 'profile=testprof close provider.test:443 up=5 dn=' in caplog.text
    finally:
        s2.close()
        await stop_task(task)
        server.close()
        await server.wait_closed()


@pytest.mark.asyncio
async def test_refusal_delivers_three_separate_frames_and_no_dial():
    loop = asyncio.get_running_loop()
    server, origin_port, hits = await start_origin()
    s1, s2 = make_pair()
    proxy, task = await start_proxy(
        s1.fileno(), e.EgressAllowlist([('provider.test', 443)]))

    async def fake_resolve(host, port):
        return [('93.184.216.34', origin_port)]

    dialed = []

    async def fake_dial(ip, port):
        dialed.append((ip, port))
        return await asyncio.open_connection('127.0.0.1', origin_port)

    proxy._resolve = fake_resolve
    proxy._dial = fake_dial
    try:
        await _send(loop, s2, e.c_frame(1))
        await _send(loop, s2, e.d_frame(
            1, b'CONNECT evil.test:443 HTTP/1.1\r\nHost: evil.test:443\r\n\r\n'))
        # exactly three frames, each its own SEQPACKET message: X, D(403), E
        t1, cid1, reason = e.unpack(await _recv(loop, s2))
        t2, cid2, body = e.unpack(await _recv(loop, s2))
        t3, cid3, _ = e.unpack(await _recv(loop, s2))
        assert (t1, cid1) == (0x58, 1) and b'not allowlisted' in reason
        assert (t2, cid2) == (0x44, 1) and body.startswith(b'HTTP/1.1 403')
        assert (t3, cid3) == (0x45, 1)
        await asyncio.sleep(0.05)
        assert dialed == [] and hits == []
    finally:
        s2.close()
        await stop_task(task)
        server.close()
        await server.wait_closed()


@pytest.mark.asyncio
async def test_ssrf_guard_refuses_all_private_answers_before_dial():
    loop = asyncio.get_running_loop()
    s1, s2 = make_pair()
    proxy, task = await start_proxy(
        s1.fileno(), e.EgressAllowlist([('provider.test', 443)]))
    # Exercise the REAL guard: host-side DNS returns only a metadata IP, so
    # _resolve filters every answer and nothing is ever dialed.
    async def fake_getaddrinfo(host, port, **kw):
        assert (host, port) == ('provider.test', 443)
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, '',
                 ('169.254.169.254', 443))]

    loop.getaddrinfo = fake_getaddrinfo
    try:
        await _send(loop, s2, e.c_frame(2))
        await _send(loop, s2, e.d_frame(
            2, b'CONNECT provider.test:443 HTTP/1.1\r\n\r\n'))
        t, cid, reason = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x58, 2)
        assert b'ssrf' in reason, reason
    finally:
        s2.close()
        await stop_task(task)


@pytest.mark.asyncio
async def test_channel_limit_and_bad_request():
    loop = asyncio.get_running_loop()
    s1, s2 = make_pair()
    proxy, task = await start_proxy(
        s1.fileno(), e.EgressAllowlist([('provider.test', 443)]),
        max_channels=2)
    try:
        await _send(loop, s2, e.c_frame(1))
        await _send(loop, s2, e.c_frame(2))
        await _send(loop, s2, e.c_frame(3))
        t, cid, reason = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x58, 3) and b'channel limit' in reason
        # a refusal emits three frames (X, D 403, E) — drain them before the
        # next assertion so they cannot be mistaken for the next response
        assert e.unpack(await _recv(loop, s2))[0] == 0x44
        assert e.unpack(await _recv(loop, s2))[0] == 0x45
        # a malformed request on a held channel is refused as bad connect
        await _send(loop, s2, e.d_frame(2, b'GET / HTTP/1.1\r\n\r\n'))
        t, cid, reason = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x58, 2) and b'bad connect' in reason
    finally:
        s2.close()
        await stop_task(task)


@pytest.mark.asyncio
async def test_connect_timeout_frees_the_channel_table():
    loop = asyncio.get_running_loop()
    s1, s2 = make_pair()
    proxy, task = await start_proxy(
        s1.fileno(), e.EgressAllowlist([('provider.test', 443)]),
        connect_timeout=0.2)
    try:
        await _send(loop, s2, e.c_frame(9))  # never completes CONNECT
        t, cid, reason = e.unpack(await asyncio.wait_for(_recv(loop, s2), timeout=5))
        assert (t, cid) == (0x58, 9) and b'connect timeout' in reason
    finally:
        s2.close()
        await stop_task(task)


def test_egress_environment_wires_proxy_and_strips_no_proxy():
    env = e.egress_environment(4242)
    for key in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY',
                'http_proxy', 'https_proxy', 'all_proxy'):
        assert env[key] == 'http://127.0.0.1:4242', key
    assert env['NO_PROXY'] == '' and env['no_proxy'] == ''
    assert env['SSL_CERT_FILE'] == '/etc/ssl/certs/ca-certificates.crt'
    assert env['SSL_CERT_DIR'] == '/etc/ssl/certs'


async def start_forwarder(s1):
    ready = threading.Event()
    fwd = e.EgressForwarder(s1.fileno())
    task = asyncio.ensure_future(fwd.run(port_ready=ready))
    assert await asyncio.to_thread(ready.wait, 5), 'forwarder never bound'
    return fwd, task


@pytest.mark.asyncio
async def test_forwarder_relays_client_bytes_over_endpoint():
    loop = asyncio.get_running_loop()
    s1, s2 = make_pair()
    fwd, task = await start_forwarder(s1)
    reader, writer = await asyncio.open_connection('127.0.0.1', fwd.port)
    try:
        t, cid, payload = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x43, 1) and payload == b''
        writer.write(b'hello')
        await writer.drain()
        t, cid, payload = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x44, 1) and payload == b'hello'
        writer.close()
        await writer.wait_closed()
        t, cid, payload = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x45, 1)
    finally:
        try:
            writer.close()
        except OSError:
            pass
        s2.close()
        await stop_task(task)


@pytest.mark.asyncio
async def test_forwarder_delivers_proxy_response_and_half_close():
    loop = asyncio.get_running_loop()
    s1, s2 = make_pair()
    fwd, task = await start_forwarder(s1)
    reader, writer = await asyncio.open_connection('127.0.0.1', fwd.port)
    try:
        t, cid, _ = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x43, 1)
        await _send(loop, s2, e.d_frame(1, b'PROXY-DATA'))
        await _send(loop, s2, e.e_frame(1))
        data = await reader.read(4096)
        assert data == b'PROXY-DATA'
    finally:
        try:
            writer.close()
        except OSError:
            pass
        s2.close()
        await stop_task(task)


@pytest.mark.asyncio
async def test_forwarder_endpoint_eof_fails_closed():
    loop = asyncio.get_running_loop()
    s1, s2 = make_pair()
    fwd, task = await start_forwarder(s1)
    reader, writer = await asyncio.open_connection('127.0.0.1', fwd.port)
    try:
        t, cid, _ = e.unpack(await _recv(loop, s2))
        assert (t, cid) == (0x43, 1)
        s2.close()  # the host proxy is gone
        data = await asyncio.wait_for(reader.read(4096), timeout=5)
        assert data == b'', 'client channel must close when the proxy dies'
    finally:
        try:
            writer.close()
        except OSError:
            pass
        await stop_task(task)


def test_parse_allow_entry():
    assert e.parse_allow_entry('api.example.com:443') == ('api.example.com', 443)
    assert e.parse_allow_entry('a-b.c-d.test:8443') == ('a-b.c-d.test', 8443)
    assert e.parse_allow_entry('host:1') == ('host', 1)
    assert e.parse_allow_entry('host:65535') == ('host', 65535)
    assert e.parse_allow_entry('HOSTA.Test:443') == ('hosta.test', 443)
    for bad in ('host', 'host:', ':443', 'host:0', 'host:65536', 'host:notaport',
                'https://host:443', 'host:443/path',
                '*.example.com:443', '.example.com:443', '-x.test:443',
                'a..b.test:443', 'a_b.test:443', 123, None):
        assert e.parse_allow_entry(bad) is None, bad


def test_egress_allowlist_from_config():
    a = e.egress_allowlist_from_config(
        {'confinement': {'egress': {'allow': ['api.test:443', 'gw.test:8443']}}})
    assert a.allows('api.test', 443) and a.allows('gw.test', 8443)
    assert not a.allows('api.test', 8443)
    a2 = e.egress_allowlist_from_config(
        {'confinement': {'egress': {'allow': ['x.test:1', 'x.test:1']}}})
    assert len(a2.entries) == 1
    # absent / empty / None allow = the no-network posture
    assert not e.egress_allowlist_from_config({}).entries
    assert not e.egress_allowlist_from_config(None).entries
    assert not e.egress_allowlist_from_config({'confinement': {}}).entries
    assert not e.egress_allowlist_from_config(
        {'confinement': {'egress': {'allow': None}}}).entries
    assert not e.egress_allowlist_from_config(
        {'confinement': {'egress': {}}}).entries
    # malformed shapes refuse loudly, never silently widen or disable
    for bad in (
        {'confinement': {'egress': 'x'}},
        {'confinement': {'egress': {'allow': 'not-a-list'}}},
        {'confinement': {'egress': {'allow': ['bad entry']}}},
        {'confinement': {'egress': {'allow': ['host:99999']}}},
        {'confinement': {'egress': {'allow': ['HTTPS://host:443']}}},
    ):
        with pytest.raises(ValueError):
            e.egress_allowlist_from_config(bad)
