"""Preparing the host's network: the Wi-Fi interface, forwarding, the upstream."""

import ipaddress
import json
import logging
import os
import re
import struct
import subprocess
import time

from config import ConfigError

log = logging.getLogger(__name__)

RFKILL_TYPE_WLAN = 1
RFKILL_OP_CHANGE_ALL = 3


def run(args, check=False):
    result = subprocess.run(args, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}: {result.stderr.strip() or result.stdout.strip()}")
    return result


def wifi_interfaces():
    """Names of the wireless interfaces, from sysfs."""
    try:
        return sorted(n for n in os.listdir("/sys/class/net")
                      if os.path.exists(f"/sys/class/net/{n}/wireless")
                      or os.path.exists(f"/sys/class/net/{n}/phy80211"))
    except OSError:
        return []


def _rfkill_blocked(phy_index):
    base = "/sys/class/rfkill"
    try:
        devices = os.listdir(base)
    except OSError:
        return None
    names = {f"phy{phy_index}", f"phy#{phy_index}"}
    seen = False
    for device in devices:
        path = os.path.join(base, device)
        try:
            with open(os.path.join(path, "name")) as file:
                name = file.read().strip()
            with open(os.path.join(path, "type")) as file:
                kind = file.read().strip()
            if kind != "wlan" or name not in names:
                continue
            seen = True
            with open(os.path.join(path, "soft")) as file:
                soft = file.read().strip() == "1"
            with open(os.path.join(path, "hard")) as file:
                hard = file.read().strip() == "1"
            if soft or hard:
                return True
        except OSError:
            continue
    return False if seen else None


# How many devices can be connected at once, where the driver doesn't report it.
# From documentation and reports, not exact: it depends on the firmware.
CLIENT_LIMITS = {
    # The built-in Wi-Fi of the Raspberry Pi 3B+, 4 and 5 (CYW43455), by its SDIO id
    ("brcmfmac", "0xa9bf"): 7,
    ("ath9k_htc", None): 7,
    ("mt7921u", None): 15,
}


# The chips of common USB adapters, by driver
USB_CHIPS = {
    "rtw88_8822bu": "RTL8812BU", "rtw88_8812au": "RTL8812AU", "rtw88_8814au": "RTL8814AU",
    "mt76x0u": "MT7610U", "mt76x2u": "MT7612U", "mt7921u": "MT7921AU", "mt7925u": "MT7925",
    "ath9k_htc": "AR9271",
}
# Until this kernel, the access point of Realtek USB adapters can go silent: nothing
# is received and no device can connect. Home Assistant OS has it since 19.0.
RTW88_USB_FIXED = (6, 18, 64)


def _device_link(name, link):
    try:
        return os.path.basename(os.readlink(f"/sys/class/net/{name}/device/{link}"))
    except OSError:
        return None


def adapter_details(name):
    """What the adapter is ("usb", "builtin" or None), its chip if known, and
    whether its driver is known to fail as an access point on this kernel."""
    driver = _device_link(name, "driver") or ""
    kind = {"usb": "usb", "sdio": "builtin", "pci": "builtin"}.get(
        _device_link(name, "subsystem"))
    kernel = re.match(r"(\d+)\.(\d+)(?:\.(\d+))?", os.uname().release)
    unreliable = bool(re.fullmatch(r"rtw88_\w+u", driver) and kernel
                      and tuple(int(n or 0) for n in kernel.groups()) < RTW88_USB_FIXED)
    return {"kind": kind, "chip": USB_CHIPS.get(driver), "unreliable": unreliable}


def client_limit(name):
    """{"count", "exact"} of the devices the adapter can serve at once, or None
    if unknown."""
    try:
        info = run(["iw", "dev", name, "info"], check=True).stdout
        phy = re.search(r"^\s*wiphy\s+(\d+)\s*$", info, re.MULTILINE)
        if phy:
            info = run(["iw", "phy", f"phy{phy[1]}", "info"], check=True).stdout
            reported = re.search(r"Maximum associated stations in AP mode:\s*(\d+)", info)
            if reported and int(reported[1]):
                return {"count": int(reported[1]), "exact": True}
    except (OSError, RuntimeError) as err:
        log.debug("Client limit of %s: %s", name, err)
    device = f"/sys/class/net/{name}/device"
    driver = _device_link(name, "driver")
    if not driver:
        return None
    try:
        with open(f"{device}/device") as file:
            chip = file.read().strip().lower()
    except OSError:
        chip = None
    count = CLIENT_LIMITS.get((driver, chip)) or CLIENT_LIMITS.get((driver, None))
    return {"count": count, "exact": False} if count else None


