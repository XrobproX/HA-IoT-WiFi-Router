# Changelog

## [2.5.1] Rate the location by most devices

- **Test location** rates what more than half of the devices have. A single device with
  a weaker signal no longer lowers the rating; if it is weak, it is named.

## [2.5.0] Test the location

- **System** page: **Test location** says in half a minute whether the adapter receives all
  devices well. After moving it or changing its antenna, test again: **Compare locations**
  shows which test is the best.
- The list of devices says whether a signal is good, fair or weak.

## [2.4.3] Reconnect USB adapters

- When the Wi-Fi adapter is disconnected, the Devices page says so instead of showing
  the Wi-Fi as running. It starts again by itself when the adapter is back, also in
  another USB port, where its name differs.
- **Limited** is only shown when choosing an adapter, not for the one in use.

## [2.4.2] Notice adapters that fail

- After **Apply and test**, the countdown shows how many of the devices are connected
  again, and which ones are missing.
- The Devices page says when nothing is received from any device anymore, about a
  minute after the adapter failed, and offers to restart the Wi-Fi. The devices aren't
  shown as connected for minutes anymore then.
- The adapters have understandable names, e.g. **USB stick RTL8812BU (wlan1)**. Realtek
  USB adapters whose driver is known to fail with the current version of Home Assistant
  OS are shown as **Limited**.

## [2.4.1] Network mode in the setup assistant

- The setup assistant asks for the network mode: router or bridge, with the addresses
  for the Wi-Fi devices in bridge mode.
- The Devices page shows how many devices the Wi-Fi adapter can serve at once, if
  known, e.g. about 7 for the built-in Wi-Fi of a Raspberry Pi 4, and says when it is
  full.

## [2.4.0] Setup assistant

- A setup assistant leads through the adapter, the Wi-Fi and the access of the
  devices. It opens by itself until settings are saved for the first time, and at any
  time on the System page. Without changes, the Wi-Fi keeps running.
- The Wi-Fi password can be shown on the Wi-Fi page.
- The network mode and the addresses are separate sections, and **Access** is at the
  end of the Network page.
- No message anymore when the adapter doesn't report its channels: only **Auto** is
  offered then, as explained next to the channel.
- Fewer explanations that repeat what the page shows.

## [2.3.1] Fixes for phones

- No empty strip below the tabs on a phone, which reach the edge of the screen.
- Switching to another tab starts at the top of its page.
- The automatic connection to the home network fits its field on a phone.

## [2.3.0] The look of Home Assistant

- The pages look like those of Home Assistant, and take over the colors of its
  current theme, also in dark mode.
- The tabs have symbols. They are in the top bar, or at the bottom on a phone.
- Switches instead of checkboxes, with their explanation right below.
- The numbers and the general access are tiles, which take less space on a phone.
- On a phone, editing a device fills the page, with **Save** always in view.
- A device that is not connected says when it last was, also on a phone.
- In German, a blocked device is now called "gesperrt", to tell it from blocked
  internet access.
- No change to functions or saved settings.

## [2.2.0] Central backup and clearer pages

- One backup for everything, on the new **System** page: devices, DNS and, new,
  the router settings. When restoring, choose which of them to replace. The backup
  files of earlier versions still work.
- The file only contains the Wi-Fi password if you choose so.
- The settings are now on the **Wi-Fi** page (adapter, name, password, channel) and
  the **Network** page (access, mode and addresses, DNS), each with a short
  explanation. All saved settings stay as they are.
- The Wi-Fi adapter has its own section, with one sentence on whether it is suitable.
- The Wi-Fi country comes from Home Assistant's general settings. The page only asks
  for it when none is set there. The header shows its code,
  and a shorter DHCP range.
- A device's internet setting says whether it follows the Network page.
- Reserved addresses and the network's addresses are checked while editing, with the
  reason below the field.
- The upstream interface is now chosen from a list, as "Connection to the home network".
- The DHCP fields show the automatic range instead of being empty.
- Each card is applied on its own, and keeps unsaved entries in the others.
- The question whether to keep new settings shows on every page, also after
  reloading it.
- No error message anymore after rolling back a change yourself.

## [2.1.3] No dark flash in the mobile app

- Keep drawing the page while Home Assistant shows it, so that it doesn't turn
  dark for a moment in the mobile app.

## [2.1.2] Dark page in the mobile app

- Draw the page again right after it opens: in the mobile app, it could stay dark
  until the next refresh, about 5 seconds later.

## [2.1.1] Fixes

