"""The access point: sets up the host, runs hostapd and dnsmasq, and applies
the clients' settings."""

import logging
import os
import signal
import socket
import subprocess
import threading
import time

import channel_scan
import config
import dnsmasq
import dns_proxy
import dns_probe
import dns_settings
import firewall
import hostapd
import netsetup
from clients import ClientStore, normalize_mac
from router_settings import private_opener

log = logging.getLogger(__name__)


class Process:
    """A daemon whose output goes to our log."""

    def __init__(self, name, args):
        self.name = name
        self.args = args
        self.proc = None
        self.started = 0.0
        self.failures = 0

    def start(self):
        self.proc = subprocess.Popen(self.args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, bufsize=1, errors="replace")
        self.started = time.monotonic()
        threading.Thread(target=self._log_output, args=(self.proc,), daemon=True).start()

    def _log_output(self, proc):
        for line in proc.stdout:
            line = line.rstrip()
            if line:
                log.info(f"{self.name}: {line}")

    def running(self):
        return self.proc is not None and self.proc.poll() is None

    def signal(self, sig):
        if self.running():
            self.proc.send_signal(sig)

    def stop(self, timeout=5):
        if not self.running():
            return
        self.proc.terminate()
        try:
            self.proc.wait(timeout)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()


def probe(addresses):
    """Make the devices send something: they answer, at least the ARP request."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setblocking(False)
        for address in addresses:
            try:
                sock.sendto(b"", (address, 9))
            except OSError as err:
                log.debug("Could not probe %s: %s", address, err)


class Router:
    # Without a sign of life from any device for this long, the adapter has
    # probably failed. Idle devices are asked for one before.
    PROBE_AFTER = 20
    SILENT_AFTER = 60

    def __init__(self, cfg, data_dir="/data", run_dir="/run/wifi-router", on_change=None):
        self.cfg = cfg
        self.run_dir = run_dir
        self.paths = {
            "hostapd_conf": f"{run_dir}/hostapd.conf",
            "dnsmasq_conf": f"{run_dir}/dnsmasq.conf",
            "dns_settings": f"{data_dir}/dns-settings.json",
            "ctrl_dir": "/run/hostapd",
            "deny": f"{data_dir}/blocked.txt",
            "hosts": f"{data_dir}/dhcp-hosts.txt",
            "leases": f"{data_dir}/dnsmasq.leases",
        }
        self.dns_settings_store = dns_settings.DnsSettingsStore(
            self.paths["dns_settings"], cfg)
        settings = self.dns_settings_store.get()
        self.cfg.dns_servers = settings["dns_servers"]
        self.cfg.lan_dns_rewrites = settings["lan_dns_rewrites"]
        self.store = ClientStore(f"{data_dir}/clients.json")
        self.on_change = on_change or (lambda: None)
        self.lock = threading.RLock()
        self.stopping = threading.Event()
        self.firewall = None
        self.firewall_failed = False
        self.upstream = None
        self.hostapd = None
        self.dnsmasq = None
        self.dns_proxy = None
        # For the clients without internet access
        self.restricted_dns_proxy = None
        self.restricted_dns_error = None
        self.lan_dns_proxy = None
        self.lan_dns_address = None
        self.lan_dns_error = None
        self.dnsmasq_error = None
        self._lan_dns_retry_at = 0.0
        self.ctrl = hostapd.HostapdControl(f"{self.paths['ctrl_dir']}/{cfg.interface}")
        self.started_at = None
        self.adapter_tested = False
        self.client_limit = None
        self.error = None
        # Bridge mode: {interface: proxy_arp value before}
        self._proxy_arp = {}
        self._interface_prepared = False
        self._pool_routes_added = False
        self._stations = {}
        self._leases = {}
        self._clients = []
        self.silent = False
        self._heard = set()
        self.adapter_index = None
        self.adapter_missing = False

    # Setup

    def start(self):
        cfg = self.cfg
        os.makedirs(self.run_dir, exist_ok=True)
        netsetup.check_interface(cfg.interface)
        self.adapter_index = netsetup.interface_index(cfg.interface)
        host_addresses = netsetup.addresses()
        self.upstream = cfg.upstream_interface or netsetup.default_route_interface()
        if cfg.mode == "bridge":
            if not self.upstream:
                raise config.ConfigError("bridge mode: no upstream interface (no default route)")
            config.bridge_to(cfg, netsetup.interface_address(self.upstream, host_addresses),
                             netsetup.default_gateway(self.upstream))
        else:
            netsetup.check_overlap(cfg, host_addresses)

        netsetup.unblock_wifi()
        netsetup.set_managed(cfg.interface, False)
        netsetup.wait_unmanaged(cfg.interface)
        netsetup.setup_address(cfg)
        self._interface_prepared = True
        if cfg.channel == 0:
            try:
                cfg.channel = channel_scan.choose(cfg.interface, cfg.band, cfg.country,
                                                  cfg.zigbee_channel)
            except RuntimeError as err:
                cfg.channel = 6 if cfg.band == "2.4" else 36
                log.warning("Automatic channel selection failed: %s; trying fallback channel "
                            "%s (%s GHz). The adapter and regulatory domain must allow this "
                            "channel; Wi-Fi and Zigbee interference were not assessed.",
                            err, cfg.channel, cfg.band)
        if cfg.mode == "bridge":
            log.info(f"Access point on {cfg.interface}: '{cfg.ssid}', channel {cfg.channel} "
                     f"({cfg.band} GHz), bridged to the LAN {cfg.network} on {self.upstream}: "
                     f"clients get {cfg.dhcp_start} to {cfg.dhcp_end}, gateway {cfg.gateway}")
        else:
            log.info(f"Access point on {cfg.interface}: '{cfg.ssid}', channel {cfg.channel} "
                     f"({cfg.band} GHz), network {cfg.address}, upstream {self.upstream or 'none'}")
        netsetup.enable_forwarding()
        self.client_limit = netsetup.client_limit(cfg.interface)

        self._write_deny_file()
        self._write_hosts_file()
        self.firewall = firewall.Firewall(firewall.detect_iptables())
        log.info(f"Clients: internet {'allowed' if cfg.client_internet else 'blocked'}, "
                 f"LAN {'allowed' if cfg.client_lan else 'blocked'} "
                 f"(using {self.firewall.iptables})")
        if not self.upstream:
            log.warning("No upstream interface yet: the rules for it are set when there is a "
                        "default route")
        self._apply_firewall()

        self._write(self.paths["dnsmasq_conf"],
                    dnsmasq.dnsmasq_conf(cfg, self.paths["leases"], self.paths["hosts"],
                                         self.upstream))
        self.dnsmasq = Process("dnsmasq", ["dnsmasq", "--keep-in-foreground",
                                           f"--conf-file={self.paths['dnsmasq_conf']}"])
        self.dnsmasq.start()
        if cfg.mode == "router":
            self.dns_proxy = dns_proxy.DnsProxy(
                str(cfg.gateway),
                lambda address: self.store.dns_rewrite_rules_for_ip(address, self._leases))
            self.dns_proxy.start()
            self._start_restricted_dns()
        self._configure_lan_dns(host_addresses)

        self._write(self.paths["hostapd_conf"],
                    hostapd.hostapd_conf(cfg, self.paths["ctrl_dir"], self.paths["deny"]),
                    private=True)
        self.hostapd = Process("hostapd", ["hostapd", self.paths["hostapd_conf"]])
        for attempt in range(1, 4):
            self.hostapd.start()
            try:
                self._wait_for_hostapd()
                break
            except RuntimeError as err:
                # e.g. "Could not connect to kernel driver" while the
                # interface is still being released
                if attempt == 3:
                    raise
                log.warning(f"{err}; retrying in 5 s")
                self.hostapd.stop()
                time.sleep(5)
                netsetup.setup_address(cfg)

        if cfg.mode == "bridge":
            for iface in (self.upstream, cfg.interface):
                self._proxy_arp[iface] = netsetup.set_proxy_arp(iface, 1)
            self._add_pool_routes()

        threading.Thread(target=self.ctrl.listen, args=(self._event, self.stopping),
                         daemon=True).start()
        self.started_at = time.time()
        self.adapter_tested = True

    def _wait_for_hostapd(self, timeout=15):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not self.hostapd.running():
                raise RuntimeError("hostapd stopped, see its messages above")
            if self.ctrl.ping():
                return
            time.sleep(0.5)
        raise RuntimeError("hostapd did not start within 15 s")

    def stop(self):
        self.stopping.set()
        for proc in (self.hostapd, self.dnsmasq):
            if proc:
                proc.stop()
        if self.dns_proxy:
            self.dns_proxy.stop()
            self.dns_proxy = None
        self._stop_restricted_dns()
        if self.lan_dns_proxy:
            self.lan_dns_proxy.stop()
        if self.firewall:
            self.firewall.remove()
            # No rules any more when a client is changed while stopped
            self.firewall = None
        for iface, old in self._proxy_arp.items():
            netsetup.restore_proxy_arp(iface, old)
        if self._pool_routes_added:
            netsetup.remove_pool_routes(self.cfg)
            self._pool_routes_added = False
        # The interface stays unmanaged by NetworkManager until the next
        # reboot: handing it back makes NetworkManager scan on it, which
        # keeps hostapd from starting right after (e.g. on a restart).
        if self._interface_prepared:
            netsetup.teardown_address(self.cfg.interface)
            self._interface_prepared = False

    @staticmethod
    def _write(path, text, private=False):
        """Replace a file. The others stay readable for dnsmasq, which reads
        them again without root rights; private is for the Wi-Fi password."""
        tmp = f"{path}.tmp"
        with open(tmp, "w", opener=private_opener if private else None) as f:
            f.write(text)
        os.replace(tmp, path)

    def _write_deny_file(self):
        self._write(self.paths["deny"], "".join(f"{mac}\n" for mac in self.store.blocked()))

    def _write_hosts_file(self):
        self._write(self.paths["hosts"], dnsmasq.hosts_file(self.store.clients))

    def _start_restricted_dns(self):
        """Start the DNS proxy that only answers local names and rewrites.
        Returns whether it runs. Without it, the clients the firewall sends
        there get no DNS at all; supervise() tries again."""
        proxy = dns_proxy.DnsProxy(
            str(self.cfg.gateway),
            lambda address: self.store.dns_rewrite_rules_for_ip(address, self._leases),
            port=firewall.RESTRICTED_DNS_PORT,
            forward_unmatched=lambda packet: dns_proxy.is_local_query(packet, self.cfg.network))
        try:
            proxy.start()
        except OSError as err:
            proxy.stop()
            self.restricted_dns_error = str(err)
            log.warning("Could not start the DNS listener for devices without internet: %s", err)
            return False
        self.restricted_dns_proxy = proxy
        self.restricted_dns_error = None
        return True

    def _stop_restricted_dns(self):
        if self.restricted_dns_proxy:
            self.restricted_dns_proxy.stop()
            self.restricted_dns_proxy = None
        self.restricted_dns_error = None

    def _configure_lan_dns(self, host_addresses=None):
        if not self.cfg.lan_dns_rewrites:
            if self.lan_dns_proxy:
                self.lan_dns_proxy.stop()
                self.lan_dns_proxy = None
            self.lan_dns_address = None
            self.lan_dns_error = None
            return
        if self.lan_dns_proxy and self.lan_dns_proxy.running():
            return
        if host_addresses is None:
            try:
                host_addresses = netsetup.addresses()
            except (OSError, RuntimeError) as err:
                self.lan_dns_address = None
                self.lan_dns_error = str(err)
                log.warning("Could not inspect LAN addresses for the DNS listener: %s", err)
                self._lan_dns_retry_at = time.monotonic() + 30
                return
        lan_address = netsetup.interface_address(self.upstream, host_addresses) \
            if self.upstream else None
        if lan_address is None:
            self.lan_dns_address = None
            self.lan_dns_error = "No IPv4 address found on the upstream interface"
            log.warning("LAN DNS rewrites are configured, but no IPv4 address was found "
                        "on the upstream interface")
            self._lan_dns_retry_at = time.monotonic() + 30
            return
        address = str(lan_address.ip)
        proxy = dns_proxy.DnsProxy(
            address, lambda _client: self.cfg.lan_dns_rewrites,
            port=53, forward_unmatched=False)
        try:
            proxy.start()
        except OSError as err:
            proxy.stop()
            self.lan_dns_proxy = None
            self.lan_dns_address = address
            self.lan_dns_error = str(err)
            log.warning("Could not start the LAN DNS listener on %s:53: %s", address, err)
            self._lan_dns_retry_at = time.monotonic() + 30
        else:
            self.lan_dns_proxy = proxy
            self.lan_dns_address = address
            self.lan_dns_error = None
            self._lan_dns_retry_at = 0.0
            log.info("LAN DNS rewrite listener on %s:53", address)

    def dns_state(self):
        with self.lock:
            settings = self.dns_settings_store.get()
            servers = settings["dns_servers"]
            restricted_error = self.restricted_dns_error
            rules = [dict(rule) for rule in self.cfg.lan_dns_rewrites]
            dnsmasq_running = bool(self.dnsmasq and self.dnsmasq.running())
            lan_running = bool(self.lan_dns_proxy and self.lan_dns_proxy.running())
            lan_address = self.lan_dns_address
            lan_error = self.lan_dns_error
            dnsmasq_error = self.dnsmasq_error
        if self.cfg.mode == "bridge":
            iot = {"status": "unavailable", "message": "DNS service is disabled in bridge mode"}
        elif not dnsmasq_running:
            iot = {"status": "stopped", "message": dnsmasq_error or "dnsmasq is not running"}
        else:
            try:
                dns_probe.resolve_a(str(self.cfg.gateway), "localhost")
                iot = {"status": "working", "message": "DNS query answered by dnsmasq"}
            except (OSError, ValueError) as err:
                iot = {"status": "error", "message": f"DNS query failed: {err}"}
        if not rules:
            lan = {"status": "not_configured", "message": "No LAN rewrite rules configured"}
        elif not lan_running:
            lan = {"status": "error", "message": lan_error or "LAN DNS listener is not running"}
        else:
            lan = {"status": "running", "message": f"Listening on {lan_address}:53"}
        return {
            "settings": settings,
            "restricted": {"error": restricted_error},
            "iot": {
                **iot, "dnsmasq_running": dnsmasq_running,
                "dns_servers": servers,
                "rewrite_bypass_warning": bool(servers) and self.cfg.mode == "router",
            },
            "lan": {**lan, "listener_running": lan_running, "address": lan_address},
        }

    def diagnose_dns(self):
        with self.lock:
            rules = [dict(rule) for rule in self.cfg.lan_dns_rewrites]
            lan_address = self.lan_dns_address
            lan_running = bool(self.lan_dns_proxy and self.lan_dns_proxy.running())

        def check_resolver(server):
            results = []
            for rule in rules:
                try:
                    answers = dns_probe.resolve_a(server, rule["domain"])
                    ok = rule["ip"] in answers
                    results.append({
                        "domain": rule["domain"], "expected": rule["ip"],
                        "answers": answers, "status": "ok" if ok else "mismatch",
                    })
                except (OSError, ValueError) as err:
                    results.append({
                        "domain": rule["domain"], "expected": rule["ip"],
                        "answers": [], "status": "error", "message": str(err),
                    })
            if not rules:
                return {"status": "not_configured", "checks": []}
            statuses = {item["status"] for item in results}
            status = "working" if statuses == {"ok"} else "error"
            return {"status": status, "checks": results}

        if lan_running and lan_address:
            direct = check_resolver(lan_address)
        elif rules:
            direct = {
                "status": "unavailable", "checks": [{
                    "domain": rule["domain"], "expected": rule["ip"], "answers": [],
                    "status": "unavailable",
                    "message": self.lan_dns_error or "LAN DNS listener is not running",
                } for rule in rules],
            }
        else:
            direct = {"status": "not_configured", "checks": []}

        home_assistant = check_resolver("172.30.32.3")
        settings = self.dns_settings_store.get()
        if settings["diagnostic_host"]:
            try:
                dns_probe.check_tcp(settings["diagnostic_host"], settings["diagnostic_port"])
                service = {"status": "reachable"}
            except OSError as err:
                service = {"status": "unreachable", "message": str(err)}
        else:
            service = {"status": "not_configured"}
        return {
            "lan_listener": direct,
            "home_assistant_resolver": home_assistant,
            "service": service,
        }

    def update_dns_settings(self, changes):
        with self.lock:
            previous = self.dns_settings_store.get()
            if (not isinstance(changes, dict) or not changes
                    or set(changes) - dns_settings.REQUIRED - set(dns_settings.OPTIONAL)
                    - dns_settings.IGNORED):
                raise ValueError("dns settings: missing or unexpected settings")
            candidate = dns_settings.normalize({**previous, **changes})
            if candidate == previous:
                return self.dns_state()
            self.dns_settings_store.save(candidate)
            self.cfg.dns_servers = candidate["dns_servers"]
            self.cfg.lan_dns_rewrites = candidate["lan_dns_rewrites"]
            if candidate["dns_servers"] != previous["dns_servers"] and self.dnsmasq:
                process = self.dnsmasq
                try:
                    self._write(self.paths["dnsmasq_conf"],
                                dnsmasq.dnsmasq_conf(
                                    self.cfg, self.paths["leases"], self.paths["hosts"],
                                    self.upstream))
                    process.stop()
                    replacement = Process(
                        "dnsmasq", ["dnsmasq", "--keep-in-foreground",
                                     f"--conf-file={self.paths['dnsmasq_conf']}"])
                    replacement.start()
                    self.dnsmasq = replacement
                    self.dnsmasq_error = None
                except (OSError, RuntimeError) as err:
                    self.dns_settings_store.save(previous)
                    self.cfg.dns_servers = previous["dns_servers"]
                    self.cfg.lan_dns_rewrites = previous["lan_dns_rewrites"]
                    try:
                        self._write(self.paths["dnsmasq_conf"],
                                    dnsmasq.dnsmasq_conf(
                                        self.cfg, self.paths["leases"], self.paths["hosts"],
                                        self.upstream))
                        if not process.running():
                            process.start()
                        self.dnsmasq = process
                    except (OSError, RuntimeError) as rollback_err:
                        self.dnsmasq_error = f"{err}; rollback failed: {rollback_err}"
                        log.error("Could not restore previous dnsmasq configuration: %s",
                                  rollback_err)
                    else:
                        self.dnsmasq_error = str(err)
                    raise RuntimeError(f"Could not apply Wi-Fi DNS settings: {err}") from err
            if candidate["lan_dns_rewrites"] != previous["lan_dns_rewrites"]:
                self._configure_lan_dns()
        self.on_change()
        return self.dns_state()

    def _apply_firewall(self):
        """Set the clients' firewall rules. When that fails, turns the Wi-Fi off
        (supervise() retries) and raises: no clients without their rules."""
        if not self.firewall:
            return
        try:
            self.firewall.apply(self.cfg, self.upstream,
                                self.store.internet_overrides(self.cfg.client_internet),
                                self.store.dns_rewrite_macs())
        except firewall.FirewallError as err:
            self.firewall_failed = True
            self.error = f"{err}; Wi-Fi is off until the rules can be set"
            log.error(self.error)
            if self.hostapd:
                self.hostapd.stop()
            raise
        if self.firewall_failed:
            self.firewall_failed = False
            self.error = None
            log.info("Firewall rules set again")

    def _check_upstream(self):
        """Follow the default route: the firewall rules name the interface."""
        if self.cfg.upstream_interface or not self.started_at or self.stopping.is_set():
            return
        try:
            upstream = netsetup.default_route_interface()
        except OSError as err:
            log.debug(f"Could not read the default route: {err}")
            return
        # Without a default route, keep the rules for the previous one
        if not upstream or upstream in (self.upstream, self.cfg.interface):
            return
        if self.cfg.mode == "bridge":
            raise RuntimeError(f"bridge mode: the upstream interface changed from {self.upstream} "
                               f"to {upstream}, restart the app")
        log.warning(f"Upstream interface is now {upstream} (was {self.upstream or 'none'}): "
                    "updating the firewall")
        with self.lock:
            self.upstream = upstream
            if self.lan_dns_proxy:
                self.lan_dns_proxy.stop()
                self.lan_dns_proxy = None
            self._lan_dns_retry_at = 0.0
            self._apply_firewall()

    # Running

    def _add_pool_routes(self):
        netsetup.add_pool_routes(self.cfg)
        self._pool_routes_added = True

    def supervise(self):
        """Restart a daemon that stopped. Raises when one keeps failing."""
        try:
            self._check_upstream()
            if self.firewall_failed and not self.stopping.is_set():
                with self.lock:
                    self._apply_firewall()
        except firewall.FirewallError:
            # Logged; the Wi-Fi stays off, try again next time
            return
        for proc in (self.dnsmasq, self.hostapd):
            if proc and not proc.running() and not self.stopping.is_set():
                quick = time.monotonic() - proc.started < 60
                proc.failures = proc.failures + 1 if quick else 1
                if proc.failures > 5:
                    raise RuntimeError(f"{proc.name} keeps stopping, giving up")
                log.warning(f"{proc.name} stopped (exit code {proc.proc.returncode}), restarting")
                time.sleep(min(30, 2 ** proc.failures))
                proc.start()
        if self.dns_proxy and not self.dns_proxy.running() and not self.stopping.is_set():
            log.warning("DNS proxy stopped, restarting")
            self.dns_proxy.stop()
            self.dns_proxy.start()
        if self.dns_proxy and not self.stopping.is_set() \
                and not (self.restricted_dns_proxy and self.restricted_dns_proxy.running()):
            self._stop_restricted_dns()
            self._start_restricted_dns()
        if self.lan_dns_proxy and not self.lan_dns_proxy.running() and not self.stopping.is_set():
            log.warning("LAN DNS listener stopped, restarting")
            self.lan_dns_proxy.stop()
            try:
                self.lan_dns_proxy.start()
            except OSError as err:
                self.lan_dns_proxy.stop()
                self.lan_dns_proxy = None
                self.lan_dns_error = str(err)
                self._lan_dns_retry_at = time.monotonic() + 30
                log.warning("Could not restart the LAN DNS listener: %s", err)
            else:
                self.lan_dns_error = None
                self._lan_dns_retry_at = 0.0
        if (self.cfg.lan_dns_rewrites and not self.lan_dns_proxy
                and not self.stopping.is_set() and time.monotonic() >= self._lan_dns_retry_at):
            self._configure_lan_dns()
        if self.cfg.mode == "bridge" and not self.stopping.is_set():
            # The routes are gone when hostapd restarts the interface
            self._add_pool_routes()

    def _event(self, event):
        kind, _, mac = event.partition(" ")
        if kind in ("AP-STA-CONNECTED", "AP-STA-DISCONNECTED"):
            mac = mac.split()[0].lower() if mac else ""
            name = self.store.get(mac)["name"] or self._leases.get(mac, {}).get("hostname") or mac
            log.info(f"{'Connected' if kind == 'AP-STA-CONNECTED' else 'Disconnected'}: {name}")
            self.poll()
            self.on_change()

    def poll(self):
        """Refresh the connected stations and the leases."""
        try:
            # Anyone in range can associate; only those with the password are authorized
            stations = {mac: sta for mac, sta in self.ctrl.stations().items()
                        if sta.get("authorized", True)}
        except OSError as err:
            log.debug(f"hostapd control: {err}")
            stations = {}
        try:
            with open(self.paths["leases"]) as f:
                leases = dnsmasq.parse_leases(f.read())
        except OSError:
            leases = {}
        with self.lock:
            self._stations, self._leases = stations, leases
            idle = self._check_silence()
            self.store.seen(self._connected(), leases)
        if idle >= self.PROBE_AFTER:
            probe([leases[mac]["ip"] for mac in stations if mac in leases])

    def _check_silence(self):
        """Notice an adapter that stopped receiving: hostapd keeps running then,
        and lists the devices as connected for minutes. Returns the seconds since
        the last sign of life; 0 if the driver doesn't report it."""
        idle = min(((sta.get("inactive_msec") or 0) / 1000
                    for sta in self._stations.values()), default=0)
        if self._stations and idle < self.SILENT_AFTER:
            self._heard, self.silent = set(self._stations), False
        elif self._stations and len(self._heard) > 1 and not self.silent:
            # A single device may just have been turned off
            self.silent = True
            log.warning("Nothing received from any device anymore: the Wi-Fi adapter %s has "
                        "probably failed. The host's log may show why.", self.cfg.interface)
        return idle

    def _connected(self):
        return {} if self.silent else self._stations

    def expected(self):
        """The MAC addresses of the devices connected now, or before the adapter failed."""
        return set(self._heard if self.silent else self._stations)

    def missing(self, macs):
        """The names of those of the devices that aren't connected."""
        with self.lock:
            return [self.store.get(mac)["name"] or self._leases.get(mac, {}).get("hostname")
                    or self.store.get(mac).get("hostname") or mac
                    for mac in sorted(set(macs) - set(self._connected()))]

    def clients(self):
        """The clients as of the last poll. Never waits for hostapd: while the
        lock is held for a longer change, returns the previous result."""
        if self.lock.acquire(timeout=0.2):
            try:
                self._clients = self.store.merged(self._connected(), self._leases)
            finally:
                self.lock.release()
        return self._clients

    def state(self):
        cfg = self.cfg
        clients = self.clients()
        return {
            "ap": {
                "ssid": cfg.ssid, "interface": cfg.interface, "band": cfg.band,
                "channel": cfg.channel, "country": cfg.country, "hidden": cfg.hide_ssid,
                "mode": cfg.mode, "address": str(cfg.address), "network": str(cfg.network),
                "gateway": str(cfg.gateway) if cfg.gateway else None,
                "dhcp_range": [str(cfg.dhcp_start), str(cfg.dhcp_end)],
                "client_internet": cfg.client_internet, "client_lan": cfg.client_lan,
                "client_isolation": cfg.client_isolation, "upstream": self.upstream,
                "client_limit": self.client_limit,
                "silent": self.silent,
                "adapter_missing": self.adapter_missing,
                "running": bool(self.hostapd and self.hostapd.running()),
                "started_at": self.started_at, "error": self.error,
            },
            "counts": {
                "online": sum(c["online"] for c in clients),
                "known": len(clients),
                "blocked": sum(c["blocked"] for c in clients),
            },
            "clients": clients,
            "now": time.time(),
        }

    # Actions from the UI

    def update_client(self, mac, changes):
        mac = normalize_mac(mac)
        with self.lock:
            old_ip = self._leases.get(mac, {}).get("ip")
            changed = self.store.update(mac, changes, self.cfg)
            if "blocked" in changed:
                self._write_deny_file()
            if {"name", "reserved_ip"} & set(changed):
                self._write_hosts_file()
                if self.dnsmasq:
                    self.dnsmasq.signal(signal.SIGHUP)
            if {"internet", "dns"} & set(changed):
                self._apply_firewall()
            # hostapd last: when it can't be reached, the rest is applied
            # anyway, and it reads the deny file when it starts
            client = self.store.get(mac)
            if "blocked" in changed:
                if client["blocked"]:
                    self.ctrl.deny(mac)
                    log.info(f"Blocked {mac}")
                else:
                    self.ctrl.allow(mac)
                    log.info(f"Unblocked {mac}")
            new_ip = client["reserved_ip"]
            if "reserved_ip" in changed and new_ip and new_ip != old_ip and mac in self._stations:
                # Reconnecting makes it ask for an address again, and get the new one
                log.info(f"Reconnecting {mac} to give it {new_ip}")
                self.ctrl.deauthenticate(mac)
        self.on_change()
        return changed

    def kick(self, mac):
        mac = normalize_mac(mac)
        log.info(f"Disconnecting {mac}")
        return self.ctrl.deauthenticate(mac)

    def forget(self, mac):
        mac = normalize_mac(mac)
        with self.lock:
            was = self.store.get(mac)
            self.store.forget(mac)
            if was["blocked"]:
                self._write_deny_file()
            self._write_hosts_file()
            if self.dnsmasq:
                self.dnsmasq.signal(signal.SIGHUP)
            if was["internet"] != "default" or was["dns"] == "rewrite":
                self._apply_firewall()
            if was["blocked"]:
                self.ctrl.allow(mac)
        self.on_change()

    def restore_clients(self, clients):
        """Replace the clients' settings with those of a backup, {mac: settings}."""
        with self.lock:
            old_blocked = set(self.store.blocked())
            self.store.restore(clients, self.cfg)
            new_blocked = set(self.store.blocked())
            self._write_deny_file()
            self._write_hosts_file()
            if self.dnsmasq:
                self.dnsmasq.signal(signal.SIGHUP)
            self._apply_firewall()
            try:
                for mac in new_blocked - old_blocked:
                    self.ctrl.deny(mac)
                for mac in old_blocked - new_blocked:
                    self.ctrl.allow(mac)
            except OSError:
                # While the access point is off, it reads the deny file when it starts
                if self.hostapd and self.hostapd.running():
                    raise
        self.on_change()
