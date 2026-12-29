"""Run the Wi-Fi Router web UI with fake devices.

Only the hardware and the services are fake: the settings, their confirmation and
the backups work as in the app, in a temporary folder."""

import argparse
import os
import tempfile
import threading
import time

import channel_scan
import config
import netsetup
import router_manager
import router_settings
import web
from router import Router

DEVICES = {
    "aa:bb:cc:dd:ee:01": {
        "name": "Kitchen lamp", "reserved_ip": "192.168.50.101", "internet": "deny",
        "dns": "rewrite", "dns_rules": [{"domain": "api.example.com", "ip": "192.168.50.10"}]},
    "aa:bb:cc:dd:ee:02": {"name": "ESP thermostat"},
    "aa:bb:cc:dd:ee:03": {"name": "Printer", "internet": "allow"},
    "aa:bb:cc:dd:ee:04": {"blocked": True},
}
LEASES = {
    "aa:bb:cc:dd:ee:01": {"hostname": "kitchen-lamp", "ip": "192.168.50.101"},
    "aa:bb:cc:dd:ee:02": {"hostname": "esp-thermostat", "ip": "192.168.50.102"},
    "aa:bb:cc:dd:ee:03": {"hostname": "printer", "ip": "192.168.50.103"},
    "aa:bb:cc:dd:ee:04": {"hostname": "", "ip": "192.168.50.104"},
}


class FakeControl:
    """hostapd's control interface: two connected devices."""

    def __init__(self):
        self.connected = {
            "aa:bb:cc:dd:ee:01": {"signal": -54, "connected_time": 42 * 60,
                                  "rx_bytes": 12_500_000, "tx_bytes": 3_400_000},
            "aa:bb:cc:dd:ee:02": {"signal": -68, "connected_time": 18 * 60,
                                  "rx_bytes": 1_200_000, "tx_bytes": 840_000},
        }

    def stations(self):
        return {mac: {"authorized": True, **info} for mac, info in self.connected.items()}

    def deauthenticate(self, mac):
        return self.connected.pop(mac, None) is not None

    deny = deauthenticate

    def allow(self, _mac):
        return True


class FakeProcess:
    @staticmethod
    def running():
        return True


class FakeRouter(Router):
    control = FakeControl()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ctrl = self.control

    def start(self):
        self.upstream = "eth0"
        self.hostapd = FakeProcess()
        self.started_at = time.time()
        self.adapter_tested = True
        self.client_limit = {"count": 7, "exact": False}
        if self.cfg.mode == "bridge":
            self.cfg.lan_gateway = "192.168.1.1"

    def stop(self):
        self.hostapd = self.started_at = None

    def supervise(self):
        pass

    def poll(self):
        with self.lock:
            self._stations, self._leases = self.ctrl.stations(), LEASES
            self._check_silence()
            self.store.seen(self._connected(), self._leases)

    def state(self):
        self.poll()
        return super().state()

    def _configure_lan_dns(self, host_addresses=None):
        pass

    def dns_state(self):
        settings = self.dns_settings_store.get()
        return {
            "settings": settings,
            "restricted": {"error": None},
            "iot": {"status": "unavailable" if self.cfg.mode == "bridge" else "working",
                    "message": ""},
            "lan": {"status": "running" if settings["lan_dns_rewrites"] else "not_configured",
                    "message": ""},
        }

    def diagnose_dns(self):
        settings = self.dns_settings_store.get()
        return {
            "lan_listener": {"status": "not_configured", "checks": []},
            "home_assistant_resolver": {"status": "not_configured", "checks": []},
            "service": {"status": "reachable" if settings["diagnostic_host"]
                        else "not_configured"},
        }


def fake_adapters(configured="", tested="", usable=""):
    return {"error": None, "interfaces": [{
        "name": name, "recognized": True, "ap_mode_supported": True, "support_error": None,
        "tested": name == tested, "usable": name == usable, "available": True,
        "availability_status": "available", "availability_reason": None,
        "host_connection_risk": False, "host_connection_reasons": [],
        "kind": kind, "chip": chip, "unreliable": chip == "RTL8812BU",
    } for name, kind, chip in (("wlan0", "builtin", None), ("wlan1", "usb", "RTL8812BU"))]}


def create_router(data_dir, new=False):
    netsetup.wifi_interfaces = lambda: ["wlan0", "wlan1"]
    netsetup.wifi_adapter_statuses = fake_adapters
    netsetup.interface_index = {"wlan0": 3, "wlan1": 4}.get
    netsetup.uplinks = lambda _wifi_interface="": {"automatic": "end0", "interfaces": [
        {"name": "end0", "address": "192.168.1.20"}, {"name": "wg0", "address": "10.8.0.2"}]}
    channel_scan.inspect_channels = lambda _interface, _country: {
        "2.4": list(range(1, 14)), "5": [36, 40, 44, 48]}
    router_manager.Router = FakeRouter
    store = router_settings.RouterSettingsStore(os.path.join(data_dir, "router-settings.json"), {} if new else {
        "interface": "wlan0", "ssid": "IoT Simulator", "country_select": "DE",
        "channel_24": "6", "client_lan": True})
    router = router_manager.RouterManager(config.parse(store.get()), store,
                                          data_dir=data_dir, run_dir=data_dir)
    if not new:
        router.restore_clients(DEVICES)
        router.start()
    return router


def main():
    parser = argparse.ArgumentParser(description="Simulate the Wi-Fi Router web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8199, type=int)
    parser.add_argument("--viewer", action="store_true",
                        help="show what users who aren't administrators see")
    parser.add_argument("--new", action="store_true",
                        help="start like a new installation, without settings")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as data_dir:
        router = create_router(data_dir, args.new)
        server = web.serve(router, args.host, args.port, allowed_clients=(args.host, "::1"),
                           check_access=lambda _headers: {"admin": not args.viewer,
                                                          "verified": True})
        print(f"Wi-Fi Router simulation: http://{args.host}:{server.server_address[1]}")
        print("Press Ctrl+C to stop.")
        try:
            while not threading.Event().wait(1):
                router.supervise()
        except KeyboardInterrupt:
            pass
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