def _route_uses_interface(route, name):
    if route.get("dev") == name:
        return True
    return any(hop.get("dev") == name for hop in route.get("nexthops", [])
               if isinstance(hop, dict))


def _host_address_is_relevant(value):
    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        return True
    if address.is_loopback or address.is_unspecified:
        return False
    return not (address.version == 6 and address.is_link_local)


def wifi_adapter_statuses(configured_interface="", tested_interface="", usable_interface=""):
    """Inspect wireless adapters without changing their network state."""
    try:
        detected = wifi_interfaces()
    except OSError as err:
        return {"interfaces": [], "error": str(err)}

    try:
        routes, addressed = [], set()
        for family in ("-4", "-6"):
            route_result = run(["ip", "-j", family, "route", "show", "default"], check=True)
            family_routes = json.loads(route_result.stdout or "[]")
            if not isinstance(family_routes, list) \
                    or any(not isinstance(route, dict) for route in family_routes):
                raise ValueError("invalid default route data")
            routes.extend(family_routes)
            addresses_result = run(["ip", "-j", family, "addr", "show"], check=True)
            links = json.loads(addresses_result.stdout or "[]")
            if not isinstance(links, list) or any(not isinstance(link, dict) for link in links):
                raise ValueError("invalid interface address data")
            for link in links:
                if not isinstance(link.get("ifname"), str):
                    raise ValueError("invalid interface address data")
                address_info = link.get("addr_info", [])
                if not isinstance(address_info, list):
                    raise ValueError("invalid interface address data")
                if any(_host_address_is_relevant(address["local"])
                       for address in address_info
                       if isinstance(address, dict) and isinstance(address.get("local"), str)):
                    addressed.add(link["ifname"])
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as err:
        routes, addressed = [], set()
        inspection_error = str(err)
    else:
        inspection_error = None

    interfaces = []
    for name in detected:
        risk_reasons = []
        if any(_route_uses_interface(route, name) for route in routes):
            risk_reasons.append("default_route")
        if name in addressed:
            risk_reasons.append("host_address")
        if inspection_error:
            risk_reasons.append("inspection_incomplete")
        supported = None
        support_error = None
        available = True
        availability_reason = None
        availability_status = "unknown"
        try:
            info = run(["iw", "dev", name, "info"], check=True).stdout
            match = re.search(r"^\s*wiphy\s+(\d+)\s*$", info, re.MULTILINE)
            if not match:
                raise RuntimeError("Could not determine the adapter's PHY")
            blocked = _rfkill_blocked(match.group(1))
            if blocked is True:
                available = False
                availability_reason = "rfkill_blocked"
                availability_status = "unavailable"
            elif blocked is False:
                availability_status = "available"
            else:
                availability_reason = "rfkill_status_unavailable"
            phy_info = run(["iw", "phy", f"phy{match.group(1)}", "info"], check=True).stdout
            modes = re.search(
                r"Supported interface modes:\s*((?:\n\s+\*.*)+)", phy_info)
            if not modes:
                raise RuntimeError("Driver did not report supported interface modes")
            supported = bool(re.search(r"^\s+\*\s+AP\s*$", modes.group(1), re.MULTILINE))
        except (OSError, RuntimeError) as err:
            support_error = str(err)
            availability_reason = availability_reason or "interface_query_failed"
        interfaces.append({
            "name": name,
            "recognized": True,
            "ap_mode_supported": supported,
            "support_error": support_error,
            "tested": name == tested_interface,
            "usable": name == usable_interface,
            "available": available,
            "availability_status": availability_status,
            "availability_reason": availability_reason,
            "host_connection_risk": bool(risk_reasons),
            "host_connection_reasons": risk_reasons,
            **adapter_details(name),
        })

    if configured_interface and configured_interface not in detected:
        interfaces.insert(0, {
            "name": configured_interface,
            "recognized": False,
            "ap_mode_supported": None,
            "support_error": None,
            "tested": configured_interface == tested_interface,
            "usable": False,
            "available": False,
            "availability_status": "unavailable",
            "availability_reason": "interface_not_detected",
            "host_connection_risk": False,
            "host_connection_reasons": [],
            "kind": None, "chip": None, "unreliable": False,
        })
    return {"interfaces": interfaces, "error": inspection_error}