- Mark 2.1.0 as breaking, so that it isn't installed automatically across it:
  changing settings needs Supervisor 2026.11.0 or newer.
- Devices without internet automatically get local DNS only: the switch for it is
  gone, and names of the home network, e.g. in `fritz.box`, keep working. If a
  device needs other names, add a DNS rewrite to it, or allow it internet access.
- Pressing Enter in the device dialog saves the device, or adds the DNS rewrite,
  instead of closing it without saving.
- Block IPv6 between the Wi-Fi and the LAN or the internet: the access control
  only covered IPv4.
- Close connections to the web UI's port that don't come from Home Assistant right
  away, and idle ones after 30 seconds.
- Keep the generated hostapd configuration, with the Wi-Fi password, readable
  only for its owner.
- The field for a Wi-Fi DNS server only appears after selecting the + button.
- Correct the documentation of bridge mode, and remove unused texts.

## [2.1.0] Security fixes and read-only device view

- Blocking internet or LAN access now also stops the connections a device
  already has open.
- The Wi-Fi no longer runs without its firewall rules: when a rule can't be
  set, it is turned off until it can. In router mode, the rules follow the
  default route when it appears late or moves to another interface.
- Home Assistant users who aren't administrators can open the page and only see
  the devices; settings and actions are for administrators. This needs
  Supervisor 2026.11.0 or newer: with an older one, everyone gets the
  device view only.
- Devices that associate without the right Wi-Fi password are no longer listed
  or stored.
- DNS proxy: limit simultaneous requests, drop slow TCP clients, and only accept
  answers from dnsmasq that match the query.
- New switch on the DNS page: devices without internet only resolve local names
  and their own rewrites, so that they can't send data out through DNS. Off by
  default, router mode only.
- Client isolation also covers the way from one device to another through Home
  Assistant.
- DNS diagnostics: the service to check is now a setting, instead of a fixed
  address. Enter yours again if you used it.
- Changes to a device are applied completely or not at all.
- The page follows the language of the Home Assistant user: German, or English
  for all others. The language menu is gone.
- The device overview opens at once with the last known devices, and updates them
  in the background. The app reads the devices every 5 seconds, so that the page
  no longer waits for hostapd. Browsers can cache the page's files.
- When adding a DNS rewrite to a device, the page offers to add it to the LAN DNS
  rewrites too.
- The fields for a new DNS rewrite only appear after selecting the + button.

## [2.0.1] Clearer DNS settings

- Replace IoT DNS wording with Wi-Fi DNS and make the default router/gateway
  choice explicit in the web interface.
- Add a confirmation before switching to custom Wi-Fi DNS servers, clarify DNS
  status text, and move diagnostics under Expert options.
- Use edit and delete icons for LAN DNS rewrites and show help/warning icons
  when DNS settings may affect rewrites.

## [2.0.0] Web-only configuration

- **Breaking:** Remove all add-on configuration options. Manage router and DNS
  settings in the web UI. Existing web-managed settings remain in `/data`.
- Legacy add-on options are no longer imported. Installations without migrated
  router or DNS settings must configure them again. Back up or note settings
  before upgrading.

## [1.5.0] Dynamic router settings and regulatory channels

- Show Router settings according to the selected network mode and Wi-Fi band,
  with touch-friendly information for each setting.
- Require a Wi-Fi country selection and retain existing configured countries.
  Existing installations without a country must select one before AP startup.
- Offer fixed channels only when the effective regulatory domain and adapter
  confirm their availability.

## [1.4.0] Web-managed router settings

- Start Home Assistant Ingress before bringing up the access point so the UI
  stays available when Wi-Fi startup fails or no adapter is present.
- Discover and inspect Wi-Fi adapters on demand without changing their network
  state; show AP capability, prior successful starts, and possible host-route
  conflicts separately.
- Migrate router settings to `/data/router-settings.json`, generate a
  persistent random password when needed, and apply changes as a timed
  confirmation transaction with rollback.
- Keep legacy app options available as migration inputs and preserve expert
  hostapd/dnsmasq option ordering.

## [1.3.0] DNS management

- Manage IoT DNS servers and LAN DNS rewrites separately in the web interface,
  with DNS settings backup and restore.
- Import existing DNS options once and preserve per-device rewrite settings.
- Show separate LAN listener, Home Assistant resolver, and Roborock server
  diagnostics without modifying Home Assistant's DNS configuration.
- Replace the per-device DNS dropdown with a rewrite checkbox and warn when
  custom IoT DNS servers may bypass rewrites.

