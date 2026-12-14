"""Host-side allowlist egress for bound profiles (Phase 1b row 1b.02, step 1).

The in-netns forwarder (step 2) owns one endpoint of an inherited SEQPACKET
socketpair; this proxy owns the other and enforces every outbound connection
host-side. The sandbox speaks standard HTTP CONNECT; the proxy parses each
request, checks the allowlist, resolves DNS on the host, refuses answers in
loopback/RFC1918/link-local/metadata/ULA ranges, dials the checked address and
relays bytes. End-to-end TLS: the sandbox terminates TLS to the destination;
the proxy never terminates or injects credentials (Phase 8).

Frame protocol (ONE frame per SEQPACKET message, never concatenated):
  C <u16 cid>                  open channel (forwarder -> proxy)
  D <u16 cid> <bytes>          data (both directions)
  E <u16 cid>                  EOF half-close (both directions)
  X <u16 cid> <reason bytes>   refused (proxy -> forwarder), followed by a
                               D frame carrying HTTP 403 and an E frame

Platform pitfall (Python 3.14, observed live on the guest): loop.sock_recv on
a BLOCKING socket blocks the event-loop thread itself (sock_sendall instead
runs in the executor), which deadlocks against a peer that needs the loop to
reply. Every socket driven through loop.sock_* must be nonblocking — run()
sets the proxy endpoint nonblocking, and the forwarder/tests must do the same.
"""
import asyncio
import ipaddress
import logging
import os
import re
import socket
import struct

FRAME = struct.Struct('!BH')

CONNECT_OK = b'HTTP/1.1 200 Connection Established\r\n\r\n'
REFUSED = b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n'

MAX_REQUEST_BYTES = 65536


def c_frame(cid: int) -> bytes:
    return FRAME.pack(0x43, cid)


def d_frame(cid: int, data: bytes) -> bytes:
    return FRAME.pack(0x44, cid) + data


def e_frame(cid: int) -> bytes:
    return FRAME.pack(0x45, cid)


def x_frame(cid: int, reason: bytes) -> bytes:
    return FRAME.pack(0x58, cid) + reason


def unpack(msg: bytes):
    """Return (type, cid, payload) for one frame; (None, None, b'') if short."""
    if len(msg) < FRAME.size:
        return None, None, b''
    t, cid = FRAME.unpack_from(msg, 0)
    return t, cid, msg[FRAME.size:]


def parse_connect(head: bytes):
    """Return (host, port) for a CONNECT request head, else None.
    Host is lowercased to the allowlist's canonical form (DNS names are
    case-insensitive)."""
    line = head.split(b'\r\n', 1)[0].split()
    if len(line) != 3 or line[0] != b'CONNECT':
        return None
    target = line[1].decode('ascii', 'replace')
    host, _, port = target.rpartition(':')
    if not host or not port.isdigit():
        return None
    return host.lower(), int(port)


def ssrf_unsafe(ip: str) -> bool:
    """True when the address must never be dialed by egress.

    Blocks loopback, RFC1918/ULA private, link-local (incl. 169.254.169.254
    metadata), multicast, unspecified and reserved. Applied to EVERY resolved
    answer, not just the first (DNS-rebinding defense).
    """
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return True
    return (a.is_loopback or a.is_private or a.is_link_local or a.is_multicast
            or a.is_unspecified or a.is_reserved)


class EgressAllowlist:
    """Exact (hostname, port) pairs on the canonical lowercase host form.
    Empty = deny everything (today's no-network posture, backward
    compatible)."""

    def __init__(self, entries=None):
        self.entries = frozenset((str(host).lower(), int(port))
                                 for host, port in (entries or ()))

    def allows(self, host: str, port: int) -> bool:
        return (host.lower(), port) in self.entries


def egress_environment(port: int,
                       ca_file: str = '/etc/ssl/certs/ca-certificates.crt') -> dict:
    """Proxy + CA environment for the payload.

    Every proxy-aware client goes through the in-netns forwarder; NO_PROXY
    cannot opt out into a connection the enforcement proxy would refuse
    anyway. SSL_CERT_FILE/DIR point the sandbox's TLS at the CA bundle
    materialized in the runtime view (its python defaults to a hashed
    capath the view does not carry).
    """
    base = 'http://127.0.0.1:%d' % port
    env = {k: base for k in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY',
                             'http_proxy', 'https_proxy', 'all_proxy')}
    env.update(NO_PROXY='', no_proxy='',
               SSL_CERT_FILE=ca_file, SSL_CERT_DIR=os.path.dirname(ca_file))
    return env


