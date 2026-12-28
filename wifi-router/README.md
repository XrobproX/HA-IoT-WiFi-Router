# Wi-Fi Router

Create a separate Wi-Fi network for your IoT devices using a Home Assistant
host and manage connected devices from its web UI.

## Before you start

- Home Assistant OS and a Wi-Fi adapter supported as an access point are needed.
  The adapter cannot simultaneously connect Home Assistant to another Wi-Fi
  network; use a separate adapter or another connection for Home Assistant.
- Changing settings needs Home Assistant Supervisor 2026.11.0 or newer. With an
  older version, even administrators only see the device list.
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
2. Start the app and open its web UI. The setup assistant opens by itself: choose the
   Wi-Fi adapter, the name and password, and what the devices may reach, then select
   **Apply and test**. You can open it again on the **System** page.
   New installations receive a random persistent Wi-Fi password if none is set.
   The Wi-Fi country comes from Home Assistant's general settings; select it on the
   page if none is set there.
3. Keep router mode for a separate network. Choose a band supported by your
   adapter; the default is 2.4 GHz. The channel is selected automatically; optionally
   select your Zigbee channel to reduce overlap on 2.4 GHz.
4. If `192.168.50.0/24` overlaps an existing network, change the access point
   address and netmask on the **Network** page. Confirm the new settings after
   the access point starts. The app automatically restores the previous
   settings if they are not confirmed within two minutes.
5. Connect an IoT device to the new Wi-Fi and check that it appears in the
   device list. If no adapter is available, connect one and search again on
   the **Wi-Fi** page, without restarting the app.

The **System** page saves the devices, DNS and router settings in one backup file,
and lets you choose what to restore from it.

**Upgrading from a version before 2.1.0:** update the Supervisor to 2026.11.0 or
newer first (see above).

**Upgrading from a version before 2.0.0:** App options are no longer imported. Back up or
record your settings before updating; installations without web-managed router
or DNS settings will need to configure them again.

By default, the gateway and DNS address is `192.168.50.1`; addresses are
assigned from `192.168.50.100` to `192.168.50.200`. Internet and LAN access
from IoT devices are blocked by default. Allow them for all devices under
**Access** on the **Network** page; internet access can also be set per device.
Devices can still reach Home Assistant and its apps.
IoT devices can reach each other by default; turn on **Isolate Wi-Fi clients**
under **Access** to prevent it. Reaching IoT devices from the LAN in router mode requires a
[static route](https://github.com/XrobproX/HA-IoT-WiFi-Router/blob/master/wifi-router/DOCS.md#router-default).

The web UI opens through Home Assistant, not by visiting the gateway address.
For optional Home Assistant entities, install the Mosquitto broker app.

## Extended documentation

See the [extended documentation](https://github.com/XrobproX/HA-IoT-WiFi-Router/blob/master/wifi-router/DOCS.md)
for router and bridge modes, channel selection, DNS rewrites, backups, access
control and troubleshooting. In Home Assistant, it is also available on the
app's **Documentation** tab.
