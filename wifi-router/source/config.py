"""The app's options (/data/options.json), validated into a Config."""

import ipaddress
import json
import re
from dataclasses import dataclass, field

from dnsmasq import validate_domain, validate_ip

MODES = ("router", "bridge")
BANDS = ("2.4", "5")
LOG_LEVELS = ("trace", "debug", "info", "notice", "warning", "error", "fatal")


class ConfigError(ValueError):
    """An option has an invalid value; the message says which and why."""


@dataclass
class Config:
    interface: str
    ssid: str
    passphrase: str
    band: str = "2.4"
    channel: int = 0
    zigbee_channel: int = None
    country: str = ""
    hide_ssid: bool = False
    client_isolation: bool = False
    mode: str = "router"
    # Router mode
    address: ipaddress.IPv4Interface = ipaddress.IPv4Interface("192.168.50.1/24")
    dhcp_start: ipaddress.IPv4Address = ipaddress.IPv4Address("192.168.50.100")
    dhcp_end: ipaddress.IPv4Address = ipaddress.IPv4Address("192.168.50.200")
    lease_hours: int = 24
    dns_servers: list = field(default_factory=list)
    client_internet: bool = False
    client_lan: bool = False
    # "" = the interface of the default route
    upstream_interface: str = ""
    lan_dns_rewrites: list = field(default_factory=list)
    # Clients without internet access only resolve local names (see dns_settings)
    restrict_dns: bool = False
    # Bridge mode: the LAN's router, found when starting
    lan_gateway: ipaddress.IPv4Address = None
    device_trackers: bool = False
    hostapd_options: list = field(default_factory=list)
    dnsmasq_options: list = field(default_factory=list)
    log_level: str = "info"

    @property
    def network(self):
        return self.address.network

    @property
    def gateway(self):
        """The clients' gateway: the host, or in bridge mode the LAN's router."""
        return self.lan_gateway if self.mode == "bridge" else self.address.ip

    @property
    def pool(self):
        """The DHCP range as networks, for routes."""
        return list(ipaddress.summarize_address_range(self.dhcp_start, self.dhcp_end))


def _str(options, key, default=""):
    value = options.get(key, default)
    return default if value is None else str(value).strip()


def _bool(options, key, default=False):
    value = options.get(key, default)
    return value if isinstance(value, bool) else str(value).lower() in ("1", "true", "yes", "on")


def _ip(value, what):
    try:
        return ipaddress.IPv4Address(str(value).strip().strip("'\""))
    except ValueError:
        raise ConfigError(f"{what}: '{value}' is not an IPv4 address, e.g. 192.168.50.1") from None


def _lines(options, key):
    """A list option of extra config lines: no newlines, which would inject more lines."""
    value = options.get(key) or []
    if not isinstance(value, list):
        raise ConfigError(f"{key}: expected a list of lines")
    lines = [str(v).strip() for v in value if str(v).strip()]
    for line in lines:
        if "\n" in line or "\r" in line:
            raise ConfigError(f"{key}: one line per entry")
    return lines


def _lan_dns_rewrites(options):
    """Validate DNS rewrite records exposed on the LAN-side DNS listener."""
    value = options.get("lan_dns_rewrites") or []
    if not isinstance(value, list):
        raise ConfigError("lan_dns_rewrites: expected a list")
    rules = []
    domains = set()
    for rule in value:
        if not isinstance(rule, dict) or set(rule) != {"domain", "ip"}:
            raise ConfigError("lan_dns_rewrites: each rule needs domain and ip")
        try:
            domain = validate_domain(rule["domain"])
            address = validate_ip(rule["ip"])
        except ValueError as err:
            raise ConfigError(f"lan_dns_rewrites: {err}") from None
        if domain in domains:
            raise ConfigError(f"lan_dns_rewrites: duplicate domain '{domain}'")
        domains.add(domain)
        rules.append({"domain": domain, "ip": address})
    return rules


def default_dhcp_range(address):
    """A DHCP range in the network of address, avoiding address itself:
    .100 to .200 in a /24, the upper half of smaller networks."""
    net = address.network
    size = net.num_addresses
    if size >= 256:
        start, end = net.network_address + 100, net.network_address + 200
    else:
        start, end = net.network_address + size // 2, net.broadcast_address - 1
    if start <= address.ip <= end:
        # Keep the range on one side of the AP's address
        start = address.ip + 1
    return start, end