def parse_allow_entry(text: str):
    """Return (host, port) for a strict 'host:port' allow entry, else None.

    Host: letters/digits/dots/hyphens (no scheme, no path, no wildcard),
    normalized to lowercase (DNS names are case-insensitive; the allowlist is
    exact-match on the canonical form); port: 1-65535. Anything else is a
    configuration error, never a silent widening or silent disable.
    """
    if not isinstance(text, str):
        return None
    host, sep, port = text.partition(':')
    if not sep or not host or not port.isdigit():
        return None
    host = host.lower()
    if not re.fullmatch(r'[a-z0-9.-]+', host) or host.startswith(('.', '-')) \
            or host.endswith(('.', '-')) or '..' in host:
        return None
    port_no = int(port)
    if not 1 <= port_no <= 65535:
        return None
    return host, port_no


def egress_allowlist_from_config(config: dict):
    """Derive the profile's egress allowlist from its W config.yaml content.

    Schema (deterministic and reviewable):
        confinement:
          egress:
            allow: ["api.provider.test:443", "gateway.test:8443", ...]
    Absent/empty = the no-network posture (EgressAllowlist with no entries).
    Malformed entries or shapes raise ValueError so a broken allowlist refuses
    the launch loudly instead of silently changing the boundary.
    """
    entries = []
    egress_cfg = (config or {}).get('confinement', {}).get('egress')
    if egress_cfg is None:
        return EgressAllowlist()
    if not isinstance(egress_cfg, dict):
        raise ValueError("config 'confinement.egress' must be a mapping")
    allow = egress_cfg.get('allow', [])
    if allow is None:
        return EgressAllowlist()
    if not isinstance(allow, list):
        raise ValueError("config 'confinement.egress.allow' must be a list")
    for entry in allow:
        parsed = parse_allow_entry(entry)
        if parsed is None:
            raise ValueError('invalid egress allow entry: %r' % entry)
        entries.append(parsed)
    return EgressAllowlist(entries)


class EgressForwarder:
    """In-netns half of the egress boundary (runs inside bwrap's private netns).

    Binds 127.0.0.1:0 (netns loopback), pumps each accepted connection over
    the inherited SEQPACKET endpoint as C/D/E frames, and delivers the
    proxy's D/X/E responses back to the client. Lives as a daemon thread in
    the gate process; the payload runs as a child with egress_environment.
    Endpoint EOF or stop closes every channel: fail-closed.
    """

    def __init__(self, fd: int, *, logger: logging.Logger | None = None):
        self.fd = fd
        self.port: int | None = None
        self.logger = logger or logging.getLogger('hermes.egress')
        self._sock = None
        self._loop = None
        self._channels = {}  # cid -> client socket

    async def run(self, stop=None, port_ready=None):
        loop = asyncio.get_event_loop()
        self._loop = loop
        srv = socket.socket()
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(('127.0.0.1', 0))
        srv.listen(64)
        srv.setblocking(False)
        self.port = srv.getsockname()[1]
        if port_ready is not None:
            port_ready.set()
        egress = socket.socket(fileno=self.fd)
        egress.setblocking(False)
        self._sock = egress
        next_id = [1]
        self.logger.info('egress forwarder bound 127.0.0.1:%d', self.port)
        try:
            await self._serve(loop, srv, egress, stop, next_id)
        finally:
            for cid, client in list(self._channels.items()):
                try:
                    client.close()
                except OSError:
                    pass
            self._channels.clear()
            try:
                egress.close()
            except OSError:
                pass
            self._sock = None

    async def _serve(self, loop, srv, egress, stop, next_id):
        async def send(msg):
            await loop.sock_sendall(egress, msg)

        async def pump_client(cid, client):
            try:
                while True:
                    data = await loop.sock_recv(client, 65536)
                    if not data:
                        break
                    await send(d_frame(cid, data))
            except OSError:
                pass
            try:
                await send(e_frame(cid))
            except OSError:
                pass
            self._channels.pop(cid, None)
            try:
                client.close()
            except OSError:
                pass

        async def accept_loop():
            while True:
                client, _ = await loop.sock_accept(srv)
                cid = next_id[0]
                next_id[0] += 1
                client.setblocking(False)
                self._channels[cid] = client
                try:
                    await send(c_frame(cid))
                except OSError:
                    try:
                        client.close()
                    except OSError:
                        pass
                    break
                asyncio.ensure_future(pump_client(cid, client))

        accept_task = asyncio.ensure_future(accept_loop())
        try:
            while not (stop is not None and stop.is_set()):
                try:
                    msg = await asyncio.wait_for(
                        loop.sock_recv(egress, 65536), timeout=0.5)
                except asyncio.TimeoutError:
                    continue
                if not msg:
                    break
                t, cid, data = unpack(msg)
                client = self._channels.get(cid)
                if client is None:
                    continue
                if t == 0x44:
                    try:
                        await loop.sock_sendall(client, data)
                    except OSError:
                        pass
                elif t == 0x45:
                    try:
                        client.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
                # X: the proxy has queued the error response as D frames;
                # keep forwarding them and close on the E that follows.
        except OSError:
            pass
        finally:
            # Fail closed: proxy gone or stopped -> no channel survives.
            for cid, client in list(self._channels.items()):
                try:
                    client.close()
                except OSError:
                    pass
            self._channels.clear()
            accept_task.cancel()


