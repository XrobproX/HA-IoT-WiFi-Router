"""The web UI, shown in Home Assistant through ingress, and its JSON API."""

import hashlib
import json
import logging
import mimetypes
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import access
import backup
import channel_scan
import countries
import netsetup
from router_manager import HostConnectionConfirmationRequired

log = logging.getLogger(__name__)

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
# Home Assistant's ingress proxy
INGRESS_CLIENT = "172.30.32.2"
CLIENT_PATH = re.compile(r"^/api/clients/([0-9a-fA-F:-]{17})(/kick)?$")
BODY_LIMIT = 64 * 1024
# With all the devices and their rules
BACKUP_BODY_LIMIT = 4 * 1024 * 1024
# What users who aren't administrators get of /api/state
VIEWER_AP_FIELDS = ("ssid", "running", "client_internet", "client_lan", "silent",
                    "adapter_missing")
VIEWER_HIDDEN_CLIENT_FIELDS = ("dns", "dns_rules")


def content_version(data):
    return hashlib.sha256(data).hexdigest()[:16]


def read_static(file):
    """A static file; in index.html, the addresses of the others get their version."""
    with open(file, "rb") as f:
        data = f.read()
    if os.path.basename(file) == "index.html":
        for name in ("style.css", "app.js"):
            version = content_version(read_static(os.path.join(STATIC_DIR, name)))
            data = data.replace(f'"{name}"'.encode(), f'"{name}?v={version}"'.encode())
    return data


def viewer_state(state):
    """The state without the router's settings: only the devices."""
    ap = state.get("ap", {})
    return {
        **{key: state[key] for key in ("counts", "now") if key in state},
        "ap": {key: ap[key] for key in VIEWER_AP_FIELDS if key in ap},
        "clients": [{key: value for key, value in client.items()
                     if key not in VIEWER_HIDDEN_CLIENT_FIELDS}
                    for client in state.get("clients", [])],
    }


