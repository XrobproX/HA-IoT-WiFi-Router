"""iptables rules: what the clients may reach.

The rules live in chains of their own, jumped to from the top of FORWARD and
POSTROUTING, so that Docker's rules (FORWARD's policy is DROP on Home Assistant
OS) don't get in the way, and so that removing them leaves the host as it was.

Only traffic between the Wi-Fi and the upstream interface (LAN and internet)
is filtered. The LAN may reach the clients; the clients may reach the LAN and
the internet only as configured. The clients can always reach Home Assistant itself and its apps,
e.g. the MQTT broker: that traffic goes to the host (INPUT) or to the Docker
networks, which these chains leave alone.

The app gives the clients no IPv6 network. In case they set one up themselves,
IPv6 between them and the upstream interface is always blocked.
"""

import logging
import os
import subprocess

log = logging.getLogger(__name__)

FORWARD_CHAIN = "WIFI-ROUTER"
NAT_CHAIN = "WIFI-ROUTER-NAT"
DNS_CHAIN = "WIFI-DNS"
# The DNS proxies (see dns_proxy): with rewrites, and for clients without internet
REWRITE_DNS_PORT = 5353
RESTRICTED_DNS_PORT = 5354
# Destinations taken as LAN rather than internet
PRIVATE_NETWORKS = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10",
                    "169.254.0.0/16")


def forward_rules(cfg, upstream, internet_overrides):
    """The rules of FORWARD_CHAIN, as iptables argument lists.

    internet_overrides: {mac: True/False} for clients whose internet access
    differs from cfg.client_internet."""
    ap = cfg.interface
    # hostapd isolates the clients on the Wi-Fi; this, through the host
    isolation = [["-i", ap, "-o", ap, "-j", "DROP"]] if cfg.client_isolation else []
    if not upstream:
        return isolation
    reject = ["-j", "REJECT", "--reject-with", "icmp-port-unreachable"]
    rules = isolation + [
        # Replies, both ways: to the clients, and from them to the LAN.
        # From the clients only for connections the other side opened (REPLY):
        # each packet of a connection a client opened goes through the rules
        # below, so that blocking it also stops the connections it has open.
        ["-i", upstream, "-o", ap, "-m", "conntrack", "--ctstate", "RELATED,ESTABLISHED", "-j", "ACCEPT"],
        ["-i", ap, "-o", upstream, "-m", "conntrack", "--ctstate", "RELATED,ESTABLISHED",
         "--ctdir", "REPLY", "-j", "ACCEPT"],
    ]
    # The LAN may always reach the clients, e.g. to open a device's web page:
    # client_lan is about the clients reaching the LAN. In router mode, this
    # needs a route to their network on the LAN's router.
    for net in PRIVATE_NETWORKS:
        rules.append(["-i", upstream, "-o", ap, "-s", net, "-j", "ACCEPT"])
    rules.append(["-i", upstream, "-o", ap, "-j", "DROP"])
    # The clients reaching the LAN
    for net in PRIVATE_NETWORKS:
        rules.append(["-i", ap, "-o", upstream, "-d", net] + (["-j", "ACCEPT"] if cfg.client_lan else reject))
    # The internet: per client, then the default
    for mac, allowed in sorted(internet_overrides.items()):
        rules.append(["-i", ap, "-o", upstream, "-m", "mac", "--mac-source", mac]
                     + (["-j", "ACCEPT"] if allowed else reject))
    rules.append(["-i", ap, "-o", upstream] + (["-j", "ACCEPT"] if cfg.client_internet else reject))
    return rules


def ipv6_rules(cfg, upstream):
    """The rules of FORWARD_CHAIN for ip6tables."""
    ap = cfg.interface
    rules = [["-i", ap, "-o", ap, "-j", "DROP"]] if cfg.client_isolation else []
    if upstream:
        rules += [["-i", ap, "-o", upstream, "-j", "DROP"],
                  ["-i", upstream, "-o", ap, "-j", "DROP"]]
    return rules


def ipv6_forwarded(interfaces, proc="/proc/sys/net/ipv6/conf"):
    """Whether the host forwards IPv6 from one of the interfaces; None without IPv6."""
    if not os.path.isdir(proc):
        return None
    for name in interfaces:
        try:
            with open(f"{proc}/{name}/forwarding") as f:
                if f.read().strip() != "0":
                    return True
        except OSError:
            continue
    return False


def nat_rules(cfg, upstream):
    """The rules of NAT_CHAIN: the clients' traffic leaves with the host's
    address. None in bridge mode: the clients have LAN addresses."""
    if cfg.mode == "bridge" or not upstream:
        return []
    return [["-s", str(cfg.network), "-o", upstream, "-j", "MASQUERADE"]]