class EgressProxy:
    """Asyncio CONNECT enforcement proxy over one inherited SEQPACKET endpoint.

    fd: inherited socketpair endpoint (forwarder owns the other end).
    allowlist: EgressAllowlist.
    profile: profile name for log lines (step 2 wires this from run_bound).
    max_channels / idle_timeout: per-launch resource bounds (revisited in
    row 1b.04; idle timeout applies to established upstream reads).
    """

    def __init__(self, fd: int, allowlist: EgressAllowlist, *,
                 profile: str | None = None, max_channels: int = 256,
                 idle_timeout: float = 300.0, connect_timeout: float = 30.0,
                 logger: logging.Logger | None = None):
        self.fd = fd
        self.allowlist = allowlist
        self.profile = profile or '?'
        self.max_channels = max_channels
        self.idle_timeout = idle_timeout
        self.connect_timeout = connect_timeout
        self.logger = logger or logging.getLogger('hermes.egress')
        self._sock = None
        self._loop = None
        self._channels = {}  # cid -> dict

    async def run(self, stop=None):
        """Serve until the endpoint EOFs or stop is set (fail-closed)."""
        loop = asyncio.get_event_loop()
        self._loop = loop
        self._sock = socket.socket(fileno=self.fd)
        self._sock.setblocking(False)
        try:
            while True:
                if stop is not None and stop.is_set():
                    self._close_all('proxy stopped')
                    return
                try:
                    msg = await asyncio.wait_for(
                        loop.sock_recv(self._sock, 65536), timeout=0.5)
                except asyncio.TimeoutError:
                    self._sweep_stale_connects(loop.time())
                    continue
                if not msg:
                    break
                self._dispatch(msg)
        except OSError:
            pass
        finally:
            self._close_all('proxy endpoint EOF')

    def _close_all(self, reason: str):
        for cid, ch in list(self._channels.items()):
            self._drop(cid)
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None
        self.logger.info('egress profile=%s close-all: %s', self.profile, reason)

    def _sweep_stale_connects(self, now):
        """Refuse channels whose CONNECT request never completed, so a chatty
        or broken forwarder cannot exhaust the channel table."""
        for cid, ch in list(self._channels.items()):
            if not ch['ok'] and ch['refused'] is None and \
                    now - ch['created'] > self.connect_timeout:
                asyncio.ensure_future(self._refuse(cid, b'connect timeout'))

    def _drop(self, cid):
        ch = self._channels.pop(cid, None)
        if ch and ch['up']:
            try:
                ch['up'][1].close()
            except OSError:
                pass

    def _dispatch(self, msg: bytes):
        t, cid, payload = unpack(msg)
        if t is None:
            return
        ch = self._channels.get(cid)
        if t == 0x43:  # C open
            if cid in self._channels:
                return
            if len(self._channels) >= self.max_channels:
                asyncio.ensure_future(self._refuse(cid, b'channel limit'))
                return
            self._channels[cid] = dict(buf=bytearray(payload), up=None, ok=False,
                                       refused=None, host=None, port=None,
                                       bytes_up=0, bytes_dn=0,
                                       created=self._loop.time())
            self._try_connect(cid)
        elif t == 0x44:  # D
            if ch is None:
                return
            if ch['ok']:
                ch['bytes_up'] += len(payload)
                try:
                    ch['up'][1].write(payload)
                except (OSError, RuntimeError):
                    pass
                asyncio.ensure_future(self._drain(cid, ch['up'][1]))
            elif ch['refused'] is None:
                ch['buf'].extend(payload)
                if len(ch['buf']) > MAX_REQUEST_BYTES:
                    asyncio.ensure_future(self._refuse(cid, b'request too large'))
                    return
                self._try_connect(cid)
        elif t == 0x45:  # E
            if ch and ch['ok']:
                try:
                    ch['up'][1].write_eof()
                except (OSError, RuntimeError):
                    pass

    async def _drain(self, cid, writer):
        try:
            await writer.drain()
        except (OSError, RuntimeError):
            self._drop(cid)

    def _try_connect(self, cid):
        ch = self._channels.get(cid)
        if ch is None or ch['ok'] or ch['refused'] is not None:
            return
        if b'\r\n\r\n' not in ch['buf']:
            return
        head, _, _ = ch['buf'].partition(b'\r\n\r\n')
        parsed = parse_connect(head)
        if parsed is None:
            asyncio.ensure_future(self._refuse(cid, b'bad connect request'))
            return
        host, port = parsed
        if not self.allowlist.allows(host, port):
            asyncio.ensure_future(
                self._refuse(cid, ('not allowlisted: %s:%d' % (host, port)).encode()))
            return
        ch['host'], ch['port'] = host, port
        asyncio.ensure_future(self._connect(cid, host, port))

    async def _resolve(self, host: str, port: int):
        """Host-side DNS; every guard-safe answer returned as (ip, port)."""
        infos = await self._loop.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        results = []
        for _fam, _typ, _proto, _canon, sockaddr in infos:
            ip = sockaddr[0]
            if ssrf_unsafe(ip):
                self.logger.info('egress profile=%s ssrf guard refused %s for %s:%d',
                                 self.profile, ip, host, port)
                continue
            results.append((ip, sockaddr[1]))
        return results

    async def _dial(self, ip: str, port: int):
        """Open the pinned checked address (never re-resolve the hostname)."""
        return await asyncio.open_connection(ip, port)

    async def _connect(self, cid, host, port):
        ch = self._channels.get(cid)
        if ch is None or ch['refused'] is not None:
            return
        try:
            addrs = await self._resolve(host, port)
        except OSError as exc:
            await self._refuse(cid, ('resolve failed: %s' % exc).encode())
            return
        if not addrs:
            await self._refuse(cid, b'all addresses refused by ssrf guard')
            return
        for ip, rport in addrs:
            try:
                reader, writer = await self._dial(ip, rport)
                break
            except OSError:
                reader = writer = None
        if writer is None:
            await self._refuse(cid, ('dial failed: %s:%d' % (host, port)).encode())
            return
        ch['up'] = (reader, writer)
        ch['ok'] = True
        await self._send(d_frame(cid, CONNECT_OK))
        self.logger.info('egress profile=%s connect ok %s:%d (via %s)',
                         self.profile, host, port, ip)
        asyncio.ensure_future(self._upstream(cid, reader, writer))

    async def _refuse(self, cid, reason: bytes):
        # One frame per SEQPACKET message; a standard client gets X (out of
        # band), then the 403 bytes, then EOF.
        await self._send(x_frame(cid, reason))
        await self._send(d_frame(cid, REFUSED))
        await self._send(e_frame(cid))
        ch = self._channels.pop(cid, None)
        self.logger.info('egress profile=%s refused %s: %s', self.profile, cid,
                         reason.decode('utf-8', 'replace'))
        if ch and ch['up']:
            try:
                ch['up'][1].close()
            except OSError:
                pass

    async def _send(self, msg: bytes):
        await self._loop.sock_sendall(self._sock, msg)

    async def _upstream(self, cid, reader, writer):
        try:
            while True:
                try:
                    data = await asyncio.wait_for(reader.read(65536),
                                                  timeout=self.idle_timeout)
                except asyncio.TimeoutError:
                    data = b''
                if not data:
                    break
                ch = self._channels.get(cid)
                if ch is not None:
                    ch['bytes_dn'] += len(data)
                await self._send(d_frame(cid, data))
            await self._send(e_frame(cid))
        except (OSError, RuntimeError, asyncio.CancelledError):
            pass
        finally:
            ch = self._channels.pop(cid, None)
            if ch is not None:
                self.logger.info(
                    'egress profile=%s close %s:%d up=%d dn=%d',
                    self.profile, ch['host'], ch['port'],
                    ch['bytes_up'], ch['bytes_dn'])
            try:
                writer.close()
            except OSError:
                pass
