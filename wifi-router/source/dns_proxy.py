"""Small DNS proxy for per-client rewrites."""

import ipaddress
import logging
import re
import socket
import socketserver
import struct
import threading
import time

log = logging.getLogger(__name__)
PORT = 5353
UPSTREAM_PORT = 53
# Requests handled at once, per listener and per client; more are dropped
MAX_REQUESTS = 128
MAX_CLIENT_REQUESTS = 16
# Seconds for a whole TCP request, or for an answer from upstream
TIMEOUT = 3
# Domains of home networks, which the LAN's DNS server may know. None can be
# registered on the internet, but fritz.box, which is the router maker's.
LOCAL_DOMAINS = ("lan", "home.arpa", "internal", "local", "localdomain", "home", "fritz.box")


def parse_query(packet):
    """Return (domain, qtype, question_bytes), or None for an invalid query."""
    if len(packet) < 12:
        return None
    _, _, qdcount = struct.unpack("!HHH", packet[:6])
    if qdcount != 1:
        return None
    labels = []
    offset = 12
    while offset < len(packet):
        length = packet[offset]
        offset += 1
        if length == 0:
            break
        if length > 63 or offset + length > len(packet):
            return None
        labels.append(packet[offset:offset + length].decode("ascii", errors="ignore"))
        offset += length
    if offset + 4 > len(packet) or not labels:
        return None
    qtype, _ = struct.unpack("!HH", packet[offset:offset + 4])
    return ".".join(labels).lower(), qtype, packet[12:offset + 4]


def _matches_domain(domain, rule):
    return domain == rule["domain"] or domain.endswith("." + rule["domain"])


def rewrite_response(packet, rules):
    """Return a DNS A response for a matching query, or None."""
    query = parse_query(packet)
    if query is None:
        return None
    domain, qtype, question = query
    if qtype != 1:
        return None
    target = next((rule["ip"] for rule in rules if _matches_domain(domain, rule)), None)
    if target is None:
        return None
    request_flags = struct.unpack("!H", packet[2:4])[0]
    flags = 0x8400 | (request_flags & 0x0100)
    header = packet[:2] + struct.pack("!HHHHH", flags, 1, 1, 0, 0)
    answer = b"\xc0\x0c" + struct.pack("!HHIH", 1, 1, 60, 4)
    return header + question + answer + ipaddress.IPv4Address(target).packed


def refused_response(packet):
    """Return a DNS REFUSED response for a valid query."""
    query = parse_query(packet)
    if query is None:
        return None
    request_flags = struct.unpack("!H", packet[2:4])[0]
    flags = 0x8085 | (request_flags & 0x0100)
    header = packet[:2] + struct.pack("!HHHHH", flags, 1, 0, 0, 0)
    return header + query[2]


def lan_unmatched_response(packet, server, client_ip):
    """Return NODATA for a configured IPv4-only name's AAAA query, or REFUSED."""
    query = parse_query(packet)
    if query is not None:
        domain, qtype, question = query
        if qtype == 28 and question[-2:] == b"\x00\x01" and any(
                _matches_domain(domain, rule) for rule in server.rules(client_ip)):
            request_flags = struct.unpack("!H", packet[2:4])[0]
            flags = 0x8400 | (request_flags & 0x0100)
            return packet[:2] + struct.pack("!HHHHH", flags, 1, 0, 0, 0) + question
    return refused_response(packet)


def is_local_query(packet, network):
    """Whether this query is about the home network, so that it can't carry data
    to someone on the internet: LOCAL_DOMAINS, plain names, addresses of network."""
    query = parse_query(packet)
    if query is None:
        return False
    domain, qtype, question = query
    labels = domain.split(".")
    # Only names without unusual bytes, which dnsmasq could read differently
    encoded = b"".join(bytes([len(label)]) + label.encode() for label in labels) + b"\0"
    if question[:-4].lower() != encoded or question[-2:] != b"\0\1" \
            or not re.fullmatch(r"[a-z0-9_.-]+", domain):
        return False
    if any(domain.endswith("." + local) for local in LOCAL_DOMAINS):
        return True
    if len(labels) == 1:
        return qtype in (1, 28)
    if len(labels) == 6 and labels[4:] == ["in-addr", "arpa"] and qtype == 12:
        try:
            return ipaddress.IPv4Address(".".join(reversed(labels[:4]))) in network
        except ValueError:
            return False
    return False


def _unmatched(packet, server, client_ip, forward):
    """Answer a query without a rewrite: forward it, or refuse it."""
    allowed = server.forward_unmatched
    if callable(allowed):
        allowed = allowed(packet)
    return forward(packet) if allowed else lan_unmatched_response(packet, server, client_ip)


def _rewrite(packet, server, client_ip):
    try:
        return rewrite_response(packet, server.rules(client_ip)), False
    except (KeyError, TypeError, ValueError):
        query = parse_query(packet)
        log.warning("[DNS] Rewrite failed: client=%s hostname=%r type=%s "
                    "original=not determined answer=unavailable status=failed (invalid rule)",
                    client_ip, query[0] if query else "?",
                    "A" if query and query[1] == 1 else "?")
        return None, True


def _log_rewrite(packet, response, client_ip, protocol, success):
    domain = parse_query(packet)[0]
    target = str(ipaddress.IPv4Address(response[-4:]))
    message = ("[DNS] Rewrite: client=%s hostname=%r type=A protocol=%s "
               "original=not determined answer=%s status=%s")
    args = (client_ip, domain, protocol, target, "success" if success else "failed to send")
    if success:
        log.info(message, *args)
    else:
        log.warning(message, *args)


