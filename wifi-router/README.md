# Wi-Fi Router

Create a separate Wi-Fi network for your IoT devices using a Home Assistant
host and manage connected devices from its web UI.

## Before you start

- Home Assistant OS and a Wi-Fi adapter supported as an access point are needed.
  The adapter cannot simultaneously connect Home Assistant to another Wi-Fi
  network; use a separate adapter or another connection for Home Assistant.
- Stop any other access point app using that adapter.
- In the default router mode, the IoT network uses `192.168.50.0/24`. It must
  not overlap your existing LAN or another network on the host.

## Quick start

1. Add this repository in Home Assistant under **Settings → Apps → Install
   app → ⋮ → Repositories**:

   ```text
   https://github.com/XrobproX/HA-IoT-WiFi-Router
   ```

   Install **Wi-Fi Router** from the app store.
2. Start the app and open its web UI. On the **Router** page, select a detected
   Wi-Fi adapter and country, set the SSID and password, and choose **Apply and
   test**.
   New installations receive a random persistent Wi-Fi password if none is set.
3. Keep `mode: router` for a separate network. Choose a band supported by your
   adapter; the default is 2.4 GHz. The channel defaults to `auto`; optionally
   select your Zigbee channel to reduce overlap on 2.4 GHz.
4. If `192.168.50.0/24` overlaps an existing network, change the access point
   address and netmask on the **Router** page. Confirm the new settings after
   the access point starts. The app automatically restores the previous
   settings if they are not confirmed within two minutes.
5. Connect an IoT device to the new Wi-Fi and check that it appears in the
   device list. If no adapter is available, connect one and refresh the adapter
   list without restarting the app.

**Upgrading to 2.0.0:** Add-on options are no longer imported. Back up or
record your settings before updating; installations without web-managed router
or DNS settings will need to configure them again.

By default, the gateway and DNS address is `192.168.50.1`; addresses are
assigned from `192.168.50.100` to `192.168.50.200`. Internet and LAN access
from IoT devices are blocked by default. Allow internet globally with
`client_internet` or per device in the web UI; `client_lan` controls access to
the LAN. Devices can still reach Home Assistant and its apps.
IoT devices can reach each other by default; enable `client_isolation` to
isolate them. Reaching IoT devices from the LAN in router mode requires a
[static route](https://github.com/XrobproX/HA-IoT-WiFi-Router/blob/master/wifi-router/DOCS.md#router-default).

The web UI opens through Home Assistant, not by visiting the gateway address.
For optional Home Assistant entities, install the Mosquitto broker app.

## Extended documentation

See the [extended documentation](https://github.com/XrobproX/HA-IoT-WiFi-Router/blob/master/wifi-router/DOCS.md)
for router and bridge modes, channel selection, DNS rewrites, backups, access
control and troubleshooting. In Home Assistant, it is also available on the
app's **Documentation** tab.
