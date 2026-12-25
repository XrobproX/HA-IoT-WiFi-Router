"""Small DNS and TCP probes used by the DNS status and diagnostics."""

import ipaddress
import secrets
import socket
import struct


def _query(domain, query_id):
    labels = domain.rstrip(".").lower().split(".")
    if not labels or any(not label or len(label) > 63 for label in labels):
        raise ValueError("invalid DNS domain")
    question = b"".join(bytes((len(label),)) + label.encode("ascii") for label in labels)
    return struct.pack("!HHHHHH", query_id, 0x0100, 1, 0, 0, 0) + question + b"\0" \
        + struct.pack("!HH", 1, 1)


def _skip_name(packet, offset):
    while True:
        if offset >= len(packet):
            raise ValueError("truncated DNS name")
        length = packet[offset]
        offset += 1
        if length & 0xc0 == 0xc0:
            if offset >= len(packet):
                raise ValueError("truncated DNS pointer")
            return offset + 1
        if length & 0xc0 or offset + length > len(packet):
            raise ValueError("invalid DNS name")
        if length == 0:
            return offset
        offset += length


def _answers(packet, query_id):
    if len(packet) < 12:
        raise ValueError("short DNS response")
    response_id, flags, questions, answers, _, _ = struct.unpack("!HHHHHH", packet[:12])
    if response_id != query_id or not flags & 0x8000:
        raise ValueError("invalid DNS response")
    if flags & 0x000f:
        raise OSError(f"DNS server returned response code {flags & 0x000f}")
    offset = 12
    for _ in range(questions):
        offset = _skip_name(packet, offset) + 4
    addresses = []
    for _ in range(answers):
        offset = _skip_name(packet, offset)
        if offset + 10 > len(packet):
            raise ValueError("truncated DNS answer")
        record_type, record_class, _, size = struct.unpack("!HHIH", packet[offset:offset + 10])
        offset += 10
        if offset + size > len(packet):
            raise ValueError("truncated DNS record")
        if record_type == 1 and record_class == 1 and size == 4:
            addresses.append(str(ipaddress.IPv4Address(packet[offset:offset + size])))
        offset += size
    return addresses


def resolve_a(server, domain, port=53, timeout=1.5):
    query_id = secrets.randbits(16)
    request = _query(domain, query_id)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.sendto(request, (server, port))
        response, _ = sock.recvfrom(4096)
    return _answers(response, query_id)


def check_tcp(address, port, timeout=1.5):
    with socket.create_connection((address, port), timeout=timeout):
        return True
