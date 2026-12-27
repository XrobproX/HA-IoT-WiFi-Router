"""Persistent router settings migrated from the Home Assistant app options."""

import copy
import json
import os
import secrets

import config

SETTINGS_VERSION = 1
SETTINGS_KEYS = (
    "interface", "ssid", "passphrase", "band", "channel_24", "channel_5",
    "zigbee_channel", "country_select", "hide_ssid", "mode", "address", "netmask",
    "dhcp_start", "dhcp_end", "lease_hours", "client_internet", "client_lan",
    "client_isolation", "upstream_interface", "device_trackers", "hostapd_options",
    "dnsmasq_options", "log_level",
)
DEFAULTS = {
    "interface": "",
    "ssid": "Wi-Fi Router",
    "band": "2.4",
    "channel_24": "auto",
    "channel_5": "auto",
    "zigbee_channel": "none",
    "country_select": "none",
    "hide_ssid": False,
    "mode": "router",
    "address": "192.168.50.1",
    "netmask": "255.255.255.0",
    "dhcp_start": "",
    "dhcp_end": "",
    "lease_hours": 24,
    "client_internet": False,
    "client_lan": False,
    "client_isolation": False,
    "upstream_interface": "",
    "device_trackers": False,
    "hostapd_options": [],
    "dnsmasq_options": [],
    "log_level": "info",
}


def private_opener(path, flags):
    """For open(): a file only its owner can read, from the start."""
    fd = os.open(path, flags, 0o600)
    # The mode only applies to a new file
    os.fchmod(fd, 0o600)
    return fd


class RouterSettingsStore:
    """Keep confirmed router settings separate from transient app options."""

    def __init__(self, path, legacy):
        self.path = path
        if os.path.exists(path):
            self.settings = self._read()
            return

        migrated = {**DEFAULTS}
        migrated.update({key: legacy[key] for key in SETTINGS_KEYS if key in legacy})
        if not migrated.get("passphrase"):
            migrated["passphrase"] = secrets.token_urlsafe(18)
        if not migrated.get("ssid"):
            migrated["ssid"] = DEFAULTS["ssid"]
        self.settings = self._validate(migrated)
        self._write(self.settings)

    def _read(self):
        try:
            with open(self.path) as file:
                data = json.load(file)
        except (OSError, ValueError) as err:
            raise config.ConfigError(f"Could not read router settings from {self.path}: {err}") \
                from None
        if not isinstance(data, dict) or data.get("version") != SETTINGS_VERSION:
            raise config.ConfigError("Router settings: unsupported or invalid version")
        return self._validate(data.get("settings"))

    @staticmethod
    def _validate(settings):
        if not isinstance(settings, dict) or set(settings) != set(SETTINGS_KEYS):
            raise config.ConfigError("Router settings: missing or unexpected fields")
        try:
            config.parse(settings)
        except (config.ConfigError, TypeError, ValueError) as err:
            raise config.ConfigError(f"Router settings: {err}") from None
        return copy.deepcopy(settings)

    def validate(self, settings):
        return self._validate(settings)

    def save(self, settings):
        validated = self._validate(settings)
        self._write(validated)
        self.settings = validated

    def _write(self, settings):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = f"{self.path}.tmp"
        with open(tmp, "w", opener=private_opener) as file:
            json.dump({"version": SETTINGS_VERSION, "settings": settings},
                      file, indent=1, sort_keys=True)
        os.replace(tmp, self.path)

    def get(self):
        return copy.deepcopy(self.settings)
