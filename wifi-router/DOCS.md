# Wi-Fi Router: extended documentation

A Wi-Fi access point for your IoT devices, run by Home Assistant on its own Wi-Fi
adapter (the onboard one of a Raspberry Pi, or a USB dongle). Devices get their
addresses from it, and a page in Home Assistant lists them, with router-like
controls for each.

![The app's page](https://raw.githubusercontent.com/XrobproX/HA-IoT-WiFi-Router/master/wifi-router/resources/screenshot.png)

## Features

- An access point (WPA2) on 2.4 or 5 GHz, with DHCP and DNS for the devices.
- **Two modes**: _router_, where the devices get a network of their own behind
  Home Assistant, and _bridge_, where they join your LAN, with no double NAT.
- **Internet and LAN access**, off by default, so that IoT devices can't phone home,
  [not through DNS either](#devices-without-internet).
  Allow or block it for all devices, and override internet access per device.
  Your LAN can always reach the devices, e.g. to open their web page.
- Home Assistant and its apps (the MQTT broker, ESPHome...) are always reachable
  from the Wi-Fi devices, whatever the settings.
- **A page listing the devices**: connected and known ones, their address,
  signal, connection time and traffic. From there:
  - rename a device: its name also becomes its DNS name, e.g. `kitchen-lamp.lan`;
  - reserve its address;
  - set its internet access;
  - disconnect it, block it from connecting, or delete it while offline.
- **Home Assistant entities** through MQTT: the number of connected devices, the
  access point's state, and optionally a device tracker for each device.
- **Per-device DNS rewrite**: selected devices can map domains to IPv4 addresses
  while other devices keep the normal DNS behavior.
- **[Backup](#backup)**: save the devices, DNS and router settings in one file, and
  choose what to restore from it.
- **[Test the location](#test-the-location)**: check how well the adapter receives the
  devices, and compare places or antennas.
- **English and German web interface**: the page follows the language of
  the Home Assistant user, German or else English.

## Installation

For the first setup, see the [Quick start](https://github.com/XrobproX/HA-IoT-WiFi-Router/blob/master/wifi-router/README.md#quick-start).

1. Add this repository to Home Assistant (see the [main page](https://github.com/XrobproX/HA-IoT-WiFi-Router#quick-start)),
   and install the **Wi-Fi Router** app.
2. Open the app's web UI. The setup assistant opens by itself: choose the adapter, the
   Wi-Fi name and password, the [network mode](#modes) and what the devices may reach,
   then select **Apply and test**. Keep the settings only after the access point starts successfully.

   The assistant opens until settings are saved for the first time, and at any time
   with **Start** on the **System** page. It changes nothing before **Apply and test**,
   so you can also just go through it. If Home Assistant is in the network of the
   default address `192.168.50.1`, it suggests another one.
3. The web UI is started independently from the access point. If no adapter is
   available, connect one, search again with the button next to the adapter, and
   select it, without restarting the app.

Changing settings needs Supervisor 2026.11.0 or newer (see [Users](#users)).

For the entities, install the Mosquitto broker app: the Wi-Fi Router finds it by
itself.

Only one app can use a Wi-Fi adapter: stop any other access point app first.
A Wi-Fi adapter used for the access point can't connect Home Assistant to
another Wi-Fi network at the same time.

Adapter detection and AP-mode inspection do not change host networking. AP
support reported by a driver is not a guarantee of successful operation. The
app warns when an adapter has a host route or address; explicitly confirming
such a selection can interrupt Home Assistant's network connectivity. USB
devices still need to be detected and supported by Home Assistant OS; the app
does not enable blanket USB access.

Router settings are stored in `/data/router-settings.json`. A new installation
receives a random installation-specific Wi-Fi password if none is configured.
Changes are first applied temporarily and require confirmation within two
minutes. If the app restarts before confirmation, the last saved settings are
loaded again.

## Modes

### Router (default)

The devices get a network of their own, `192.168.50.x` by default, with Home
Assistant (`192.168.50.1`) as their gateway and DNS server. What they reach beyond
Home Assistant goes through NAT, with Home Assistant's address, as far as
the [access settings](#access-control) allow it.

The network must differ from your LAN's, e.g. `192.168.50.1` when your LAN is
`192.168.1.x`: the app refuses to start on a network that overlaps one of Home
Assistant's.

Your LAN can reach the devices, e.g. to open a device's web page from your
computer, once your router knows where their network is: add a static route on
your router to the devices' network (e.g. `192.168.50.0/24`) through Home
Assistant's LAN address (e.g. `192.168.1.10`).

### Bridge

The devices join your LAN: they get LAN addresses, with your router as their
gateway and DNS server, and the LAN reaches them, with no double NAT. On the
**Network** page, select the network mode **Bridge**, allow internet and home network
access, and set **DHCP start** and **DHCP end**, e.g. `192.168.1.230` and
`192.168.1.250`: the addresses the app gives to the Wi-Fi devices.
**Your router must not use them**: take them outside its DHCP range, and away from
devices with fixed addresses.

Home Assistant answers the LAN for those addresses and forwards the traffic: this
is "proxy ARP", which leaves Home Assistant's own network setup as it is. Some
consequences:

- On the LAN, the Wi-Fi devices show with Home Assistant's MAC address.
- Broadcasts and multicast, e.g. mDNS discovery, don't cross between the Wi-Fi
  and the LAN. Home Assistant receives them from both.
- The access point address and netmask are not used, and DNS names like
  `kitchen-lamp.lan` don't work: your router does DNS, or the servers set on the
  **Network** page.
- The Wi-Fi devices get no IPv6.

The access settings work as in router mode.

## Access control

The first three are under **Access** on the **Network** page, for all devices:

| Setting | What it does |
| --- | --- |
| **Allow internet access** | The devices may reach the internet. A device follows this setting unless you choose **Always allow** or **Always block** for it. |
| **Allow access to the home network** | The devices may reach the LAN. The LAN can always reach the devices. |
| **Isolate Wi-Fi clients** | The devices can't reach each other, neither on the Wi-Fi nor through Home Assistant. |
| **Block this device** (when editing a device) | The device is disconnected, and can't connect again until unblocked. |

The app's firewall rules only handle traffic between the Wi-Fi and the LAN or the
internet, in chains of their own (`WIFI-ROUTER`), and are removed when the app stops.

Blocking also applies to the connections a device already has open. If a firewall
rule can't be set, the Wi-Fi is turned off, and the app tries again every 30 seconds.
In bridge mode, the access point stops when the default route moves to another
interface: restart the app then.

### Users

Home Assistant administrators can use the whole page. Other users only see the
devices, without actions or settings. The app recognizes administrators by what
the Supervisor tells it, from Supervisor 2026.11.0 on. With an older or unknown
version, everyone only sees the devices, and the page says so: update the
Supervisor to change settings.

### Deleting a device

To delete a device, disconnect it and select **All** in the device overview.
Use its delete button and confirm. Its settings and any block are removed, and
it reappears if it connects again. To prevent an old DHCP lease from bringing it
back before then, the app retains its MAC address as a deletion marker until it
reconnects.

## Home Assistant entities

With MQTT, a **Wi-Fi _\<ssid\>_** device with:

- **Connected clients**: the number of connected devices, with their names in the
  `clients` attribute;
- **Access point**: on while the access point runs;
- with **Publish device trackers to Home Assistant** on, under **Expert options** on
  the **Wi-Fi** page, a device tracker for each device that has connected:
  _home_ while it is connected, with its IP and MAC address as attributes.

## Settings and migration

Settings are managed on two pages: the radio on **Wi-Fi**; access, addresses and
DNS on **Network**. DNS settings are stored in `/data/dns-settings.json`; device
records and per-device rewrites in `/data/clients.json`.

**Breaking change in 2.0.0:** The app configuration options have been
removed and are no longer imported. Installations with web-managed router and
DNS settings keep their existing files. If either settings file is missing,
its settings must be configured again; legacy app values are not restored.
Before updating, back up or note your router and DNS settings. Device records
in `/data/clients.json` are not modified by this change.

The Supervisor filters removed options from `/data/options.json` and may log
warnings about old options still stored internally. Version 2.0.0 is marked as
breaking to prevent automatic updates across it; manual updates can still skip
versions and will not import the old options.

- **Wi-Fi**: adapter, SSID, password, band, channel and, if Home Assistant has none
  set, country; under **Expert options** the Zigbee channel, device trackers, extra
  `hostapd` lines and the log level.
- **Network**: internet, LAN and client-isolation policies; router/bridge mode,
  address and DHCP range, with the lease duration, the connection to the home
  network and extra `dnsmasq` lines under **Expert options**; DNS servers, LAN DNS
  rewrites and DNS diagnostics.

Addresses are checked while editing, with the reason below the field. When the
network changes, the page names the devices whose reserved address no longer fits.

**Apply and test** applies the card it is in: entries in other cards stay, and
aren't applied with it. The Wi-Fi restarts, and a message on every page asks to
keep the new settings before the timer expires. The DNS cards have their own
**Save** button and take effect at once.

Extra `hostapd` and `dnsmasq` lines retain their order and are appended after the
generated options, so that they can override them.

If no adapter is selected or detected, the web UI remains available and the
access point stays stopped until a valid adapter is selected and a confirmed
start succeeds. A detected adapter whose AP mode cannot be checked is shown as
**Unclear**, not as suitable. **Limited** means that the driver is known to fail as an
access point with the current version of the system: this affects Realtek USB adapters
such as the RTL8812BU before Linux 6.18.64. They can still be selected. Successful operation is reported only after a
confirmed hostapd start; the UI does not claim that every client can connect. While
the new settings await confirmation, it shows how many of the devices connected
before are back, and which are missing.

Setting details, by their names in the settings file:

- `dhcp_start`, `dhcp_end`, `lease_hours`, `upstream_interface`,
  `device_trackers`, `hostapd_options`, `dnsmasq_options` and `log_level` are
  managed on the Wi-Fi and Network pages. Defaults remain a 24-hour lease, the
  default-route interface, disabled trackers, no extra lines and `info` logs.
- `channel_24` and `channel_5`: choose `auto` or a fixed channel for each band.
  Only the setting for the selected band is used. In automatic mode the app
  scans when it starts and logs the detected channels and its choice.
  The web UI lists fixed channels only when the country matches the
  currently effective regulatory domain and the adapter reports the channel
  usable for an access point. DFS, disabled and no-IR channels are omitted.
  If the domain cannot be checked or does not yet match, apply `auto` first
  and reopen the Wi-Fi page to refresh the list. A saved unavailable channel
  is retained but must be replaced with `auto` or a verified channel to apply.
  It considers channels 1, 6 and 11 on 2.4 GHz and supported non-DFS channels on
  5 GHz, excluding channels the adapter or regulatory domain disallows.
  **Breaking change in 1.2.1:** the old `channel` setting is replaced by these
  two settings. Select a channel supported by your adapter and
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
- `country_select`: the country the adapter operates in, which decides on the allowed
  channels. The page takes it from Home Assistant's general settings (**Settings →
  System → General**) when you apply the Wi-Fi page, and only asks for it when none is
  set there. If it differs from the saved one, the page says so before. Without a
  country, the access point doesn't start. The app passes only the ISO alpha-2 code to
  Linux and hostapd; the adapter and Linux must support it.
- `dhcp_start` and `dhcp_end`: in router mode, by default `.100` to `.200` of a
  `/24` network. The page shows this range, and it follows `address` until you
  change it.
- `dns_servers` and `lan_dns_rewrites`: managed separately, further down on the
  **Network** page.
- `upstream_interface` (**Connection to the home network**): the host's interface
  towards the LAN and the internet. **Automatic** uses the one with the default route;
  only choose another one if the host has several connections and the wrong one is used.
- `hostapd_options` and `dnsmasq_options`: extra configuration lines, which
  override the app's, e.g. `ht_capab=[HT40+]` for hostapd.

## Backup

On the **System** page, **Download** saves one JSON file with:

- the devices: names, reserved addresses, internet settings, blocks and DNS rules;
- the LAN DNS rewrites;
- the DNS servers for the Wi-Fi devices and the target of the diagnostics;
- the router settings of the **Wi-Fi** and **Network** pages.

The Wi-Fi password is only included if you select it. It is readable in the file
then: keep the file in a safe place. Live connection data and traffic aren't included.

**Restore** shows what a file contains, and lets you choose what to replace.
Everything else stays as it is, and nothing changes if a chosen part is invalid.

- The router settings aren't selected at first, since restoring them restarts the
  Wi-Fi. As for any change, you then have two minutes to keep them. Devices and DNS
  chosen with them follow once you do; otherwise nothing is restored.
- Without a password in the file, the current one stays.
- An adapter that isn't available is replaced by the current or only one, and a fixed
  channel that can't be used by automatic selection. The page says so.
- Reserved addresses must fit the network: to move to another one, restore the
  router settings together with the devices.

The separate backup files of the devices and of the DNS settings from before 2.2.0
can be restored too.

## Test the location

The list of devices rates each signal: **Good** from -65 dBm, **Fair** from -75 dBm, else
**Weak**, where a device may lose its connection.

**Test location** on the **System** page measures the signals for half a minute. The
rating of the place is what more than half of the devices have at least; those with a weak
signal are named, whatever the rating.

To find a better place, move the adapter or change its antenna, wait about a minute until
the devices are connected again, and test again. **Compare locations** then names the best
test, if the difference is more than the usual variation. **Signal of each device** shows
the values.

Up to three tests are kept, in this browser only; a further one replaces the worst. They
show how well the adapter receives the devices, which can differ from the value a device
shows itself. Devices that move, such as a robot vacuum, should be in the same place each
time.

What often helps: 50 cm or more away from a Zigbee stick and the router, in the open and
higher up, with an upright antenna.

## Troubleshooting

- **`Could not connect to kernel driver`**: something else uses the Wi-Fi
  adapter, usually another access point app. Stop it, and restart this one.
- **The devices can't reach the internet**: turn on **Allow internet access**
  on the **Network** page, or allow it for the device.
- **A device's web page doesn't open from the LAN**: in router mode, add the
  route to the devices' network on your router (see [Router](#router-default)).
- **No signal strength**: the adapter and its driver may not report signal
  strength in access point mode. This can also affect onboard Raspberry Pi Wi-Fi.
- **Devices drop or fail to connect**: the onboard Wi-Fi of a Raspberry Pi 3B+, 4 or 5
  serves only about 7 devices at once, a limit of its firmware. The **Devices** page
  shows how many are connected, and the limit if it is known for the adapter. A USB
  adapter that supports access point mode can serve more, depending on its chip.
- **The Wi-Fi has probably failed**: nothing was received from any device for a minute,
  though the access point still runs. Usually the adapter or its driver hangs. Choose
  **Restart Wi-Fi**; if that doesn't help, reconnect the adapter or choose another one.
  The log of the host (**Settings → System → Logs → Host**) may show the cause: search
  for the name of the adapter or its driver, e.g. `rtw88`. The message also appears when
  all devices are turned off at once, and not if only one was connected.
- **The Wi-Fi adapter isn't connected**: connect it again. The Wi-Fi then starts by
  itself after a few seconds, also if the adapter is in another USB port.
- **More details**: the log level **debug** (**Wi-Fi** page, **Expert options**) shows more of what
  hostapd does.

## DNS rewrite

Global DNS settings are managed on the **Network** page in the app's web UI. The
**DNS servers** section configures the DNS servers given to Wi-Fi clients by DHCP.
The recommended default distributes the router address in router mode, or the
network gateway in bridge mode. Custom DNS servers can bypass per-device
rewrites; the web UI warns before selecting them. Changes require saving.

The **LAN DNS rewrites** section manages rewrite rules for the wired home
network. It is separate from Wi-Fi DNS and does not change Home Assistant's
system DNS settings.
The LAN listener answers only configured names and is not a general-purpose
resolver.

Per-device DNS rewrite is available in **router mode**. In the device editor,
enable **DNS rewrite for this device**, then enter a domain and target IPv4
address, for example:

```text
api.example.com -> 192.168.50.10
```

Use the **+** button to add a rule and the delete button to remove one. For each
new rule, the page asks whether to also add it to the LAN DNS rewrites; that
happens when the device is saved. Select
**Save** to apply the settings; an entry left in the fields must first be added
or cleared. Invalid domains, IPv4 addresses and duplicate domains are rejected.
The IP address fields use a text keyboard so that periods can be entered on an
iPhone. Turn the switch off and save to return that device to normal DNS.

The switch controls whether rules are active; turning it off does not delete
the saved rules. The rule also matches subdomains: `api.example.com` matches both
`api.example.com` and `device.api.example.com`. It rewrites IPv4 (A) answers;
other query types, including IPv6 (AAAA), are forwarded normally.

To direct a domain to a service on the Home Assistant host in the default router
network, use `192.168.50.1` as the target. For a service on another device, use
that device's reachable IPv4 address instead. A rewrite changes only DNS: it
does not set a port, provide HTTPS or make an unavailable service reachable.
For example, a Home Assistant web service on port 8123 would still be accessed
as `http://api.example.com:8123`, subject to the service's own configuration.

To check a rule, connect the configured client to the Wi-Fi and run, on that
client, `nslookup api.example.com 192.168.50.1` (replace the address if you
changed the router's address). The returned IPv4 address should be the rule's
target. This checks the router directly; also run `nslookup api.example.com`
without a server address to check the client's normal DNS path. A DNS cache
may delay a change. Ordinary DNS must go to the Wi-Fi
Router's gateway; custom DNS servers on the **Network** page, a manually configured DNS
server, or encrypted DNS such as DNS-over-HTTPS can bypass the rewrite. Some
devices or apps use their own DNS or encrypted DNS and may therefore ignore it.

The same edit dialog also contains the device's reserved address, its Internet
setting, a block switch and a Disconnect action. Settings are grouped under General,
Network and Connection.

Each device's DNS mode and rules are stored by MAC address in
`/data/clients.json` and survive app restarts. For selected devices, ordinary
TCP and UDP DNS requests sent to the router's gateway are redirected to a local
DNS proxy; unmatched requests are forwarded to the existing dnsmasq service.
No separate DNS server is installed.

Every successfully sent rewrite is logged at INFO in the normal app log,
with the client IP, hostname, record type, transport and rewritten address.
Failed rewrites are logged at WARNING; unmatched queries are not logged by the
proxy. The original answer is shown as `not determined`: the proxy answers
directly without making an additional upstream DNS query. INFO entries require
the log level **info** or **debug**. A successful send does not prove that the client
received or used the answer.

### Devices without internet

A device could send data out hidden in the names it asks DNS for. In router mode,
devices whose internet access is blocked, by default or on the page, therefore
automatically resolve only:

- local names, e.g. `kitchen-lamp.lan`, and names of your home network in `fritz.box`,
  `home.arpa`, `internal`, `local`, `localdomain` or `home`;
- the addresses of the Wi-Fi network;
- their own DNS rewrites.

Everything else is refused, whichever DNS server they ask on port 53. Some devices
may then report being offline. Devices with internet access are not affected.

## LAN DNS diagnostics

The **Network** page reports the LAN listener state, and provides three independent
checks under **DNS diagnostics**:

1. A direct query to the LAN DNS listener for every configured rewrite.
2. A query through Home Assistant's internal resolver at `172.30.32.3`, checking
   whether each configured name resolves to the expected address.
3. A TCP connection check to a service of your choice, e.g. the target of a
   rewrite: enter its IPv4 address and port. Leave both empty to skip it.

These results are separate: a working listener does not guarantee that
Home Assistant's resolver forwards requests to it, and successful DNS
resolution does not guarantee that the service is reachable. The
resolver check can report that it is unavailable from the app environment.
Diagnostics do not modify Home Assistant's DNS configuration.

The app listens for DNS over UDP and TCP on port 53 at the IPv4 address of
its upstream (LAN) interface. Home-LAN devices must query that Home Assistant
address directly, or their DNS resolver must forward the configured names to
it. Configured names and their subdomains return the configured IPv4 address
for A queries and `NOERROR` with no answers for AAAA queries. Other query types
and unrelated names receive DNS `REFUSED` and are not forwarded.

If another service, such as AdGuard Home, already occupies that LAN address on
port 53, the listener cannot start. The **Network** page reports the error and
keeps the configured rules so the listener can be retried after the conflict is
resolved. DNS resolution alone does not ensure that the returned address is
reachable; routing and service access must also be configured.

DNS rewriting applies in router mode, where dnsmasq serves DNS to Wi-Fi clients.
Bridge mode keeps its existing behavior: dnsmasq does not provide DNS on the LAN.

## Development

Run the local tests with:

```bash
cd wifi-router
python3 -m unittest discover tests -v
```

Build the app image locally from the repository root:

```bash
docker build -t local/wifi-router wifi-router
```

GitHub runs both for each pull request.

## Local web UI simulation

To preview and interact with the web UI without a Wi-Fi adapter or Home Assistant:

```bash
cd wifi-router
python3 source/simulate.py
```

Open <http://127.0.0.1:8199>. The simulator includes connected, offline and blocked
devices. Changing devices and settings, confirming them and backups work as in the
app, and are gone when the simulator stops. Use `--host` or `--port` to
change the address, and `--viewer` to see what users who aren't administrators see.

The device overview shows the effective Internet state next to the IP address.
The label remains neutral; only the status badge is colored green or red.