def interface_index(name):
    """The number of the interface, None without it. Another one than before
    means that the adapter was reconnected: its setup is gone."""
    try:
        with open(f"/sys/class/net/{name}/ifindex") as file:
            return int(file.read())
    except (OSError, ValueError):
        return None


def adapter_id(name):
    """The adapter's own MAC address: the same in any USB port, unlike the
    interface's name. NetworkManager may have set another one for scanning."""
    try:
        link = json.loads(run(["ip", "-j", "link", "show", "dev", name]).stdout)[0]
    except (OSError, ValueError, IndexError):
        return None
    return link.get("permaddr") or link.get("address")


def check_interface(name):
    available = wifi_interfaces()
    if name not in available:
        raise ConfigError(f"interface: no Wi-Fi interface '{name}'. Available: "
                          f"{', '.join(available) or 'none found'}")


def unblock_wifi(device="/dev/rfkill"):
    """Undo an rfkill soft block, as `rfkill unblock wlan` does: Home Assistant
    OS may boot with Wi-Fi blocked."""
    # struct rfkill_event: idx (u32), type (u8), op (u8), soft (u8), hard (u8)
    event = struct.pack("=IBBBB", 0, RFKILL_TYPE_WLAN, RFKILL_OP_CHANGE_ALL, 0, 0)
    try:
        with open(device, "wb", buffering=0) as f:
            f.write(event)
    except OSError as err:
        log.warning(f"Could not unblock Wi-Fi with rfkill ({err}); if the access point "
                    "does not start, Wi-Fi may be blocked")


def set_managed(interface, managed):
    """Tell NetworkManager (through the host's D-Bus) to leave the interface to us, or take it back."""
    result = run(["nmcli", "device", "set", interface, "managed", "yes" if managed else "no"])
    if result.returncode != 0:
        log.warning(f"NetworkManager did not {'take back' if managed else 'release'} "
                    f"{interface}: {result.stderr.strip()}")


def wait_unmanaged(interface, timeout=10):
    """Wait until NetworkManager has let go of the interface (and its
    wpa_supplicant with it): hostapd can't use it before."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = run(["nmcli", "-t", "-f", "DEVICE,STATE", "device", "status"])
        states = dict(line.split(":", 1) for line in result.stdout.splitlines() if ":" in line)
        if result.returncode != 0 or states.get(interface, "unmanaged").startswith("unmanaged"):
            return True
        time.sleep(0.5)
    log.warning(f"NetworkManager still manages {interface}")
    return False


def addresses():
    """[(interface, IPv4Interface)] of all the host's IPv4 addresses."""
    result = run(["ip", "-j", "-4", "addr", "show"])
    try:
        data = json.loads(result.stdout or "[]")
    except ValueError:
        return []
    return [(link["ifname"], ipaddress.IPv4Interface(f"{a['local']}/{a['prefixlen']}"))
            for link in data for a in link.get("addr_info", [])]


def uplinks(wifi_interface=""):
    """The interfaces that can lead to the LAN and the internet, for the web UI:
    those with an address, without the app's own and the containers' ones."""
    found = {}
    for name, iface in addresses():
        if name not in ("lo", "docker0", "hassio", wifi_interface) \
                and not re.match(r"veth|br-[0-9a-f]{12}$", name):
            found.setdefault(name, str(iface.ip))
    return {"interfaces": [{"name": name, "address": ip} for name, ip in found.items()],
            "automatic": default_route_interface()}


