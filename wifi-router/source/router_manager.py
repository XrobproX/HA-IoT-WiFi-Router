"""Apply router settings as confirmed, rollback-capable runtime transactions."""

import copy
import logging
import secrets
import threading
import time

import channel_scan
import config
import countries
import netsetup
from router import Router

log = logging.getLogger(__name__)
CONFIRMATION_SECONDS = 120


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
            self.router.poll()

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
                }
            return {
                "settings": (copy.deepcopy(self.pending["settings"]) if self.pending
                             else self.settings_store.get()),
                "transaction": pending,
                "ap_running": bool(self.router.hostapd and self.router.hostapd.running()),
                "error": self.router.error,
            }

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
            self.pending = None
            self.on_change and self.on_change()
            return self.settings_state()

    def rollback_settings(self, transaction_id):
        with self.lock:
            if not self.pending or transaction_id != self.pending["id"]:
                raise ValueError("settings: no matching change is awaiting confirmation")
            self._rollback("change rejected by user")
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

    def import_dns_settings(self, data):
        with self.lock:
            if self.pending:
                raise ValueError("DNS settings cannot change during a router settings transaction")
            return self.router.import_dns_settings(data)