def _recv_exact(sock, size, deadline=None):
    data = b""
    while len(data) < size:
        if deadline is not None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("timed out")
            sock.settimeout(remaining)
        chunk = sock.recv(size - len(data))
        if not chunk:
            break
        data += chunk
    return data


class _UDPHandler(socketserver.BaseRequestHandler):
    def handle(self):
        packet, sock = self.request
        client_ip = self.client_address[0]
        response, failed = _rewrite(packet, self.server, client_ip)
        if failed:
            return
        rewritten = response is not None
        if response is None:
            response = _unmatched(packet, self.server, client_ip, self.server.forward)
        if response:
            try:
                sock.sendto(response, self.client_address)
            except OSError:
                if not rewritten:
                    raise
                _log_rewrite(packet, response, client_ip, "UDP", False)
                return
            if rewritten:
                _log_rewrite(packet, response, client_ip, "UDP", True)


class _TCPHandler(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            # For the whole request, or a slow client could keep its thread busy
            deadline = time.monotonic() + TIMEOUT
            length = _recv_exact(self.request, 2, deadline)
            if len(length) != 2:
                return
            size = struct.unpack("!H", length)[0]
            packet = _recv_exact(self.request, size, deadline)
            self.request.settimeout(TIMEOUT)
        except OSError:
            log.warning("[DNS] TCP request read failed: client=%s", self.client_address[0])
            return
        if len(packet) != size:
            return
        client_ip = self.client_address[0]
        response, failed = _rewrite(packet, self.server, client_ip)
        if failed:
            return
        rewritten = response is not None
        if response is None:
            response = _unmatched(packet, self.server, client_ip, self.server.forward_tcp)
        if response:
            try:
                self.request.sendall(struct.pack("!H", len(response)) + response)
            except OSError:
                if not rewritten:
                    raise
                _log_rewrite(packet, response, client_ip, "TCP", False)
                return
            if rewritten:
                _log_rewrite(packet, response, client_ip, "TCP", True)


class _Server(socketserver.ThreadingMixIn):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, handler, rules, upstream, forward_unmatched=True):
        super().__init__(address, handler)
        self._rules = rules
        self._upstream = upstream
        self.forward_unmatched = forward_unmatched
        self._active = {}
        self._active_lock = threading.Lock()

    def _acquire(self, client_ip):
        with self._active_lock:
            count = self._active.get(client_ip, 0)
            if count >= MAX_CLIENT_REQUESTS or sum(self._active.values()) >= MAX_REQUESTS:
                return False
            self._active[client_ip] = count + 1
            return True

    def _release(self, client_ip):
        with self._active_lock:
            self._active[client_ip] -= 1
            if not self._active[client_ip]:
                del self._active[client_ip]

    def process_request(self, request, client_address):
        if not self._acquire(client_address[0]):
            log.debug("[DNS] Too many requests, dropped one: client=%s", client_address[0])
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            # The thread did not start
            self._release(client_address[0])
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._release(client_address[0])

    def rules(self, address):
        return self._rules(address)

    def forward(self, packet):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            deadline = time.monotonic() + TIMEOUT
            try:
                # Connected: the kernel drops packets from anyone but the upstream
                sock.connect(self._upstream)
                sock.send(packet)
                while (remaining := deadline - time.monotonic()) > 0:
                    sock.settimeout(remaining)
                    response = sock.recv(65535)
                    if response[:2] == packet[:2]:
                        return response
                raise TimeoutError("timed out")
            except OSError as err:
                log.warning(f"DNS upstream failed: {err}")
                return None

    def forward_tcp(self, packet):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(TIMEOUT)
            try:
                deadline = time.monotonic() + TIMEOUT
                sock.connect(self._upstream)
                sock.sendall(struct.pack("!H", len(packet)) + packet)
                length = _recv_exact(sock, 2, deadline)
                if len(length) != 2:
                    return None
                size = struct.unpack("!H", length)[0]
                data = _recv_exact(sock, size, deadline)
                return data if len(data) == size else None
            except OSError as err:
                log.warning(f"DNS upstream failed: {err}")
                return None


class _UDPServer(_Server, socketserver.UDPServer):
    pass


class _TCPServer(_Server, socketserver.TCPServer):
    pass


class DnsProxy:
    """DNS listener that rewrites matches and forwards or refuses other queries.

    forward_unmatched: True, False, or a function deciding it for a query."""

    def __init__(self, address, rules, port=PORT, forward_unmatched=True):
        self.address = address
        self.port = port
        self.rules = rules
        self.forward_unmatched = forward_unmatched
        self._servers = []
        self._threads = []

    def start(self):
        upstream = ("127.0.0.1", UPSTREAM_PORT)
        for server_class, handler in ((_UDPServer, _UDPHandler), (_TCPServer, _TCPHandler)):
            server = server_class((self.address, self.port), handler, self.rules, upstream,
                                  self.forward_unmatched)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            server.server_activate()
            thread.start()
            self._servers.append(server)
            self._threads.append(thread)

    def running(self):
        return bool(self._threads) and all(thread.is_alive() for thread in self._threads)

    def stop(self):
        for server, thread in zip(self._servers, self._threads):
            if thread.is_alive():
                server.shutdown()
            server.server_close()
        self._servers.clear()
        self._threads.clear()
