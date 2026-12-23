# Wi-Fi Router

A Wi-Fi access point for your IoT devices, run by Home Assistant on its own Wi-Fi
adapter (the onboard one of a Raspberry Pi, or a USB dongle). Devices get their
addresses from it, and a page in Home Assistant lists them, with router-like
controls for each.

It replaces the Hassio Hotspot and Linux Router apps, which this repository no
longer has: see [moving from them](#moving-from-hassio-hotspot-or-linux-router).

![The app's page](resources/screenshot.png)

## Features

- An access point (WPA2) on 2.4 or 5 GHz, with DHCP and DNS for the devices.
- **Two modes**: _router_, where the devices get a network of their own behind
  Home Assistant, and _bridge_, where they join your LAN, with no double NAT.
- **Internet and LAN access**, off by default: IoT devices can't phone home.
  Allow or block it for all devices, and override internet access per device.
  Your LAN can always reach the devices, e.g. to open their web page.
- Home Assistant and its apps (the MQTT broker, ESPHome...) are always reachable
  from the Wi-Fi devices, whatever the settings.
- **A page listing the devices**: connected and known ones, their address,
  signal, connection time and traffic. From there:
  - rename a device: its name also becomes its DNS name, e.g. `kitchen-lamp.lan`;
  - reserve its address;
  - set its internet access;
  - disconnect it, block it from connecting, or forget it.
- **Home Assistant entities** through MQTT: the number of connected devices, the
  access point's state, and optionally a device tracker for each device.
- **Per-device DNS rewrite**: selected devices can map domains to IPv4 addresses
  while other devices keep the normal DNS behavior.

## Installation

1. Add this repository to Home Assistant (see the [main page](../README.md#installation)),
   and install the **Wi-Fi Router** app.
2. In the app's **Configuration** tab, set the network name (`ssid`) and its
   `passphrase`, and check `interface`: if it's wrong, the log lists the
   Wi-Fi adapters found.
3. Start the app, and open its page with **Open web UI**, or turn on **Show in
   sidebar** to have it there.

For the entities, install the Mosquitto broker app: the Wi-Fi Router finds it by
itself.

Only one app can use a Wi-Fi adapter: stop any other access point app (Hassio
Hotspot, Linux Router, ...) first. A Wi-Fi adapter used for the access point can't
connect Home Assistant to another Wi-Fi network at the same time.

## Modes

### Router (default)

The devices get a network of their own, `192.168.50.x` by default, with Home
Assistant (`192.168.50.1`) as their gateway and DNS server. What they reach beyond
Home Assistant goes through NAT, with Home Assistant's address, as far as
`client_internet` and `client_lan` allow it.

The network must differ from your LAN's, e.g. `192.168.50.1` when your LAN is
`192.168.1.x`: the app refuses to start on a network that overlaps one of Home
Assistant's.

Your LAN can reach the devices, e.g. to open a device's web page from your
computer, once your router knows where their network is: add a static route on
your router to the devices' network (e.g. `192.168.50.0/24`) through Home
Assistant's LAN address (e.g. `192.168.1.10`).

### Bridge

The devices join your LAN: they get LAN addresses, with your router as their
gateway and DNS server, and the LAN reaches them, with no double NAT. Set:

```yaml
mode: bridge
dhcp_start: 192.168.1.230
dhcp_end: 192.168.1.250
client_lan: true
client_internet: true
```

`dhcp_start` and `dhcp_end` are the addresses the app gives to the Wi-Fi devices.
**Your router must not use them**: take them outside its DHCP range, and away from
devices with fixed addresses.

Home Assistant answers the LAN for those addresses and forwards the traffic: this
is "proxy ARP", which leaves Home Assistant's own network setup as it is. Some
consequences:

- On the LAN, the Wi-Fi devices show with Home Assistant's MAC address.
- Broadcasts and multicast, e.g. mDNS discovery, don't cross between the Wi-Fi
  and the LAN. Home Assistant receives them from both.
- The `address`, `netmask` and `dns_servers` options are ignored, and so are DNS
  names like `kitchen-lamp.lan`: your router does DNS.

`client_internet` and `client_lan` work as in router mode.

## Access control

| Setting | What it does |
| --- | --- |
| `client_internet` | The devices may reach the internet. Each device can be allowed or blocked on the page. |
| `client_lan` | The devices may reach the LAN. The LAN can always reach the devices. |
| `client_isolation` | The devices can't reach each other on the Wi-Fi. |
| Block (on the page) | The device is disconnected, and can't connect again until unblocked. |

The app's firewall rules only handle traffic between the Wi-Fi and the LAN or the
internet, in chains of their own (`WIFI-ROUTER`), and are removed when the app stops.

## Home Assistant entities

With MQTT, a **Wi-Fi _\<ssid\>_** device with:

- **Connected clients**: the number of connected devices, with their names in the
  `clients` attribute;
- **Access point**: on while the access point runs;
- with `device_trackers` on, a device tracker for each device that has connected:
  _home_ while it is connected, with its IP and MAC address as attributes.

## Options

Each option is described in the Configuration tab. Some details:

- `channel_24` and `channel_5`: choose `auto` or a fixed channel for each band.
  Only the setting for the selected band is used. In automatic mode the app
  scans when it starts and logs the detected channels and its choice.
  It considers channels 1, 6 and 11 on 2.4 GHz and supported non-DFS channels on
  5 GHz, excluding channels the adapter or regulatory domain disallows.
  **Breaking change in 1.2.1:** the old `channel` setting is replaced by these
  two settings and existing installations use `auto` after updating. Reselect
  any desired fixed channel. Supervisor may warn about the old option until the
  app configuration is saved. Select a channel supported by your adapter and
  permitted in your country.
- `zigbee_channel`: select your Zigbee channel 11–26 or `none` (the default).
  In automatic 2.4 GHz mode,
  the app prefers Wi-Fi channels that do not overlap it. This is a preference,
  not a measurement: Wi-Fi scans do not detect Zigbee networks and the app does
  not change your Zigbee channel. Select `none` if unknown or not in use. It
  has no effect on 5 GHz or fixed Wi-Fi channels.
- Automatic selection requires an adapter and driver that support scanning.
  If the scan or channel detection fails, the app logs the error and tries
  channel 6 on 2.4 GHz or 36 on 5 GHz. This fallback does not account for
  nearby Wi-Fi or the Zigbee channel, and the access point cannot start if the
  adapter or regulatory domain disallows it. Choose a fixed supported channel
  if necessary. A successful scan does not detect every source of interference,
  so the selected channel is not guaranteed to be the best. Channels are not
  changed while the app is running.
- `country_select`: choose your location, e.g. `DE (Deutschland)` for Germany.
  The dropdown names are in German; the app passes only the two-letter code to
  Linux and hostapd. The adapter and Linux must support it. `none` leaves the
  existing regulatory setting unchanged. **Breaking change in 1.2.1:** the old
  `country` option is replaced and must be selected again after updating.
  Supervisor may warn about the old option until the app configuration is saved.
- `dhcp_start` and `dhcp_end`: in router mode, by default `.100` to `.200` of a
  `/24` network.
- `upstream_interface`: the interface towards the LAN and the internet, by default
  the one with the default route.
- `hostapd_options` and `dnsmasq_options`: extra configuration lines, which
  override the app's, e.g. `ht_capab=[HT40+]` for hostapd.

## Moving from Hassio Hotspot or Linux Router

The old apps keep running where they are installed, but get no more updates.
Note their options, uninstall the old app, then set the Wi-Fi Router's options:

| Hassio Hotspot | Linux Router | Wi-Fi Router |
| --- | --- | --- |
| `ssid` | `ssid` | `ssid` |
| `wpa_passphrase` | `passphrase` | `passphrase` |
| `channel` | `channel` | `channel_24` or `channel_5` |
| `interface` | `interface` | `interface` |
| `address`, `netmask` | `address` | `address`, `netmask` |
| `internet_interface` | | `upstream_interface` |
| `allow_internet` | `allow_internet` | `client_internet` |
| | `allow_lan` | `client_lan` |
| `hide_ssid` | `hide_ssid` | `hide_ssid` |
| `dhcp_start`, `dhcp_end` | | `dhcp_start`, `dhcp_end` |
| `dhcp_dns` | | `dns_servers` |
| `lease_time` (seconds) | | `lease_hours` |
| `static_leases` | | Reserve the address on the page |

With the same name, passphrase and addresses, the devices reconnect by
themselves. Once they have, reserve the addresses your static leases gave.

## Troubleshooting

- **`Could not connect to kernel driver`**: something else uses the Wi-Fi
  adapter, usually another access point app. Stop it, and restart this one.
- **The devices can't reach the internet**: turn on `client_internet`, or allow
  it for the device on the page.
- **A device's web page doesn't open from the LAN**: in router mode, add the
  route to the devices' network on your router (see [Router](#router-default)).
- **No signal strength**: some adapters, like the onboard Wi-Fi of Raspberry Pis,
  don't measure it in access point mode.
- **Devices drop or fail to connect**: the onboard Wi-Fi of Raspberry Pis handles
  few devices well. A USB adapter that supports access point mode is more reliable.
  `log_level: debug` shows more of what hostapd does.

## DNS rewrite

In the app's web UI, select **Edit device** for a client. Under **DNS**, choose
**DNS Rewrite**, then add one or more rules:

```text
api.example.com -> 192.168.50.10
```

Use **Add rule** to add a rule and the delete button to remove it. Select **Save**
to apply the settings. Choose **Default DNS** to return that device to normal DNS.

The same edit dialog also contains the device's Internet setting, a block switch,
and a Disconnect action. Settings are grouped under General, Network and Connection.

Each device's DNS mode and rules are stored by MAC address in
`/data/clients.json` and survive app restarts. A small local DNS proxy redirects
only the selected device's DNS requests to itself; unmatched requests are forwarded
to the existing dnsmasq service. No separate DNS server is installed.

DNS rewriting applies in router mode, where dnsmasq serves DNS to Wi-Fi clients.
Bridge mode keeps its existing behavior: dnsmasq does not provide DNS on the LAN.

Run the local tests with:

```bash
cd wifi-router
python3 -m unittest discover tests -v
```

Build the add-on image locally from the repository root:

```bash
docker build -t local/wifi-router wifi-router
```

## Local web UI simulation

To preview and interact with the web UI without a Wi-Fi adapter or Home Assistant:

```bash
cd wifi-router
python3 source/simulate.py
```

Open <http://127.0.0.1:8199>. The simulator includes connected, offline and blocked
devices; renaming, reserving addresses, blocking, disconnecting and forgetting devices
all work in memory and reset when the simulator stops. Use `--host` or `--port` to
change the address.

The web UI is available in English and German. Use the language selector in the
header; the selection is saved in the browser.

The device overview shows the effective Internet state next to the IP address.
The label remains neutral; only the status badge is colored green or red.

## Device configuration backup

In the device overview, open the **gear** in the upper-right corner. Use
**Download backup** to save the complete configured device list as a JSON file.
Use **Restore backup** to select a backup file; the current device configuration
is replaced only after the file has been validated.

The backup contains the device settings, including names, reserved addresses,
Internet settings, blocking state and DNS rewrite rules. It does not contain
live connection data or traffic statistics. Backups are stored locally by the
user and survive add-on restarts.