def parse(options):
    """Validate the options dict into a Config. Raises ConfigError."""
    interface = _str(options, "interface")
    if interface and not re.fullmatch(r"[A-Za-z0-9_.:-]{1,15}", interface):
        raise ConfigError(f"interface: '{interface}' is not a network interface name")

    ssid = _str(options, "ssid")
    if not 1 <= len(ssid.encode()) <= 32 or "\n" in ssid:
        raise ConfigError("ssid: set the network name, up to 32 bytes")

    raw_passphrase = options.get("passphrase")
    if raw_passphrase is not None and not isinstance(raw_passphrase, str):
        raise ConfigError("passphrase: expected text")
    passphrase = str(raw_passphrase or "")
    if not (8 <= len(passphrase) <= 63 and passphrase.isascii() and passphrase.isprintable()) \
            and not re.fullmatch(r"[0-9a-fA-F]{64}", passphrase):
        raise ConfigError("passphrase: 8 to 63 characters (letters, digits, symbols), "
                          "or 64 hexadecimal digits")

    band = _str(options, "band", "2.4")
    if band not in BANDS:
        raise ConfigError(f"band: one of {', '.join(BANDS)}")
    channel_option = "channel_24" if band == "2.4" else "channel_5"
    value = _str(options, channel_option, "auto").lower()
    try:
        channel = 0 if value == "auto" else int(value)
    except ValueError:
        raise ConfigError(f"{channel_option}: choose auto or a Wi-Fi channel number") from None
    if value != "auto" and (
            (band == "2.4" and not 1 <= channel <= 14)
            or (band == "5" and not 32 <= channel <= 177)):
        raise ConfigError(f"{channel_option}: choose a channel for the {band} GHz band or auto")
    zigbee = options.get("zigbee_channel")
    if zigbee is not None and str(zigbee).strip().lower() not in ("", "none"):
        try:
            zigbee = int(zigbee)
        except (TypeError, ValueError):
            raise ConfigError("zigbee_channel: choose none or a channel from 11 to 26") from None
        if not 11 <= zigbee <= 26:
            raise ConfigError("zigbee_channel: choose none or a channel from 11 to 26")
    else:
        zigbee = None

    selected_country = _str(options, "country_select", "none")
    if selected_country == "none":
        country = ""
    else:
        match = re.fullmatch(r"([A-Z]{2})(?: \([^\r\n()]+\))?", selected_country)
        if not match:
            raise ConfigError("country_select: choose a country from the dropdown")
        country = match[1]

    mode = _str(options, "mode", "router")
    if mode not in MODES:
        raise ConfigError(f"mode: one of {', '.join(MODES)}")

    if mode == "bridge":
        start, end = _bridge_range(options)
        # The real address, the host's on the LAN, is known when starting: see bridge_to
        iface = ipaddress.IPv4Interface(start)
    else:
        iface, start, end = _router_network(options)

    try:
        lease_hours = int(options.get("lease_hours") or 24)
    except (TypeError, ValueError):
        raise ConfigError("lease_hours: expected a positive number of hours") from None
    if lease_hours < 1:
        raise ConfigError("lease_hours: at least 1")

    upstream_interface = _str(options, "upstream_interface")
    if upstream_interface and not re.fullmatch(r"[A-Za-z0-9_.:-]{1,15}", upstream_interface):
        raise ConfigError("upstream_interface: invalid network interface name")
    log_level = _str(options, "log_level", "info")
    if log_level not in LOG_LEVELS:
        raise ConfigError(f"log_level: one of {', '.join(LOG_LEVELS)}")

    dns_servers = [str(_ip(s, "dns_servers")) for s in options.get("dns_servers") or []]

    return Config(
        interface=interface, ssid=ssid, passphrase=passphrase, band=band, channel=channel,
        zigbee_channel=zigbee,
        country=country, hide_ssid=_bool(options, "hide_ssid"),
        client_isolation=_bool(options, "client_isolation"), mode=mode,
        address=iface, dhcp_start=start, dhcp_end=end, lease_hours=lease_hours,
        dns_servers=dns_servers, client_internet=_bool(options, "client_internet"),
        client_lan=_bool(options, "client_lan"),
        upstream_interface=upstream_interface,
        lan_dns_rewrites=_lan_dns_rewrites(options),
        device_trackers=_bool(options, "device_trackers"),
        hostapd_options=_lines(options, "hostapd_options"),
        dnsmasq_options=_lines(options, "dnsmasq_options"),
        log_level=log_level,
    )


