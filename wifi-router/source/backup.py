"""The backup file: the devices, the DNS settings and the router settings in one."""

import datetime
import os

import dns_settings

VERSION = 2
# The parts that can be restored on their own
AREAS = ("devices", "rewrites", "dns", "router")
DNS_AREAS = ("rewrites", "dns")


def create(clients, dns, settings, include_passphrase=False):
    """clients: {mac: settings}, dns: the global DNS settings, settings: the router's."""
    if not include_passphrase:
        settings = {key: value for key, value in settings.items() if key != "passphrase"}
    return {
        "version": VERSION,
        "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "app_version": os.environ.get("APP_VERSION", "dev"),
        "devices": clients,
        "dns": dns,
        "router": settings,
    }


def read(data):
    """The areas in a backup file, {area: content}. Also reads the separate files
    of the devices and of the DNS settings from before 2.2.0. The contents are
    not validated yet."""
    if not isinstance(data, dict):
        raise ValueError("backup: not a Wi-Fi Router backup")
    if data.get("version") == VERSION:
        devices, dns, router = data.get("devices"), data.get("dns"), data.get("router")
    elif data.get("version") == 1:
        devices, router = data.get("clients"), None
        dns = {key: value for key, value in data.items() if key not in ("version", "clients")}
        dns = dns or None
    else:
        raise ValueError("backup: not a Wi-Fi Router backup, or from a newer version")
    for part in (devices, dns, router):
        if part is not None and not isinstance(part, dict):
            raise ValueError("backup: damaged file")
    areas = {}
    if devices is not None:
        areas["devices"] = devices
    if dns is not None:
        if not dns_settings.REQUIRED <= set(dns) or not all(
                isinstance(dns[key], list) for key in dns_settings.REQUIRED):
            raise ValueError("backup: damaged DNS settings")
        areas["rewrites"] = {"lan_dns_rewrites": dns["lan_dns_rewrites"]}
        areas["dns"] = {key: value for key, value in dns.items() if key != "lan_dns_rewrites"}
    if router is not None:
        if not isinstance(router.get("ssid"), str):
            raise ValueError("backup: damaged router settings")
        areas["router"] = router
    if not areas:
        raise ValueError("backup: not a Wi-Fi Router backup")
    return areas


def describe(data):
    """What the page shows about a backup file before restoring it."""
    areas = read(data)
    summary = {}
    if "devices" in areas:
        summary["devices"] = {"count": len(areas["devices"])}
    if "rewrites" in areas:
        summary["rewrites"] = {"count": len(areas["rewrites"]["lan_dns_rewrites"])}
    if "dns" in areas:
        summary["dns"] = {}
    if "router" in areas:
        summary["router"] = {"ssid": areas["router"]["ssid"],
                             "passphrase": bool(areas["router"].get("passphrase"))}
    return {
        "created": data["created"] if isinstance(data.get("created"), str) else None,
        "app_version": data["app_version"] if isinstance(data.get("app_version"), str) else None,
        "areas": summary,
    }
