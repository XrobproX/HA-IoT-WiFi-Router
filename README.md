# Home Assistant Wi-Fi Router

A Home Assistant OS add-on that creates a Wi-Fi access point for IoT devices.

[![Add repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FXrobproX%2FHA-IoT-WiFi-Router)

## Quick start

**Requirements:** Home Assistant OS and a Wi-Fi adapter that supports access
point mode. The adapter cannot connect Home Assistant to another Wi-Fi network
at the same time; use another connection for Home Assistant. Stop any other
access point app using the adapter.

1. Use the badge above to add the repository, or add this URL under
   **Settings → Apps → Install app → ⋮ → Repositories**:

   ```text
   https://github.com/XrobproX/HA-IoT-WiFi-Router
   ```

   Install **Wi-Fi Router** from the app store.
2. Start the app and open its web UI. On the **Router** page, select a detected
   Wi-Fi adapter and country, set the SSID and password, and choose **Apply and
   test**.
   New installations receive a random persistent Wi-Fi password if none is set.
3. Keep router mode for a separate network. Select a band supported by the
   adapter; 2.4 GHz and automatic channel selection are the defaults. Optionally
   select your Zigbee channel to reduce overlap on 2.4 GHz.
4. The default IoT network is `192.168.50.0/24`. If it overlaps your LAN or
   another host network, set an unused access point address and netmask on the
   **Router** page. Confirm the configuration after the access point starts;
   otherwise the app automatically rolls back after two minutes.
5. Connect an IoT device to the new Wi-Fi and check that it appears in the
   device list. If no adapter is available, connect one and refresh the list
   without restarting the app.

**Upgrading to 2.0.0:** Add-on options are no longer imported. Back up or
record your settings before updating; installations without web-managed router
or DNS settings will need to configure them again.

By default, the gateway and DNS address is `192.168.50.1`, and device addresses
are assigned from `192.168.50.100` to `192.168.50.200`. Internet and LAN access
from IoT devices are blocked by default. Allow internet globally with
`client_internet` or per device in the web UI; `client_lan` controls access to
the LAN. Devices can still reach Home Assistant and its apps.

IoT devices can reach each other by default; enable `client_isolation` to
isolate them. Reaching devices from the LAN in router mode requires a
[static route](wifi-router/DOCS.md#router-default). The web UI opens through
Home Assistant, not by visiting the gateway address. For optional Home Assistant
entities, install the Mosquitto broker app.

For networking modes, DNS rewrite and troubleshooting, see the
[extended documentation](wifi-router/DOCS.md). It is also available on the
app's **Documentation** tab in Home Assistant.

## License

[MIT](LICENSE)