def _bridge_range(options):
    """Bridge mode: the clients get addresses of the LAN, from a range that
    the LAN's own DHCP server must not use."""
    if not (_str(options, "dhcp_start") and _str(options, "dhcp_end")):
        raise ConfigError("bridge mode needs dhcp_start and dhcp_end: a range of your LAN's "
                          "addresses that its router doesn't give out, e.g. 192.168.1.230 "
                          "to 192.168.1.250")
    start = _ip(options["dhcp_start"], "dhcp_start")
    end = _ip(options["dhcp_end"], "dhcp_end")
    if start > end:
        raise ConfigError("dhcp_start must not be after dhcp_end")
    return start, end


def bridge_to(cfg, lan, gateway):
    """Bridge mode, when starting: the clients join the network of lan (the
    host's address on the upstream interface), with gateway (the LAN's router)
    as theirs. Checks the DHCP range against them. Raises ConfigError."""
    if lan is None:
        raise ConfigError("bridge mode: the upstream interface has no IPv4 address")
    if gateway is None:
        raise ConfigError("bridge mode: no default gateway on the upstream interface")
    net = lan.network
    for name, ip in (("dhcp_start", cfg.dhcp_start), ("dhcp_end", cfg.dhcp_end)):
        if ip not in net or ip in (net.network_address, net.broadcast_address):
            raise ConfigError(f"{name}: {ip} is not a host address of the LAN, {net}")
    for what, ip in (("Home Assistant's address", lan.ip), ("the LAN's router", gateway)):
        if cfg.dhcp_start <= ip <= cfg.dhcp_end:
            raise ConfigError(f"the DHCP range {cfg.dhcp_start}-{cfg.dhcp_end} includes "
                              f"{what}, {ip}")
    cfg.address = lan
    cfg.lan_gateway = gateway


def _router_network(options):
    """Router mode: the clients' own network and DHCP range."""
    netmask = _str(options, "netmask", "255.255.255.0")
    address = _str(options, "address", "192.168.50.1")
    ip = _ip(address, "address")
    try:
        iface = ipaddress.IPv4Interface(f"{ip}/{netmask}")
    except ValueError:
        raise ConfigError(f"netmask: '{netmask}' is not a netmask, e.g. 255.255.255.0") from None
    if iface.network.prefixlen > 29:
        raise ConfigError("netmask: the network needs room for clients, at most 255.255.255.248")
    if iface.ip in (iface.network.network_address, iface.network.broadcast_address):
        raise ConfigError(f"address: {iface.ip} is the network's own address, use e.g. "
                          f"{iface.network.network_address + 1}")

    start, end = default_dhcp_range(iface)
    if _str(options, "dhcp_start"):
        start = _ip(options["dhcp_start"], "dhcp_start")
    if _str(options, "dhcp_end"):
        end = _ip(options["dhcp_end"], "dhcp_end")
    for name, ip in (("dhcp_start", start), ("dhcp_end", end)):
        if ip not in iface.network or ip in (iface.network.network_address, iface.network.broadcast_address):
            raise ConfigError(f"{name}: {ip} is not a host address in {iface.network}")
    if start > end:
        raise ConfigError("dhcp_start must not be after dhcp_end")
    if start <= iface.ip <= end:
        raise ConfigError(f"the DHCP range {start}-{end} includes the address {iface.ip}")
    return iface, start, end


def load(path="/data/options.json"):
    return parse(load_options(path))


def load_options(path="/data/options.json"):
    """Read raw add-on options so persistent settings can migrate them first."""
    try:
        with open(path) as f:
            options = json.load(f)
    except (OSError, ValueError) as err:
        raise ConfigError(f"Could not read options from {path}: {err}") from None
    if not isinstance(options, dict):
        raise ConfigError("options: expected a JSON object")
    return options
