"""Apply router settings as confirmed, rollback-capable runtime transactions."""

import copy
import json
import logging
import os
import secrets
import threading
import time

import backup
import channel_scan
import config
import countries
import dns_settings
import netsetup
from router import Router

log = logging.getLogger(__name__)
CONFIRMATION_SECONDS = 120
# A reconnected adapter may need a moment until it can be used
RECONNECT_ATTEMPTS = 5
RECONNECT_SECONDS = 10


class HostConnectionConfirmationRequired(ValueError):
    pass


class RouterManager:
    def __init__(self, cfg, settings_store, data_dir="/data", run_dir="/run/wifi-router",
                 on_change=None):
        self.settings_store = settings_store
        self.data_dir = data_dir
        self.run_dir = run_dir
        self.on_change = on_change
        self.router = self._new_router(cfg)
        self.pending = None
        self.lock = threading.RLock()
        # The adapter last used, to find it again in another USB port
        self._adapter_file = os.path.join(data_dir, "adapter.json")
        self._adapter = self._load_adapter()
        self._adapter_checked = None
        self._reconnect_attempts = 0
        self._reconnect_at = 0.0

    def _new_router(self, cfg):
        return Router(cfg, data_dir=self.data_dir, run_dir=self.run_dir,
                      on_change=self.on_change)

    def __getattr__(self, name):
        value = getattr(self.router, name)
        if not callable(value):
            return value

        def call(*args, **kwargs):
            with self.lock:
                return getattr(self.router, name)(*args, **kwargs)
        return call

    @property
    def error(self):
        return self.router.error

    @error.setter
    def error(self, value):
        self.router.error = value

    def start(self):
        with self.lock:
            if self.router.cfg.country not in countries.COUNTRY_CODES:
                raise config.ConfigError("country_select: select a valid Wi-Fi country code")
            self.router.start()

    def stop(self):
        with self.lock:
            self.router.stop()

    def poll(self):
        with self.lock:
            self._follow_adapter()
            self.router.poll()

    # The adapter can be disconnected and come back, also in another USB port

    def _load_adapter(self):
        try:
            with open(self._adapter_file) as file:
                adapter = json.load(file)
            return {"name": str(adapter["name"]), "id": str(adapter["id"])}
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def _remember_adapter(self):
        name = self.router.cfg.interface
        self._adapter_checked = self.router
        identity = netsetup.adapter_id(name)
        adapter = {"name": name, "id": identity} if identity else None
        if adapter and adapter != self._adapter:
            self._adapter = adapter
            try:
                with open(self._adapter_file, "w") as file:
                    json.dump(adapter, file)
            except OSError as err:
                log.warning("Could not remember the Wi-Fi adapter: %s", err)

    def _moved_adapter(self):
        """The new name of the configured adapter, if it is there with another one."""
        if not self._adapter or self._adapter["name"] != self.router.cfg.interface:
            return None
        return next((name for name in netsetup.wifi_interfaces()
                     if netsetup.adapter_id(name) == self._adapter["id"]), None)

    def _follow_adapter(self):
        router, name = self.router, self.router.cfg.interface
        if not name:
            return
        index = netsetup.interface_index(name)
        if index is None and self.pending:
            self._rollback(f"Wi-Fi adapter {name} was disconnected")
            return
        moved = self._moved_adapter() if index is None else None
        if index is None and not moved:
            if not router.adapter_missing:
                log.warning("Wi-Fi adapter %s is not connected", name)
                router.stop()
                router.adapter_missing, router.error = True, None
                self.on_change and self.on_change()
            self._reconnect_attempts = 0
            return
        if self.pending:
            return
        if moved or router.adapter_missing or (
                router.adapter_index is not None and index != router.adapter_index):
            self._reconnect_attempts = RECONNECT_ATTEMPTS
            self._reconnect_at = 0.0
            router.adapter_missing = False
            if moved:
                log.info("Wi-Fi adapter %s is now %s", name, moved)
                self.settings_store.save({**self.settings_store.get(), "interface": moved})
                self._adapter = {**self._adapter, "name": moved}
        if self._reconnect_attempts and time.monotonic() >= self._reconnect_at:
            self._reconnect_attempts -= 1
            log.info("The Wi-Fi adapter was reconnected, restarting the access point")
            try:
                self.restart()
                self._reconnect_attempts = 0
            except RuntimeError as err:
                log.warning("%s", err)
                # Not another reconnection
                self.router.adapter_index = netsetup.interface_index(self.router.cfg.interface)
            self._reconnect_at = time.monotonic() + RECONNECT_SECONDS
        elif self._adapter_checked is not self.router and self.router.hostapd:
            self._remember_adapter()

    def state(self):
        # Without the lock: the page must not wait for a router that starts or stops
        return self.router.state()

    def supervise(self):
        with self.lock:
            if self.pending and time.monotonic() >= self.pending["deadline"]:
                self._rollback("confirmation timed out")
                return
            try:
                self.router.supervise()
            except RuntimeError as err:
                self.router.error = str(err)
                if self.pending:
                    self._rollback(f"router stopped during confirmation: {err}")
                else:
                    log.error("Router service failed: %s", err)
                    self.router.stop()

    def settings_state(self):
        with self.lock:
            pending = None
            if self.pending:
                pending = {
                    "id": self.pending["id"],
                    "deadline": time.time() + max(
                        0, self.pending["deadline"] - time.monotonic()),
                    "seconds_remaining": max(
                        0, int(self.pending["deadline"] - time.monotonic())),
                    # From a backup: its other areas follow once this is confirmed
                    "restore": "restore" in self.pending,
                    "restores": list(self.pending.get("restore", ())),
                    "adjusted": self.pending.get("adjusted", []),
                    "devices": self._devices_back(),
                }
            return {
                "settings": (copy.deepcopy(self.pending["settings"]) if self.pending
                             else self.settings_store.get()),
                "transaction": pending,
                "ap_running": bool(self.router.hostapd and self.router.hostapd.running()),
                "error": self.router.error,
            }

    def _devices_back(self):
        """How many of the devices connected before the change are back."""
        before = self.pending["connected"]
        missing = self.router.missing(before)
        return {"before": len(before), "back": len(before) - len(missing), "missing": missing}

    def restart(self):
        """Set up the access point again, e.g. after its adapter failed."""
        with self.lock:
            if self.pending:
                raise ValueError("settings: a change is awaiting confirmation")
            self.router.stop()
            self.router = self._new_router(config.parse(self.settings_store.get()))
            try:
                self.start()
            except (config.ConfigError, RuntimeError, OSError, ValueError) as err:
                self.router.stop()
                self.router.error = str(err)
                raise RuntimeError(f"Could not restart the Wi-Fi: {err}") from err
            finally:
                self.on_change and self.on_change()
            return {"ok": True}

    def apply_settings(self, request):
        if (not isinstance(request, dict)
                or set(request) != {"settings", "confirmed_start", "confirm_host_risk"}
                or request.get("confirmed_start") is not True
                or not isinstance(request.get("confirm_host_risk"), bool)):
            raise ValueError("settings: explicit start confirmation and valid settings required")
        with self.lock:
            if self.pending:
                raise ValueError("settings: another change is awaiting confirmation")
            candidate = self.settings_store.validate(request["settings"])
            candidate_cfg = config.parse(candidate)
            if candidate_cfg.country not in countries.COUNTRY_CODES:
                raise ValueError("country_select: select a valid Wi-Fi country code")
            if (candidate == self.settings_store.get()
                    and self.router.hostapd and self.router.hostapd.running()):
                return {"settings": self.settings_store.get(), "transaction": None,
                        "ap_running": True}
            if candidate_cfg.interface not in netsetup.wifi_interfaces():
                raise ValueError(
                    f"interface '{candidate_cfg.interface}' is not currently available")
            if candidate_cfg.channel:
                try:
                    channels = channel_scan.inspect_channels(candidate_cfg.interface,
                                                              candidate_cfg.country)
                except (OSError, RuntimeError) as err:
                    raise ValueError(f"channel: could not verify availability: {err}") from err
                if candidate_cfg.channel not in channels[candidate_cfg.band]:
                    raise ValueError("channel: not available for the selected adapter and country")
            adapters = {
                item["name"]: item
                for item in netsetup.wifi_adapter_statuses()["interfaces"]
            }
            adapter = adapters.get(candidate_cfg.interface)
            host_risk = bool(adapter and adapter["host_connection_risk"])
            if self.router.cfg.interface == candidate_cfg.interface and adapter:
                host_risk = any(
                    reason != "host_address"
                    for reason in adapter["host_connection_reasons"])
            elif adapter:
                current = adapters.get(self.router.cfg.interface)
                if current and current["host_connection_risk"]:
                    old_reasons = current["host_connection_reasons"]
                    if self.router.started_at or self.router._interface_prepared:
                        old_reasons = [reason for reason in old_reasons
                                       if reason != "host_address"]
                    host_risk = host_risk or bool(old_reasons)
            if host_risk \
                    and not request["confirm_host_risk"]:
                raise HostConnectionConfirmationRequired(
                    f"{candidate_cfg.interface} may be used by the Home Assistant host network")

            previous = self.settings_store.get()
            was_running = bool(self.router.started_at)
            connected = self.router.expected() if was_running else set()
            candidate_router = self._new_router(candidate_cfg)
            self.router.stop()
            self.router = candidate_router
            try:
                candidate_router.start()
            except (config.ConfigError, RuntimeError, OSError, ValueError) as err:
                candidate_router.error = str(err)
                candidate_router.stop()
                self._restore(previous, was_running, f"new configuration failed: {err}")
                raise RuntimeError(f"Could not apply router settings: {err}") from err

            self.pending = {
                "id": secrets.token_urlsafe(18),
                "settings": candidate,
                "previous": previous,
                "was_running": was_running,
                "connected": connected,
                "deadline": time.monotonic() + CONFIRMATION_SECONDS,
            }
            self.on_change and self.on_change()
            return self.settings_state()

    def confirm_settings(self, transaction_id):
        with self.lock:
            if not self.pending or transaction_id != self.pending["id"]:
                raise ValueError("settings: no matching change is awaiting confirmation")
            if time.monotonic() >= self.pending["deadline"]:
                self._rollback("confirmation timed out")
                raise ValueError("settings: confirmation window has expired")
            try:
                self.settings_store.save(self.pending["settings"])
            except (config.ConfigError, OSError) as err:
                self._rollback(f"could not persist confirmed settings: {err}")
                raise RuntimeError(f"Could not save router settings: {err}") from err
            rest = self.pending.get("restore")
            self.pending = None
            self.on_change and self.on_change()
            result = {}
            if rest is not None:
                # The settings are saved by now: report a failure, don't raise it
                try:
                    self._restore_areas(rest)
                    result = {"restored": [*rest, "router"]}
                except (OSError, RuntimeError, ValueError) as err:
                    log.error("Could not restore the rest of the backup: %s", err)
                    result = {"restore_error": str(err)}
            return {**self.settings_state(), **result}

    def rollback_settings(self, transaction_id):
        with self.lock:
            if not self.pending or transaction_id != self.pending["id"]:
                raise ValueError("settings: no matching change is awaiting confirmation")
            reason = "change rejected by user"
            self._rollback(reason)
            if self.router.error == reason:
                # As asked for: nothing to warn about
                self.router.error = None
            return self.settings_state()

    def _rollback(self, reason):
        pending = self.pending
        if not pending:
            return
        self.pending = None
        self.router.stop()
        self._restore(pending["previous"], pending["was_running"], reason)

    def _restore(self, settings, was_running, reason):
        try:
            old_router = self._new_router(config.parse(settings))
        except (config.ConfigError, RuntimeError, OSError, ValueError) as err:
            self.router.error = f"{reason}; rollback setup failed: {err}"
            log.error("Router settings rollback setup failed: %s", err)
            return
        self.router = old_router
        if was_running:
            try:
                old_router.start()
            except (config.ConfigError, RuntimeError, OSError, ValueError) as err:
                old_router.error = f"{reason}; rollback failed: {err}"
                log.error("Router settings rollback failed: %s", err)
                return
        old_router.error = reason
        log.warning("Router settings rolled back: %s", reason)
        self.on_change and self.on_change()

    def update_dns_settings(self, changes):
        with self.lock:
            if self.pending:
                raise ValueError("DNS settings cannot change during a router settings transaction")
            return self.router.update_dns_settings(changes)

    # Backup

    def create_backup(self, include_passphrase=False):
        with self.lock:
            return backup.create(self.router.store.backup(),
                                 self.router.dns_settings_store.get(),
                                 self.settings_store.get(), include_passphrase)

    def restore_backup(self, data, areas, confirm_host_risk=False):
        """Replace the chosen areas with those of a backup file.

        All are validated before the first one changes. The router settings are
        applied like a change on the page: the other areas, which can depend on
        the network, follow when the user confirms them."""
        contents = backup.read(data)
        if not isinstance(areas, list) or not areas or not isinstance(confirm_host_risk, bool) \
                or not all(isinstance(area, str) and area in contents for area in areas):
            raise ValueError("backup: choose what to restore from the file")
        with self.lock:
            if self.pending:
                raise ValueError("backup: a change of the router settings awaits confirmation")
            rest = {area: contents[area] for area in backup.AREAS
                    if area in areas and area != "router"}
            cfg, settings, adjusted = self.router.cfg, None, []
            if "router" in areas:
                settings, adjusted = self._restorable_settings(contents["router"])
                cfg = config.parse(settings)
            if "devices" in rest:
                self.router.store.check(rest["devices"], cfg)
            dns = self._dns_changes(rest)
            if dns:
                dns_settings.normalize({**self.router.dns_settings_store.get(), **dns})

            restored = []
            if settings:
                self.apply_settings({"settings": settings, "confirmed_start": True,
                                     "confirm_host_risk": confirm_host_risk})
                if self.pending:
                    self.pending.update(restore=rest, adjusted=adjusted)
                    return {**self.settings_state(), "restored": []}
                # They were in use already
                restored.append("router")
            self._restore_areas(rest)
            return {**self.settings_state(), "restored": [*rest, *restored]}

    @staticmethod
    def _dns_changes(contents):
        return {key: value for area in backup.DNS_AREAS
                for key, value in contents.get(area, {}).items()}

    def _restore_areas(self, contents):
        dns = self._dns_changes(contents)
        if dns:
            self.router.update_dns_settings(dns)
        if "devices" in contents:
            self.router.restore_clients(contents["devices"])

    def _restorable_settings(self, saved):
        """The router settings of a backup, made to fit this host: returns them and
        the names of those that had to differ. What the file lacks, e.g. the
        password, stays as it is."""
        current = self.settings_store.get()
        settings = self.settings_store.validate({**current, **saved})
        adjusted = []
        available = netsetup.wifi_interfaces()
        if settings["interface"] not in available:
            # Adapters can have another name on another host
            choices = [current["interface"]] if current["interface"] in available else available
            if len(choices) == 1:
                settings["interface"] = choices[0]
                adjusted.append("interface")
        cfg = config.parse(settings)
        if cfg.channel and cfg.interface in available:
            try:
                channels = channel_scan.inspect_channels(cfg.interface, cfg.country)[cfg.band]
            except (OSError, RuntimeError):
                channels = []
            if cfg.channel not in channels:
                settings["channel_24" if cfg.band == "2.4" else "channel_5"] = "auto"
                adjusted.append("channel")
        return settings, adjusted
