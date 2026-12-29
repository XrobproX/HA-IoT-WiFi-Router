<div align="center">

<img src="wifi-router/icon.png" width="128" alt="">

# Home Assistant Wi-Fi Router

**A separate Wi-Fi for your smart home devices, right from Home Assistant.**

[![Tests](https://github.com/XrobproX/HA-IoT-WiFi-Router/actions/workflows/test.yaml/badge.svg?branch=master)](https://github.com/XrobproX/HA-IoT-WiFi-Router/actions/workflows/test.yaml)

[![Add repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FXrobproX%2FHA-IoT-WiFi-Router)

[Features](#features) · [Quick start](#quick-start) · [Documentation](wifi-router/DOCS.md) · [Changelog](wifi-router/CHANGELOG.md)

<img src="wifi-router/resources/screenshot.png" width="850" alt="The Devices page: connected devices with address, signal, traffic and internet access">

</div>

## Features

| Feature | What it does |
|---|---|
| 📶 **Wi-Fi of its own** | For your smart home devices, with the built-in Wi-Fi of the host or a USB adapter |
| 🔒 **Internet only if you allow it** | Internet and LAN access are blocked by default. Allow internet per device or for all |
| 📋 **All devices at a glance** | Name, address, signal and traffic. Block a device with one switch |
| 📌 **Fixed addresses** | Reserve an IP address for a device |
| 🌐 **DNS rewrites** | Send a domain to a local address, for one device or all |
| 🪄 **Setup assistant** | Leads through the first setup. New settings are undone if you don't confirm them |
| 🔌 **Watches the adapter** | Says when it fails or is unplugged, and starts again when it is back |
| 💾 **Backup** | All settings in one file. Choose what to restore |

<div align="center">

<table>
  <tr>
    <td align="center"><img src="wifi-router/resources/phone-devices.png" width="230" alt="Devices page on a phone"><br><b>Devices</b></td>
    <td align="center"><img src="wifi-router/resources/phone-wifi.png" width="230" alt="Wi-Fi page on a phone"><br><b>Wi-Fi</b></td>
    <td align="center"><img src="wifi-router/resources/phone-assistant.png" width="230" alt="Setup assistant on a phone"><br><b>Setup assistant</b></td>
  </tr>
</table>

</div>

## Before you start

- **Home Assistant OS**, with **Supervisor 2026.11.0 or newer**. With an older version,
  even administrators only see the device list.
- **A Wi-Fi adapter that supports access point mode.** It can't connect Home Assistant
  to another Wi-Fi network at the same time: use a cable or another adapter for that.
- **No other access point app** that uses the same adapter.

## Quick start

1. **Add the repository.** Use the button above, or add this URL under **Settings → Apps → Install app → ⋮ →
   Repositories**:

   ```text
   https://github.com/XrobproX/HA-IoT-WiFi-Router
   ```

2. **Install Wi-Fi Router** from the app store, start it and open its web UI.
3. **Follow the setup assistant.** Choose the adapter, the Wi-Fi name and password, the
   network mode and what the devices may reach, then select **Apply and test**.
4. **Keep the settings** within two minutes. Otherwise, the previous ones come back.
5. **Connect a device** to the new Wi-Fi. It appears in the device list.

You can open the assistant again at any time on the **System** page.

## Good to know

| Setting | Default |
|---|---|
| **Network** | `192.168.50.0/24`, separate from your LAN (router mode) |
| **Gateway and DNS** | `192.168.50.1` |
| **Device addresses** | `192.168.50.100` to `192.168.50.200` |
| **Wi-Fi** | 2.4 GHz, automatic channel, random password |
| **Country** | From Home Assistant's general settings |
| **Internet and LAN access** | Blocked. Home Assistant and its apps can be reached |

- **The network overlaps yours?** Set another access point address on the **Network** page.
- **Devices shouldn't reach each other?** Turn on **Isolate Wi-Fi clients** under
  **Access** on the **Network** page.
- **Reach the devices from your LAN?** In router mode, that needs a
  [static route](wifi-router/DOCS.md#router-default).
- **Zigbee nearby?** Select its channel on the **Wi-Fi** page to reduce overlap on 2.4 GHz.
- **Sensors in Home Assistant?** Install the Mosquitto broker app.
- **The web UI** opens through Home Assistant, not at the gateway address.

## Upgrading

- **From a version before 2.1.0:** update the Supervisor to 2026.11.0 or newer first.
- **From a version before 2.0.0:** the app options are no longer imported. Record your
  settings before updating, and set up the router and DNS again.

## Documentation

The [extended documentation](wifi-router/DOCS.md) explains the network modes, DNS
rewrites, backups and troubleshooting. You also find it on the app's **Documentation**
tab in Home Assistant.

## License

[MIT](LICENSE)