def check_overlap(cfg, host_addresses):
    """The clients' network must not overlap another network of the host,
    e.g. the LAN: the host would no longer know where to send packets."""
    for name, iface in host_addresses:
        if name != cfg.interface and iface.network.overlaps(cfg.network):
            raise ConfigError(f"address: the network {cfg.network} overlaps {iface.network} of "
                              f"{name}. Use another one, e.g. 192.168.50.1")


def _default_routes():
    result = run(["ip", "-j", "-4", "route", "show", "default"])
    try:
        routes = json.loads(result.stdout or "[]")
    except ValueError:
        routes = []
    return sorted(routes, key=lambda r: r.get("metric", 0))


def default_route_interface():
    routes = _default_routes()
    return routes[0]["dev"] if routes else None


def default_gateway(interface):
    """The LAN's router: the gateway of the default route through interface."""
    for route in _default_routes():
        if route.get("dev") == interface and route.get("gateway"):
            return ipaddress.IPv4Address(route["gateway"])
    return None


def interface_address(interface, host_addresses):
    """The first IPv4Interface of interface, or None."""
    return next((iface for name, iface in host_addresses if name == interface), None)


def setup_address(cfg):
    iface = cfg.interface
    run(["ip", "link", "set", iface, "down"])
    run(["ip", "addr", "flush", "dev", iface])
    # Bridge mode: the host's LAN address, also on the Wi-Fi so dnsmasq serves
    # the LAN's network there, but without a route: the LAN stays on the
    # upstream interface, and only the DHCP range is routed to the Wi-Fi.
    extra = ["noprefixroute"] if cfg.mode == "bridge" else []
    run(["ip", "addr", "add", str(cfg.address), "dev", iface, *extra], check=True)
    run(["ip", "link", "set", iface, "up"])


def add_pool_routes(cfg):
    """Bridge mode: route the clients' addresses to the Wi-Fi. Called again
    after hostapd (re)starts, as taking the interface down drops them."""
    for net in cfg.pool:
        run(["ip", "route", "replace", str(net), "dev", cfg.interface, "src", str(cfg.address.ip)])


def remove_pool_routes(cfg):
    """Remove bridge routes installed for this access-point interface."""
    for net in cfg.pool:
        result = run(["ip", "route", "del", str(net), "dev", cfg.interface])
        if result.returncode != 0:
            log.debug("Bridge route %s on %s was already absent: %s",
                      net, cfg.interface, result.stderr.strip())


def set_proxy_arp(interface, value):
    """Answer ARP requests for addresses routed through another interface:
    how the Wi-Fi and the LAN become one network in bridge mode, while the
    host's own network setup stays as it is. Returns the old value."""
    path = f"/proc/sys/net/ipv4/conf/{interface}/proxy_arp"
    try:
        with open(path) as f:
            old = int(f.read().strip())
        with open(path, "w") as f:
            f.write(str(value))
    except (OSError, ValueError) as err:
        raise RuntimeError(f"Cannot turn on proxy ARP on {interface}: {err}") from None
    try:
        # Answer right away rather than after up to 0.8 s
        with open(f"/proc/sys/net/ipv4/neigh/{interface}/proxy_delay", "w") as f:
            f.write("0")
    except OSError:
        pass
    return old


def restore_proxy_arp(interface, old):
    if old is None:
        return
    try:
        with open(f"/proc/sys/net/ipv4/conf/{interface}/proxy_arp", "w") as f:
            f.write(str(old))
    except OSError as err:
        log.warning(f"Could not restore proxy ARP on {interface}: {err}")


def teardown_address(interface):
    run(["ip", "addr", "flush", "dev", interface])
    run(["ip", "link", "set", interface, "down"])


def enable_forwarding():
    """IPv4 forwarding, for the LAN and the internet. Docker usually has it on already."""
    path = "/proc/sys/net/ipv4/ip_forward"
    try:
        with open(path) as f:
            if f.read().strip() == "1":
                return True
        with open(path, "w") as f:
            f.write("1")
        return True
    except OSError as err:
        log.warning(f"Cannot enable IPv4 forwarding ({err}): clients get no LAN or internet")
        return False
