"""Wi-Fi Router: an access point for Home Assistant, with a web UI."""

import logging
import os
import signal
import sys
import threading

import config
import mqtt_ha
import router_settings
import web
from config import ConfigError
from router_manager import RouterManager

LOG_LEVELS = {"trace": logging.DEBUG, "debug": logging.DEBUG, "info": logging.INFO,
              "notice": logging.INFO, "warning": logging.WARNING, "error": logging.ERROR,
              "fatal": logging.CRITICAL}
log = logging.getLogger("wifi-router")
# The web UI shows the clients as last read from hostapd, it doesn't ask itself
POLL_SECONDS = 5


def main():
    logging.basicConfig(format="[%(asctime)s] %(levelname)s %(message)s", datefmt="%H:%M:%S",
                        level=logging.INFO)
    stopping = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stopping.set())
    signal.signal(signal.SIGINT, lambda *_: stopping.set())
    web_server = web.serve(None, os.environ.get("INGRESS_HOST", "172.30.32.1"),
                           int(os.environ.get("INGRESS_PORT", "8199")))

    try:
        data_dir = os.environ.get("DATA_DIR", "/data")
        settings_store = router_settings.RouterSettingsStore(
            os.path.join(data_dir, "router-settings.json"), {})
        cfg = config.parse(settings_store.get())
    except (ConfigError, OSError) as err:
        log.error(f"Invalid configuration: {err}")
        web.set_startup_error(web_server, str(err))
        while not stopping.wait(1):
            pass
        web_server.shutdown()
        return 0
    web.set_configured_interface(web_server, cfg.interface)
    logging.getLogger().setLevel(LOG_LEVELS.get(cfg.log_level, logging.INFO))

    changed = threading.Event()
    router = None

    entities = (mqtt_ha.HAEntities(cfg, os.environ.get("APP_VERSION", "dev"))
                if cfg.interface else None)
    try:
        router = RouterManager(cfg, settings_store, data_dir=data_dir, on_change=changed.set)
        web.set_router(web_server, router)
        router.start()
    except (ConfigError, RuntimeError, OSError, ValueError) as err:
        log.error(f"Could not start the access point: {err}")
        if router:
            router.error = str(err)
            router.stop()

    broker = mqtt_ha.supervisor_mqtt()
    if broker:
        if entities:
            entities.connect(broker)
    else:
        log.info("No MQTT broker in Home Assistant: no sensors (install the Mosquitto broker app)")

    try:
        while not stopping.is_set():
            if router:
                try:
                    router.poll()
                    router.supervise()
                except (OSError, RuntimeError) as err:
                    log.error("Router runtime error: %s", err)
                    router.error = str(err)
                    router.stop()
                if router.cfg.interface and (not entities or entities.cfg != router.cfg):
                    if entities:
                        entities.close()
                    entities = mqtt_ha.HAEntities(
                        router.cfg, os.environ.get("APP_VERSION", "dev"))
                    if broker:
                        entities.connect(broker)
                if entities:
                    try:
                        entities.publish(router.state())
                    except (OSError, RuntimeError) as err:
                        log.error("Could not publish router state: %s", err)
            changed.clear()
            # Every 30 s, or right away when a client connects or is changed
            for second in range(1, 31):
                if stopping.wait(1) or changed.is_set():
                    break
                if router and second % POLL_SECONDS == 0:
                    try:
                        router.poll()
                    except (OSError, RuntimeError) as err:
                        log.debug("Could not refresh the clients: %s", err)
    finally:
        log.info("Stopping the access point")
        if entities:
            entities.close()
        if router:
            router.stop()
        web_server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
