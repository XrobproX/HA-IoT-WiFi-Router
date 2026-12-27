"""Persistent, validated global DNS settings."""

import json
import os

from dnsmasq import validate_domain, validate_ip

REQUIRED = {"dns_servers", "lan_dns_rewrites"}
# Settings added later, absent from older files and backups, and their defaults
OPTIONAL = {"diagnostic_host": "", "diagnostic_port": 0}
# The switch of 2.1.0, always on since: accepted in files and backups, not kept
IGNORED = {"restrict_dns"}


def normalize_dns_servers(value):
    if not isinstance(value, list):
        raise ValueError("dns_servers: expected a list")
    servers = []
    for server in value:
        try:
            address = validate_ip(server)
        except ValueError as err:
            raise ValueError(f"dns_servers: {err}") from None
        if address in servers:
            raise ValueError(f"dns_servers: duplicate server '{address}'")
        servers.append(address)
    return servers


def normalize_lan_dns_rewrites(value):
    if not isinstance(value, list):
        raise ValueError("lan_dns_rewrites: expected a list")
    rules = []
    domains = set()
    for rule in value:
        if not isinstance(rule, dict) or set(rule) != {"domain", "ip"}:
            raise ValueError("lan_dns_rewrites: each rule needs domain and ip")
        try:
            domain = validate_domain(rule["domain"])
            address = validate_ip(rule["ip"])
        except ValueError as err:
            raise ValueError(f"lan_dns_rewrites: {err}") from None
        if domain in domains:
            raise ValueError(f"lan_dns_rewrites: duplicate domain '{domain}'")
        domains.add(domain)
        rules.append({"domain": domain, "ip": address})
    return rules


def _diagnostic_target(host, port):
    """The service the diagnostics connect to: both set, or neither."""
    if not isinstance(host, str) or not isinstance(port, int) or isinstance(port, bool):
        raise ValueError("diagnostic service: expected an address and a port number")
    if not host.strip() and not port:
        return "", 0
    try:
        host = validate_ip(host)
    except ValueError as err:
        raise ValueError(f"diagnostic service: {err}") from None
    if not 1 <= port <= 65535:
        raise ValueError("diagnostic service: enter a port from 1 to 65535")
    return host, port


def normalize(data):
    if isinstance(data, dict):
        data = {key: value for key, value in data.items() if key not in IGNORED}
    if not isinstance(data, dict) or not REQUIRED <= set(data) <= REQUIRED | set(OPTIONAL):
        raise ValueError("dns settings: expected dns_servers and lan_dns_rewrites")
    data = {**OPTIONAL, **data}
    host, port = _diagnostic_target(data["diagnostic_host"], data["diagnostic_port"])
    return {
        "diagnostic_host": host,
        "diagnostic_port": port,
        "dns_servers": normalize_dns_servers(data["dns_servers"]),
        "lan_dns_rewrites": normalize_lan_dns_rewrites(data["lan_dns_rewrites"]),
    }


class DnsSettingsStore:
    def __init__(self, path, legacy):
        self.path = path
        if os.path.exists(path):
            self.settings = self._read()
        else:
            self.settings = normalize({
                "dns_servers": legacy.dns_servers,
                "lan_dns_rewrites": legacy.lan_dns_rewrites,
            })
            self.save(self.settings)

    def _read(self):
        try:
            with open(self.path) as f:
                data = json.load(f)
        except (OSError, ValueError) as err:
            raise ValueError(f"Could not read DNS settings from {self.path}: {err}") from None
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("DNS settings: unsupported or invalid version")
        return normalize({
            "dns_servers": data.get("dns_servers"),
            "lan_dns_rewrites": data.get("lan_dns_rewrites"),
            **{key: data[key] for key in OPTIONAL if key in data},
        })

    def save(self, settings):
        normalized = normalize(settings)
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = f"{self.path}.tmp"
        with open(tmp, "w") as f:
            json.dump({"version": 1, **normalized}, f, indent=1, sort_keys=True)
        os.replace(tmp, self.path)
        self.settings = normalized

    def get(self):
        return {
            **self.settings,
            "dns_servers": list(self.settings["dns_servers"]),
            "lan_dns_rewrites": [dict(rule) for rule in self.settings["lan_dns_rewrites"]],
        }
