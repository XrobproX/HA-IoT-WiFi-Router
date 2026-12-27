"""Who may do what in the web UI: Home Assistant administrators everything,
other users only see the devices.

The Supervisor passes the groups of the Home Assistant user with each ingress
request. Older Supervisors don't, and let a user send that header themselves:
there, nobody is taken for an administrator."""

import logging
import re
import threading
import time

import mqtt_ha

log = logging.getLogger(__name__)

GROUPS_HEADER = "X-Remote-User-Groups"
ADMIN_GROUP = "system-admin"
MIN_SUPERVISOR = (2026, 11, 0)
RETRY_SECONDS = 30


def parse_version(text):
    match = re.match(r"(\d+)\.(\d+)(?:\.(\d+))?", str(text or ""))
    return tuple(int(part or 0) for part in match.groups()) if match else None


class IngressAccess:
    def __init__(self, supervisor_get=mqtt_ha.supervisor_get, clock=time.monotonic):
        self._get = supervisor_get
        self._clock = clock
        self._lock = threading.Lock()
        self._trusted = False
        self._retry_at = None

    def trusted(self):
        """Whether this Supervisor is known to set the groups header itself."""
        with self._lock:
            if self._trusted or (self._retry_at is not None and self._clock() < self._retry_at):
                return self._trusted
            try:
                version = (self._get("/info").get("data") or {}).get("supervisor")
            except (OSError, ValueError, AttributeError) as err:
                log.warning("Could not read the Supervisor version: %s", err)
                version = None
            parsed = parse_version(version)
            self._trusted = parsed is not None and parsed >= MIN_SUPERVISOR
            if not self._trusted:
                self._retry_at = self._clock() + RETRY_SECONDS
                log.warning("Supervisor version %s: administrators can't be recognized, "
                            "the web UI only shows the devices (needs %s or newer)",
                            version or "unknown", ".".join(map(str, MIN_SUPERVISOR)))
            return self._trusted

    def __call__(self, headers):
        """{admin, verified} for a request's headers."""
        if not self.trusted():
            return {"admin": False, "verified": False}
        # More than one: someone else than the Supervisor added a header
        values = headers.get_all(GROUPS_HEADER) or []
        groups = [group.strip() for group in values[0].split(",")] if len(values) == 1 else []
        return {"admin": ADMIN_GROUP in groups, "verified": True}