def dns_rules(cfg, dns_rewrite_macs, internet_overrides=None):
    """Route selected clients' DNS requests to the local DNS proxies."""
    if cfg.mode == "bridge":
        return []
    gateway = str(cfg.gateway)

    def redirect(match, port):
        return [["-i", cfg.interface, *destination, "-p", protocol, "--dport", dport, *match,
                 "-j", "DNAT", "--to-destination", f"{gateway}:{port}"]
                for destination, dport in destinations[port] for protocol in ("udp", "tcp")]

    destinations = {
        REWRITE_DNS_PORT: [(["-d", gateway], "53")],
        # Any DNS server, and the other proxy, which forwards everything
        RESTRICTED_DNS_PORT: [([], "53"), (["-d", gateway], str(REWRITE_DNS_PORT))],
    }

    def match(mac):
        return ["-m", "mac", "--mac-source", mac]

    overrides = internet_overrides or {}
    rules = []
    for mac, allowed in sorted(overrides.items()):
        if not allowed:
            rules += redirect(match(mac), RESTRICTED_DNS_PORT)
    for mac in sorted(dns_rewrite_macs):
        if overrides.get(mac, cfg.client_internet):
            rules += redirect(match(mac), REWRITE_DNS_PORT)
    if not cfg.client_internet:
        for mac, allowed in sorted(overrides.items()):
            if allowed:
                rules.append(["-i", cfg.interface, *match(mac), "-j", "RETURN"])
        rules += redirect([], RESTRICTED_DNS_PORT)
    return rules


class FirewallError(RuntimeError):
    """The rules could not be set: the clients must not get on the network."""


class Firewall:
    def __init__(self, iptables="iptables", run=None):
        self.iptables = iptables
        self._run = run or self._subprocess

    @staticmethod
    def _subprocess(args):
        try:
            return subprocess.run(args, capture_output=True, text=True).returncode == 0
        except OSError as err:
            log.warning(f"{args[0]}: {err}")
            return False

    def _ipt(self, *args, check=True, command=None):
        command = command or self.iptables
        ok = self._run([command, "-w", *args])
        if not ok and check:
            raise FirewallError(f"firewall: {command} {' '.join(args)} failed")
        return ok

    @property
    def ip6tables(self):
        return self.iptables.replace("iptables", "ip6tables")

    def _chain(self, table, chain, parent, rules, command=None):
        """Create or flush chain, fill it, and jump to it from the top of parent."""
        if not self._ipt("-t", table, "-N", chain, check=False, command=command):
            self._ipt("-t", table, "-F", chain, command=command)
        for rule in rules:
            self._ipt("-t", table, "-A", chain, *rule, command=command)
        if not self._ipt("-t", table, "-C", parent, "-j", chain, check=False, command=command):
            self._ipt("-t", table, "-I", parent, "1", "-j", chain, command=command)

    def _apply_ipv6(self, cfg, upstream):
        forwarded = ipv6_forwarded([name for name in ("all", cfg.interface, upstream) if name])
        if forwarded is None:
            return
        try:
            self._chain("filter", FORWARD_CHAIN, "FORWARD", ipv6_rules(cfg, upstream),
                        command=self.ip6tables)
        except FirewallError as err:
            # Without forwarding there is nothing to block: no reason to stop the Wi-Fi
            if forwarded:
                raise
            log.warning(f"{err}; the host doesn't forward IPv6, continuing")

    def apply(self, cfg, upstream, internet_overrides, dns_rewrite_macs=()):
        """Set all the rules. Raises FirewallError when one can't be set."""
        self._chain("filter", FORWARD_CHAIN, "FORWARD", forward_rules(cfg, upstream, internet_overrides))
        self._chain("nat", NAT_CHAIN, "POSTROUTING", nat_rules(cfg, upstream))
        self._chain("nat", DNS_CHAIN, "PREROUTING", dns_rules(cfg, dns_rewrite_macs, internet_overrides))
        self._apply_ipv6(cfg, upstream)

    def remove(self):
        for command, table, chain, parent in (
                (self.iptables, "filter", FORWARD_CHAIN, "FORWARD"),
                (self.iptables, "nat", NAT_CHAIN, "POSTROUTING"),
                (self.iptables, "nat", DNS_CHAIN, "PREROUTING"),
                (self.ip6tables, "filter", FORWARD_CHAIN, "FORWARD")):
            while self._ipt("-t", table, "-D", parent, "-j", chain, check=False, command=command):
                pass
            self._ipt("-t", table, "-F", chain, check=False, command=command)
            self._ipt("-t", table, "-X", chain, check=False, command=command)


def detect_iptables(run=None):
    """iptables-nft or iptables-legacy: the one the host (Docker) uses."""
    run = run or (lambda args: subprocess.run(args, capture_output=True, text=True))
    for command in ("iptables-nft", "iptables-legacy"):
        try:
            result = run([command, "-w", "-S", "FORWARD"])
        except FileNotFoundError:
            continue
        if result.returncode == 0 and "DOCKER" in result.stdout:
            return command
    return "iptables-nft"