## [1.2.9] LAN DNS IPv6 query fix

- Return an empty successful AAAA answer for configured LAN IPv4 rewrites.
- Keep IoT Wi-Fi DNS behavior unchanged.

## [1.2.8] LAN DNS rewrites

- Optionally answer configured DNS rewrites on the Home Assistant LAN address,
  separately from per-device IoT DNS.

## [1.2.7] DNS rewrite logging

- Log successful DNS rewrites and failures in the add-on log without making
  additional upstream DNS requests.
- Handle DNS-over-TCP requests received in multiple segments.

## [1.2.6] German configuration labels

- Translate all configuration labels and descriptions into German.
- Keep English as the fallback for other Home Assistant languages.

## [1.2.5] Optional configuration

- Move the upstream interface, device trackers, extra hostapd and dnsmasq
  options, and log level to optional configuration.

## [1.2.4] Delete offline devices

- Keep deleted offline devices out of the list even while their old DHCP leases
  remain, and show them again when they reconnect.
- Label the device action as Delete and remove its DNS rewrite firewall rule.

## [1.2.3] DNS rewrite form improvements

- Make device settings and DNS rule controls fit on desktop and mobile screens.
- Allow periods when entering IP addresses on iPhone and validate DNS rules
  before adding them.

## [1.2.2] Automatic channel fallback

- If automatic channel selection fails, try channel 6 on 2.4 GHz or channel 36
  on 5 GHz and log the cause. The fallback must still be permitted by the
  adapter and regulatory domain.

## [1.2.1] Automatic channel selection fix

- Recognizes the decimal frequency format reported by newer versions of `iw`.
- Logs adapter frequencies when no automatic channel is available.
- Provides separate channel dropdowns for 2.4 and 5 GHz without a `0` entry.
- Shows the Zigbee channel selection in the main configuration.
- Adds a country dropdown with German names. Existing country settings are
  reset to `none` and must be selected again after updating.
- **Breaking change:** existing channel settings are reset to Auto; reselect
  any fixed channel after updating.

## [1.2.0] Automatic Wi-Fi channel selection

- Choose Auto or a fixed Wi-Fi channel from the configuration dropdown.
- Scan at startup and log the detected Wi-Fi channels and selected channel.
- Optionally account for a configured Zigbee channel on 2.4 GHz.
- **Breaking change:** channel `0` now selects Auto instead of the former
  default fixed channel. Set a fixed channel to keep the previous behavior.

## [1.1.3] App page logo

- Updates the app page logo with a two-line Wi-Fi Router title.

## [1.1.2] App logo

- Adds a house-and-Wi-Fi app icon and a logo for the app page.

## [1.1.1] App icon

- Adds an icon for the Wi-Fi Router app in Home Assistant.

## [1.1.0] Per-device DNS and configuration backup

- DNS rewrite rules can be configured separately for each device.
- Device settings can be downloaded as a backup and restored from a JSON file.
- The web interface is available in English and German.
- Device settings are organized in the edit dialog.
- The device overview shows Internet and DNS rewrite status.

## [1.0.2] Maintenance

- Calls the Supervisor API through its socket, which replaces calls over TCP
  (Supervisor reported "called the Supervisor API over TCP" as a repair).
- Builds without `build.yaml`, which the Supervisor deprecated.

## [1.0.1] The LAN can reach the devices

- The LAN can always reach the Wi-Fi devices, e.g. to open a device's web page from
  a computer. `client_lan` now only decides whether the devices may reach the LAN.
  In router mode, this needs a route to the devices' network on the LAN's router.
- Only connections from private (LAN) addresses get to the devices.

## [1.0.0] First release

Replaces the Hassio Hotspot and Linux Router apps, with an engine of its own
(hostapd, dnsmasq and iptables, driven by a Python service).

- A page in Home Assistant listing the connected and known devices: address,
  signal, connection time, traffic. Rename a device, reserve its address, set its
  internet access, disconnect, block or forget it (#9).
- Home Assistant entities through MQTT: connected devices, access point state,
  and optional device trackers (#9).
- Bridge mode: the devices join the LAN, with no double NAT (#41).
- Home Assistant and its apps (e.g. the MQTT broker) are always reachable from
  the devices, whatever the internet and LAN settings (#31, #39, #40).
- Internet access works next to Docker's firewall rules, and the app's rules are
  removed when it stops (#13).
- Starts when Wi-Fi is blocked by rfkill (#32).
- Refuses a network that overlaps the LAN, which made the host unreachable (#22).
- Addresses are validated, with clear messages (#29).
