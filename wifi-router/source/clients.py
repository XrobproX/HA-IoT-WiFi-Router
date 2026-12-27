"""The clients: what the user set for each (kept in /data), merged with what
hostapd (connected stations) and dnsmasq (leases) report."""

import ipaddress
import json
import logging
import os
import re
import time

from dnsmasq import validate_domain, validate_ip

log = logging.getLogger(__name__)

MAC = re.compile(r"^[0-9a-f]{2}(:[0-9a-f]{2}){5}$")
INTERNET = ("default", "allow", "deny")
DNS = ("default", "rewrite")
# Fields a user can set, and their defaults
SETTINGS = {
    "name": "", "reserved_ip": "", "blocked": False, "internet": "default",
    "dns": "default", "dns_rules": [],
}


def normalize_mac(mac):
    mac = str(mac).strip().lower().replace("-", ":")
    if not MAC.match(mac):
        raise ValueError(f"'{mac}' is not a MAC address")
    return mac


class ClientStore:
    def __init__(self, path=None, clock=time.time):
        self.path = path
        self.clock = clock
        # {mac: {name, reserved_ip, blocked, internet, hostname, first_seen, last_seen}}
        self.clients = {}
        self.forgotten = set()
        self._load()

    def _load(self):
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path) as f:
                data = json.load(f)
            self.clients = {normalize_mac(mac): c for mac, c in data.get("clients", {}).items()}
            self.forgotten = {normalize_mac(mac) for mac in data.get("forgotten", [])}
        except (OSError, ValueError, AttributeError) as err:
            log.warning(f"Ignoring unreadable {self.path}: {err}")

    def save(self):
        self._write(self.clients, self.forgotten)

    def _write(self, clients, forgotten):
        if not self.path:
            return
        tmp = f"{self.path}.tmp"
        with open(tmp, "w") as f:
            json.dump({"clients": clients, "forgotten": sorted(forgotten)},
                      f, indent=1, sort_keys=True)
        os.replace(tmp, self.path)

    def backup(self):
        """Return a portable snapshot of the configured client settings."""
        return {
            "version": 1,
            "clients": {
                mac: {key: self.get(mac)[key] for key in SETTINGS}
                for mac in sorted(self.clients)
            },
        }

    def restore(self, data, cfg):
        """Validate and replace the client configuration atomically."""
        if not isinstance(data, dict) or data.get("version") != 1 \
                or not isinstance(data.get("clients"), dict):
            raise ValueError("backup: expected a Wi-Fi Router version 1 backup")
        candidate = ClientStore(clock=self.clock)
        normalized = set()
        for mac, settings in data["clients"].items():
            mac = normalize_mac(mac)
            if mac in normalized:
                raise ValueError(f"backup: duplicate MAC address '{mac}'")
            normalized.add(mac)
            if not isinstance(settings, dict):
                raise ValueError(f"backup: settings for '{mac}' must be an object")
            candidate.update(mac, settings, cfg)
        forgotten = self.forgotten - set(candidate.clients)
        self._write(candidate.clients, forgotten)
        self.clients, self.forgotten = candidate.clients, forgotten

    def get(self, mac):
        return {**SETTINGS, **self.clients.get(mac, {})}

    def blocked(self):
        return sorted(mac for mac, c in self.clients.items() if c.get("blocked"))

    def internet_overrides(self, default_allowed):
        """{mac: allowed} for the clients whose internet access differs from the default."""
        overrides = {}
        for mac, c in self.clients.items():
            setting = c.get("internet", "default")
            if setting in ("allow", "deny") and (setting == "allow") != default_allowed:
                overrides[mac] = setting == "allow"
        return overrides

    def dns_rewrite_macs(self):
        return sorted(mac for mac, client in self.clients.items()
                      if client.get("dns", "default") == "rewrite")

    def dns_rewrite_rules(self, mac):
        return self.get(mac)["dns_rules"]

    def dns_rewrite_rules_for_ip(self, ip, leases):
        mac = next((mac for mac, lease in leases.items() if lease.get("ip") == ip), None)
        if mac is None:
            mac = next((mac for mac, client in self.clients.items()
                        if client.get("reserved_ip") == ip), None)
        # The rules are kept when the rewrite is turned off
        return self.dns_rewrite_rules(mac) if mac and self.get(mac)["dns"] == "rewrite" else []

    def update(self, mac, changes, cfg):
        """Change a client's settings. Returns the names of the changed fields.
        All or nothing: an invalid value, or a failure to save, changes none."""
        mac = normalize_mac(mac)
        client = dict(self.clients.get(mac) or {"first_seen": self.clock()})
        changed = []
        for key, value in changes.items():
            if key not in SETTINGS:
                raise ValueError(f"unknown setting '{key}'")
            if key == "name":
                value = str(value).strip()[:64]
            elif key == "reserved_ip":
                value = self._check_ip(mac, str(value).strip(), cfg)
            elif key == "blocked":
                if not isinstance(value, bool):
                    raise ValueError("blocked: expected true or false")
            elif key == "internet" and value not in INTERNET:
                raise ValueError(f"internet: one of {', '.join(INTERNET)}")
            elif key == "dns" and value not in DNS:
                raise ValueError(f"dns: one of {', '.join(DNS)}")
            elif key == "dns_rules":
                value = self._check_dns_rules(value)
            if client.get(key, SETTINGS[key]) != value:
                client[key] = value
                changed.append(key)
        clients = {**self.clients, mac: client}
        forgotten = self.forgotten - {mac}
        self._write(clients, forgotten)
        self.clients, self.forgotten = clients, forgotten
        return changed

    @staticmethod
    def _check_dns_rules(value):
        if not isinstance(value, list):
            raise ValueError("dns_rules: expected a list")
        rules = []
        domains = set()
        for rule in value:
            if not isinstance(rule, dict) or set(rule) != {"domain", "ip"}:
                raise ValueError("dns_rules: each rule needs domain and ip")
            domain = validate_domain(rule["domain"])
            if domain in domains:
                raise ValueError(f"dns_rules: duplicate domain '{domain}'")
            domains.add(domain)
            rules.append({"domain": domain, "ip": validate_ip(rule["ip"])})
        return rules

    def _check_ip(self, mac, ip, cfg):
        if not ip:
            return ""
        try:
            addr = ipaddress.IPv4Address(ip)
        except ValueError:
            raise ValueError(f"'{ip}' is not an IPv4 address") from None
        if cfg.mode == "bridge":
            # Only the DHCP range is routed to the Wi-Fi
            if not cfg.dhcp_start <= addr <= cfg.dhcp_end:
                raise ValueError(f"{ip} is not in the DHCP range, {cfg.dhcp_start} to {cfg.dhcp_end}")
        else:
            net = cfg.network
            if addr not in net or addr in (net.network_address, net.broadcast_address, cfg.gateway):
                raise ValueError(f"{ip} is not a free address in {net}")
        for other, c in self.clients.items():
            if other != mac and c.get("reserved_ip") == ip:
                raise ValueError(f"{ip} is already reserved for {c.get('name') or other}")
        return ip

    def forget(self, mac):
        mac = normalize_mac(mac)
        self.clients.pop(mac, None)
        self.forgotten.add(mac)
        self.save()

    def seen(self, stations, leases):
        """Record the connected clients and DHCP host names. Saves only when
        something new is learnt, not on every poll."""
        now = self.clock()
        new = False
        for mac in stations:
            if mac in self.forgotten:
                self.forgotten.remove(mac)
                new = True
            client = self.clients.get(mac)
            if client is None:
                client = self.clients[mac] = {"first_seen": now}
                new = True
            client["last_seen"] = now
        for mac, lease in leases.items():
            if mac in self.clients and lease["hostname"] and \
                    self.clients[mac].get("hostname") != lease["hostname"]:
                self.clients[mac]["hostname"] = lease["hostname"]
                new = True
        if new:
            self.save()

    def merged(self, stations, leases):
        """All known clients, connected first, as dicts for the UI and sensors."""
        result = []
        for mac in set(self.clients) | set(stations) | set(leases):
            if mac in self.forgotten and mac not in stations:
                continue
            c = self.get(mac)
            sta = stations.get(mac)
            lease = leases.get(mac, {})
            hostname = lease.get("hostname") or c.get("hostname", "")
            result.append({
                "mac": mac,
                "name": c["name"] or hostname,
                "custom_name": c["name"],
                "hostname": hostname,
                "ip": lease.get("ip") or c["reserved_ip"],
                "reserved_ip": c["reserved_ip"],
                "lease_expiry": lease.get("expiry"),
                "online": sta is not None,
                "blocked": c["blocked"],
                "internet": c["internet"],
                "dns": c["dns"],
                "dns_rules": c["dns_rules"],
                "first_seen": c.get("first_seen"),
                "last_seen": self.clock() if sta else c.get("last_seen"),
                **(sta or {}),
            })
        result.sort(key=lambda r: (not r["online"], (r["name"] or "~").lower(), r["mac"]))
        return result
