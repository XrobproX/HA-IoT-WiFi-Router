"""Run the Wi-Fi Router web UI with fake devices."""

import argparse
import copy
import ipaddress
import time

import web
from clients import normalize_mac
from dnsmasq import validate_domain, validate_ip


class FakeRouter:
    def __init__(self):
        self.started_at = time.time() - 3 * 60 * 60
        self.clients = {
            "aa:bb:cc:dd:ee:01": {
                "name": "Kitchen lamp", "hostname": "kitchen-lamp", "ip": "192.168.50.101",
                "reserved_ip": "192.168.50.101", "online": True, "blocked": False,
                "internet": "deny", "dns": "rewrite",
                "dns_rules": [{"domain": "api.example.com", "ip": "192.168.50.10"}],
                "signal": -54, "connected_time": 42 * 60,
                "rx_bytes": 12_500_000, "tx_bytes": 3_400_000,
            },
            "aa:bb:cc:dd:ee:02": {
                "name": "ESP thermostat", "hostname": "esp-thermostat", "ip": "192.168.50.102",
                "reserved_ip": "", "online": True, "blocked": False,
                "internet": "default", "dns": "default", "dns_rules": [],
                "signal": -68, "connected_time": 18 * 60,
                "rx_bytes": 1_200_000, "tx_bytes": 840_000,
            },
            "aa:bb:cc:dd:ee:03": {
                "name": "Printer", "hostname": "printer", "ip": "192.168.50.103",
                "reserved_ip": "", "online": False, "blocked": False,
                "internet": "allow", "dns": "default", "dns_rules": [],
                "last_seen": time.time() - 25 * 60,
            },
            "aa:bb:cc:dd:ee:04": {
                "name": "Unknown device", "hostname": "", "ip": "192.168.50.104",
                "reserved_ip": "", "online": False, "blocked": True,
                "internet": "default", "dns": "default", "dns_rules": [],
                "last_seen": time.time() - 2 * 60 * 60,
            },
        }

    def state(self):
        now = time.time()
        clients = []
        for mac, client in self.clients.items():
            item = copy.deepcopy(client)
            item.update({
                "mac": mac,
                "custom_name": item["name"] if item["name"] != item["hostname"] else "",
                "first_seen": self.started_at,
                "last_seen": now if item["online"] else item.get("last_seen"),
            })
            clients.append(item)
        clients.sort(key=lambda item: (not item["online"], item["name"].lower(), item["mac"]))

        return {
            "ap": {
                "ssid": "IoT Simulator",
                "interface": "wlan0",
                "band": "2.4",
                "channel": 6,
                "country": "DE",
                "hidden": False,
                "mode": "router",
                "address": "192.168.50.1",
                "network": "192.168.50.0/24",
                "gateway": "192.168.50.1",
                "dhcp_range": ["192.168.50.100", "192.168.50.200"],
                "client_internet": False,
                "client_lan": True,
                "client_isolation": False,
                "upstream": "eth0",
                "running": True,
                "started_at": self.started_at,
                "error": None,
            },
            "counts": {
                "online": sum(client["online"] for client in clients),
                "known": len(clients),
                "blocked": sum(client["blocked"] for client in clients),
            },
            "clients": clients,
            "now": now,
        }

    def update_client(self, mac, changes):
        mac = normalize_mac(mac)
        if mac not in self.clients:
            raise ValueError("unknown device")
        client = self.clients[mac]
        changed = []
        for key, value in changes.items():
            if key == "name":
                value = str(value).strip()[:64]
            elif key == "reserved_ip":
                value = str(value).strip()
                if value:
                    address = ipaddress.IPv4Address(value)
                    if address not in ipaddress.IPv4Network("192.168.50.0/24") \
                            or address in (ipaddress.IPv4Address("192.168.50.1"),
                                           ipaddress.IPv4Address("192.168.50.255")):
                        raise ValueError(f"{value} is not a free address in 192.168.50.0/24")
            elif key == "blocked":
                value = bool(value)
                if value:
                    client["online"] = False
            elif key == "internet":
                if value not in ("default", "allow", "deny"):
                    raise ValueError("internet: one of default, allow, deny")
            elif key == "dns":
                if value not in ("default", "rewrite"):
                    raise ValueError("dns: one of default, rewrite")
            elif key == "dns_rules":
                if not isinstance(value, list):
                    raise ValueError("dns_rules: expected a list")
                rules = []
                domains = set()
                for rule in value:
                    domain = validate_domain(rule["domain"])
                    if domain in domains:
                        raise ValueError(f"dns_rules: duplicate domain '{domain}'")
                    domains.add(domain)
                    rules.append({"domain": domain, "ip": validate_ip(rule["ip"])})
                value = rules
            else:
                raise ValueError(f"unknown setting '{key}'")
            if client.get(key) != value:
                client[key] = value
                changed.append(key)
        return changed

    def kick(self, mac):
        mac = normalize_mac(mac)
        if mac not in self.clients:
            raise ValueError("unknown device")
        self.clients[mac]["online"] = False
        self.clients[mac]["last_seen"] = time.time()
        return True

    def forget(self, mac):
        mac = normalize_mac(mac)
        if mac not in self.clients:
            raise ValueError("unknown device")
        del self.clients[mac]

    def export_clients(self):
        return {
            "version": 1,
            "clients": {
                mac: {
                    key: client[key]
                    for key in ("name", "reserved_ip", "blocked", "internet", "dns", "dns_rules")
                }
                for mac, client in sorted(self.clients.items())
            },
        }

    def import_clients(self, data):
        if not isinstance(data, dict) or data.get("version") != 1 \
                or not isinstance(data.get("clients"), dict):
            raise ValueError("backup: expected a Wi-Fi Router version 1 backup")
        imported = {}
        for mac, settings in data["clients"].items():
            mac = normalize_mac(mac)
            if mac in imported or not isinstance(settings, dict):
                raise ValueError("backup: invalid client configuration")
            imported[mac] = {
                "name": str(settings.get("name", "")),
                "reserved_ip": str(settings.get("reserved_ip", "")),
                "blocked": bool(settings.get("blocked", False)),
                "internet": settings.get("internet", "default"),
                "dns": settings.get("dns", "default"),
                "dns_rules": settings.get("dns_rules", []),
                "hostname": "",
                "ip": settings.get("reserved_ip", ""),
                "online": False,
                "last_seen": time.time(),
            }
        self.clients = imported

def main():
    parser = argparse.ArgumentParser(description="Simulate the Wi-Fi Router web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8199, type=int)
    parser.add_argument("--viewer", action="store_true",
                        help="show what users who aren't administrators see")
    args = parser.parse_args()

    server = web.serve(FakeRouter(), args.host, args.port,
                       allowed_clients=(args.host, "::1"),
                       check_access=lambda _headers: {"admin": not args.viewer, "verified": True})
    print(f"Wi-Fi Router simulation: http://{args.host}:{server.server_address[1]}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