class Handler(BaseHTTPRequestHandler):
    allowed_clients = (INGRESS_CLIENT,)
    server_version = "WiFiRouter"
    # Seconds without data after which a connection is closed
    timeout = 30

    @property
    def router(self):
        return self.server.router

    def log_message(self, fmt, *args):
        log.debug(f"web: {self.address_string()} {fmt % args}")

    def _allowed(self):
        if self.allowed_clients and self.client_address[0] not in self.allowed_clients:
            self._send(403, {"error": "only through Home Assistant"})
            return False
        return True

    def _admin_only(self):
        if self.server.check_access(self.headers)["admin"]:
            return True
        self._send(403, {"error": "only for Home Assistant administrators"})
        return False

    def _send(self, status, body, content_type="application/json", cache="no-store", etag=None):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        if etag:
            self.send_header("ETag", etag)
        self.end_headers()
        self.wfile.write(data)

    def _body(self, limit=BODY_LIMIT):
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 <= length <= limit:
            raise ValueError("invalid request size")
        data = json.loads(self.rfile.read(length) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        return data

    def do_GET(self):
        if not self._allowed():
            return
        url = urlsplit(self.path)
        path = url.path.rstrip("/") or "/"
        if path == "/api/access":
            return self._send(200, self.server.check_access(self.headers))
        if path == "/api/state":
            if not self.router:
                return self._send(503, {"error": self.server.startup_error
                                        or "router configuration is not available"})
            state = self.router.state()
            if not self.server.check_access(self.headers)["admin"]:
                state = viewer_state(state)
            return self._send(200, state)
        if (path == "/api" or path.startswith("/api/")) and not self._admin_only():
            return
        if path == "/api/countries":
            return self._send(200, {"countries": sorted(countries.COUNTRY_CODES)})
        if path == "/api/channels":
            query = parse_qs(url.query)
            interface = query.get("interface", [""])[0]
            country = query.get("country", [""])[0]
            if (not re.fullmatch(r"[A-Za-z0-9_.:-]{1,15}", interface)
                    or country not in countries.COUNTRY_CODES):
                return self._send(400, {"error": "Select an adapter and a valid country"})
            if interface not in netsetup.wifi_interfaces():
                return self._send(404, {"error": "Wi-Fi adapter is not available"})
            try:
                return self._send(200, {"channels": channel_scan.inspect_channels(interface, country)})
            except (OSError, RuntimeError) as err:
                return self._send(200, {"channels": {"2.4": [], "5": []}, "error": str(err)})
        if path == "/api/adapters":
            configured = (self.router.cfg.interface if self.router
                          else self.server.configured_interface)
            tested = (self.router.cfg.interface
                      if self.router and self.router.adapter_tested else "")
            usable = (self.router.cfg.interface
                      if self.router and self.router.hostapd
                      and self.router.hostapd.running() else "")
            return self._send(
                200, netsetup.wifi_adapter_statuses(configured, tested, usable))
        if path == "/api/uplinks":
            return self._send(200, netsetup.uplinks(
                self.router.cfg.interface if self.router else self.server.configured_interface))
        if path == "/api/settings":
            if not self.router:
                return self._send(503, {"error": self.server.startup_error
                                        or "router configuration is not available"})
            return self._send(200, self.router.settings_state())
        if path == "/api/dns":
            if not self.router:
                return self._send(503, {"error": "router configuration is not available"})
            return self._send(200, self.router.dns_state())
        if path == "/api/backup":
            if not self.router:
                return self._send(503, {"error": "router configuration is not available"})
            passphrase = parse_qs(url.query).get("passphrase", [""])[0] == "1"
            return self._send(200, self.router.create_backup(passphrase))
        if path == "/":
            path = "/index.html"
        name = os.path.normpath(path.lstrip("/"))
        file = os.path.join(STATIC_DIR, name)
        if name.startswith("..") or not os.path.isfile(file):
            return self._send(404, {"error": "not found"})
        self._send_static(file, parse_qs(url.query).get("v", [""])[0])

    def _send_static(self, file, version):
        """A file of the page, cacheable by the browser: for good when its
        address has the version of its content, else after asking whether it changed."""
        data = read_static(file)
        etag = f'"{content_version(data)}"'
        cache = ("private, max-age=31536000, immutable"
                 if version == content_version(data) else "no-cache")
        known = [tag.strip().removeprefix("W/")
                 for tag in self.headers.get("If-None-Match", "").split(",")]
        if etag in known:
            self.send_response(304)
            self.send_header("Cache-Control", cache)
            self.send_header("ETag", etag)
            self.end_headers()
            return
        content_type = mimetypes.guess_type(file)[0] or "application/octet-stream"
        self._send(200, data, content_type, cache, etag)

    def do_POST(self):
        if not self._allowed() or not self._admin_only():
            return
        path = self.path.split("?")[0].rstrip("/") or "/"
        if not self.router:
            return self._send(503, {"error": "router configuration is not available"})
        if path == "/api/settings/apply":
            try:
                return self._send(200, self.router.apply_settings(self._body()))
            except HostConnectionConfirmationRequired as err:
                return self._send(409, {
                    "error": str(err), "confirmation_required": "host_connection_risk",
                })
            except ValueError as err:
                return self._send(400, {"error": str(err)})
            except (OSError, RuntimeError) as err:
                return self._send(503, {"error": str(err)})
        if path in ("/api/settings/confirm", "/api/settings/rollback"):
            try:
                body = self._body()
                if set(body) != {"transaction_id"}:
                    raise ValueError("settings: expected transaction_id")
                if path.endswith("/confirm"):
                    result = self.router.confirm_settings(body["transaction_id"])
                else:
                    result = self.router.rollback_settings(body["transaction_id"])
                return self._send(200, result)
            except ValueError as err:
                return self._send(400, {"error": str(err)})
            except (OSError, RuntimeError) as err:
                return self._send(503, {"error": str(err)})
        if path == "/api/restart":
            try:
                return self._send(200, self.router.restart())
            except ValueError as err:
                return self._send(400, {"error": str(err)})
            except (OSError, RuntimeError) as err:
                return self._send(503, {"error": str(err)})
        if path == "/api/backup/inspect":
            try:
                return self._send(200, backup.describe(self._body(BACKUP_BODY_LIMIT)))
            except ValueError as err:
                return self._send(400, {"error": str(err)})
        if path == "/api/backup/restore":
            try:
                body = self._body(BACKUP_BODY_LIMIT)
                if set(body) != {"backup", "areas", "confirm_host_risk"}:
                    raise ValueError("backup: expected backup, areas and confirm_host_risk")
                return self._send(200, self.router.restore_backup(
                    body["backup"], body["areas"], body["confirm_host_risk"]))
            except HostConnectionConfirmationRequired as err:
                return self._send(409, {
                    "error": str(err), "confirmation_required": "host_connection_risk",
                })
            except ValueError as err:
                return self._send(400, {"error": str(err)})
            except (OSError, RuntimeError) as err:
                return self._send(503, {"error": str(err)})
        if path == "/api/dns/settings":
            try:
                result = self.router.update_dns_settings(self._body())
                return self._send(200, result)
            except ValueError as err:
                return self._send(400, {"error": str(err)})
            except (OSError, RuntimeError) as err:
                return self._send(503, {"error": str(err)})
        if path == "/api/dns/diagnose":
            try:
                return self._send(200, self.router.diagnose_dns())
            except (OSError, RuntimeError) as err:
                return self._send(503, {"error": str(err)})
        match = CLIENT_PATH.match(path)
        if not match:
            return self._send(404, {"error": "not found"})
        try:
            body = self._body()
            if match.group(2):
                ok = self.router.kick(match.group(1))
                return self._send(200 if ok else 409, {"ok": ok})
            changed = self.router.update_client(match.group(1), body)
            return self._send(200, {"changed": changed})
        except ValueError as err:
            return self._send(400, {"error": str(err)})
        except OSError as err:
            return self._send(503, {"error": f"access point not reachable: {err}"})
        except RuntimeError as err:
            return self._send(503, {"error": str(err)})

    def do_DELETE(self):
        if not self._allowed() or not self._admin_only():
            return
        if not self.router:
            return self._send(503, {"error": "router configuration is not available"})
        path = self.path.split("?")[0].rstrip("/") or "/"
        match = CLIENT_PATH.match(path)
        if not match or match.group(2):
            return self._send(404, {"error": "not found"})
        try:
            self.router.forget(match.group(1))
        except ValueError as err:
            return self._send(400, {"error": str(err)})
        except (OSError, RuntimeError) as err:
            return self._send(503, {"error": str(err)})
        return self._send(200, {"ok": True})


class Server(ThreadingHTTPServer):
    def verify_request(self, request, client_address):
        """Drop others than Home Assistant before they take a thread: the Wi-Fi
        clients can reach this port."""
        allowed = self.RequestHandlerClass.allowed_clients
        return not allowed or client_address[0] in allowed


def serve(router, host, port, allowed_clients=(INGRESS_CLIENT,), check_access=None):
    """Start the server in a thread; returns it.

    check_access(headers) returns {admin, verified}, by default from ingress."""
    handler = type("BoundHandler", (Handler,), {"allowed_clients": allowed_clients})
    server = Server((host, port), handler)
    server.router = router
    server.check_access = check_access or access.IngressAccess()
    server.configured_interface = ""
    server.startup_error = None
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log.info(f"Web UI on {host}:{port}")
    return server


def set_router(server, router):
    """Attach the initialized router after the web server is already available."""
    server.router = router
    server.startup_error = None
    if getattr(router, "cfg", None):
        server.configured_interface = router.cfg.interface


def set_configured_interface(server, interface):
    """Expose the saved interface even when its adapter is currently absent."""
    server.configured_interface = interface


def set_startup_error(server, message):
    server.startup_error = message
