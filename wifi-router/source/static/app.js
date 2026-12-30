"use strict";
// Device names come from the clients (DHCP), so text is always set with
// textContent, never as HTML.

const $ = (id) => document.getElementById(id);
const TRANSLATIONS = {
  en: {
    connected: "Connected",
    devicesPage: "Devices",
    refreshAdapters: "Search again",
    adapterInspectError: "Could not fully inspect host network usage: {error}",
    routerSettingsHint: "The Wi-Fi restarts briefly. Then confirm the new settings before the timer expires.",
    wifiAdapter: "Adapter to use",
    ssidLabel: "Wi-Fi name (SSID)",
    passphrase: "Wi-Fi password",
    band: "Wi-Fi band",
    mode: "Mode",
    routerMode: "Router",
    bridgeMode: "Bridge",
    channel24: "2.4 GHz channel",
    channel5: "5 GHz channel",
    country: "Wi-Fi country",
    selectCountry: "Select country",
    channelUnavailable: "not available",
    chooseAvailableChannel: "Choose Auto or a verified channel.",
    apAddress: "Access point address",
    netmask: "Netmask",
    dhcpStart: "DHCP start",
    dhcpEnd: "DHCP end",
    leaseHours: "DHCP lease (hours)",
    upstreamInterface: "Connection to the home network",
    uplinkAutomatic: "Automatic",
    uplinkMissing: "not found",
    hideSsid: "Hide SSID",
    allowInternet: "Allow internet access",
    allowLan: "Allow access to the home network",
    clientIsolation: "Isolate Wi-Fi clients",
    expertOptions: "Expert options",
    zigbeeChannel: "Zigbee channel (optional)",
    deviceTrackers: "Publish device trackers to Home Assistant",
    hostapdOptions: "Additional hostapd options",
    dnsmasqOptions: "Additional dnsmasq options",
    logLevel: "Log level",
    applyAndTest: "Apply and test",
    confirmSettingsTitle: "Keep the new settings?",
    keepSettings: "Keep settings",
    rollback: "Roll back",
    hostRiskConfirmation: "This adapter may be used by the Home Assistant host. Applying it can interrupt Home Assistant's network connection. Continue?",
    settingsApplied: "Settings are running temporarily. Confirm them before the timer expires.",
    settingsKept: "Router settings saved.",
    settingsRolledBack: "Previous router settings restored.",
    transactionSeconds: "Automatic rollback in {seconds} seconds unless you keep these settings.",
    iotDnsTitle: "DNS servers",
    wifiDnsServers: "DNS servers for Wi-Fi devices",
    wifiDnsDefault: "Use the Wi-Fi router (recommended)",
    wifiDnsBridgeDefault: "Use the network gateway (default)",
    wifiDnsCustom: "Use custom DNS servers",
    wifiDnsCustomRequired: "Add at least one DNS server before saving.",
    wifiDnsInfo: "Devices normally use the Wi-Fi router for DNS requests. Per-device DNS rewrites can then be applied. Custom DNS servers may bypass these rewrites. Per-device rewrites are unavailable in bridge mode.",
    wifiDnsConfirm: "Devices may send DNS requests past the router. Per-device DNS rewrites may then stop working.",
    wifiDnsConfirmButton: "Use custom servers anyway",
    wifiDnsWorking: "Wi-Fi DNS server is running.",
    wifiDnsBridge: "The Wi-Fi router's DNS service is not available in bridge mode.",
    dnsInfoWarning: "Important information",
    dnsServer: "DNS server IPv4 address",
    addServer: "Add DNS server",
    iotDnsStatus: "Wi-Fi DNS status",
    lanDnsTitle: "LAN DNS rewrites",
    lanDnsHint: "Assign an IP address to specific names on the LAN.",
    lanDnsInfo: "To use rewrites on a device, enter the Home Assistant IP address as its preferred DNS server. You can also enter its previous DNS server. This requires a DNS service at that address that forwards requests for these names to the rewrite service. This is not a full DNS server: other names are not answered or forwarded.",
    lanDnsStatus: "LAN DNS status",
    lanDnsRunning: "The rewrite service is running.",
    directDnsCheck: "1. Direct LAN DNS listener",
    haDnsCheck: "2. Home Assistant DNS resolver (172.30.32.3)",
    serviceCheck: "3. Connection to a service (optional)",
    serviceAddress: "IPv4 address",
    servicePort: "Port",
    serviceInvalid: "Enter an IPv4 address and a port from 1 to 65535, or leave both empty.",
    notChecked: "Not checked yet.",
    runDiagnostics: "Run diagnostics",
    noHaDnsChange: "Diagnostics do not change Home Assistant's DNS configuration.",
    enableDeviceRewrite: "Enable DNS rewrite for this device",
    deviceRewriteBridgeWarning: "Per-device DNS rewrites are unavailable in bridge mode.",
    statusWorking: "Working",
    statusRunning: "Running",
    statusStopped: "Stopped",
    statusError: "Error",
    statusUnavailable: "Unavailable",
    statusNotConfigured: "Not configured",
    statusReachable: "Reachable",
    statusUnreachable: "Unreachable",
    statusMismatch: "Unexpected answer",
    diagnosticDomain: "{domain}: expected {expected}; received {answers}",
    diagnosticPassed: "All configured domains resolved to the expected addresses.",
    diagnosticNoRules: "No LAN rewrite rules are configured.",
    dnsSaveFailed: "Could not save DNS settings.",
    editRule: "Edit rule",
    saved: "Saved",
    knownDevices: "Known devices",
    blocked: "Blocked",
    deviceBlocked: "Blocked",
    lastConnected: "Last connected",
    accessUnverified: "Only the devices are shown: administrators can't be recognized. Router settings need Home Assistant Supervisor 2026.11.0 or newer.",
    internet: "Internet",
    network: "Network",
    general: "General",
    connection: "Connection",
    lan: "LAN",
    all: "All",
    search: "Search",
    searchPlaceholder: "Search name, IP or MAC",
    device: "Device",
    ipAddress: "IP address",
    signal: "Signal",
    traffic: "Traffic",
    actions: "Actions",
    close: "Close",
    editDevice: "Edit device",
    name: "Name",
    namePlaceholder: "e.g. Kitchen lamp",
    reservedIp: "Reserved IP address",
    freeAddress: "Automatic",
    useCurrent: "Use current",
    dns: "DNS",
    dnsRewrite: "DNS Rewrite",
    dnsRewriteRules: "DNS rewrite rules",
    rulesPerDevice: "These rules apply only to this device.",
    domain: "Domain",
    targetIp: "Target IP",
    addRule: "Add rule",
    noDnsRules: "No DNS rewrite rules.",
    cancel: "Cancel",
    save: "Save",
    running: "Running",
    refreshing: "Updating…",
    addToLanTitle: "Also use this rule for the LAN?",
    addToLanText: "{domain} → {ip} is added to this device. Should it also be added to the LAN DNS rewrites?",
    addToLanReplace: "The LAN DNS rewrites already have {domain} → {current}: that rule would be replaced.",
    addToLan: "Also for the LAN",
    onlyThisDevice: "Only this device",
    addToLanFailed: "The device is saved, but the rule could not be added to the LAN DNS rewrites: {error}",
    stopped: "Stopped",
    unreachable: "Unreachable",
    allowed: "Allowed",
    unnamedDevice: "Unnamed device",
    reservedAddress: "Reserved address",
    reserved: "IP reserved",
    internetState: "Internet status",
    standardAllowed: "Standard (allowed)",
    standardBlocked: "Standard (blocked)",
    defaultWithState: "Standard from “Network” ({state})",
    internetFollows: "Follows “Allow internet access” on the Network page. If you change it there, it changes for this device too.",
    internetOwn: "Applies to this device only, whatever is set on the Network page.",
    alwaysAllow: "Always allow",
    alwaysBlock: "Always block",
    renameDevice: "Rename or reserve an address",
    disconnectDevice: "Disconnect now",
    disconnectHint: "The device may reconnect automatically.",
    disconnectText: "{device} will be disconnected. It may reconnect automatically.",
    disconnectAction: "Disconnect",
    blockDeviceSetting: "Block this device",
    blockDeviceHint: "Prevents the device from connecting.",
    forgetDevice: "Delete device?",
    forgetText: "Its name, reserved address, block and settings are removed. It shows up again if it reconnects.",
    forget: "Delete",
    agoTemplate: "{duration} ago",
    never: "never",
    noSearchResults: "No device matches the search.",
    noConnected: "No device is connected.",
    noBlocked: "No device is blocked.",
    noKnown: "No device has connected yet.",
    channel: "channel",
    bridgedTo: "bridged to {network} on {upstream}",
    up: "up",
    deleteRule: "Delete {domain}",
    disconnected: "{device} disconnected",
    editHint: "Possible: {range}. Empty = automatic. A connected device reconnects for it.",
    ipInvalid: "Enter a full IPv4 address, e.g. {example}.",
    ipOutside: "Not possible here. Choose an address from {range}.",
    netmaskInvalid: "Not a netmask. 255.255.255.0 usually fits.",
    netmaskSmall: "Too little room for devices. At most 255.255.255.248 is possible.",
    addressReservedByNetwork: "This address stands for the network itself. Use e.g. {example}.",
    rangeOrder: "The end must not be before the start.",
    rangeIncludesRouter: "The range must not include the access point address {address}.",
    rangeNeeded: "Needed in bridge mode: a free address of your home network that its router doesn't give out.",
    leaseInvalid: "At least 1 hour, in full hours.",
    reservedMismatch: "The reserved address of {devices} doesn't fit this network anymore. Change it on the Devices page afterwards.",
    ipRouter: "The Wi-Fi router uses this address itself. Choose another one.",
    ipReserved: "Already reserved for {device}. Choose another one.",
    ipInUse: "{device} is using this address at the moment. This device may only get it once it's free.",
    enterRule: "Enter both a domain and target IP.",
    invalidDomain: "Enter a valid domain, e.g. api.example.com.",
    invalidDnsIp: "Enter a valid IPv4 address, e.g. 192.168.50.10.",
    addPendingRule: "Add the DNS rule before saving, or clear both fields.",
    duplicateRule: "A rule for '{domain}' already exists.",
    wifiPage: "Wi-Fi",
    systemPage: "System",
    accessTitle: "Access",
    accessHint: "Applies to all devices. Internet access can be set differently for each device.",
    modeTitle: "Network mode",
    addressesTitle: "Addresses",
    diagnosticsTitle: "DNS diagnostics",
    transactionRestores: "Then also restored: {areas}.",
    transactionInterface: "The adapter in the backup isn't available here, another one is used.",
    transactionChannel: "The channel in the backup can't be used here right now: it is chosen automatically.",
    backup: "Backup",
    backupHint: "Saves devices, DNS and router settings in one file.",
    ofLimit: "of {limit}",
    ofAboutLimit: "of ~{limit}",
    clientLimit: "Devices the Wi-Fi adapter can serve at once",
    clientLimitReached: "The Wi-Fi adapter is probably full. Further devices may not be able to connect.",
    signalGood: "Good",
    signalFair: "Fair",
    signalWeak: "Weak",
    siteTest: "Test location",
    siteTestHint: "Checks in half a minute how well the adapter receives the devices.",
    siteMeasure: "Test",
    siteMeasuring: "Testing … {seconds} s left",
    siteNoSignal: "There is no signal of any connected device. Check on the Devices page whether the Wi-Fi is running.",
    siteAllGood: "All devices have a good signal.",
    siteEnough: "The signal is sufficient for all devices.",
    siteMostly: "Good signal for {count} of {total} devices, sufficient for the rest.",
    siteSomeGood: "Good signal for {count} of {total} devices.",
    siteWeak: "Weak signal: {devices}.",
    siteTips: "What often helps: 50 cm or more away from a Zigbee stick and the router, in the open and higher up, with an upright antenna.",
    siteCompare: "Compare locations",
    siteNext: "Move the adapter or change the antenna, wait about a minute and test again. A robot vacuum should be at its dock each time.",
    siteColumn: "Test {number}",
    siteBestTag: "Best",
    siteEqual: "There is hardly any difference.",
    siteNothingCommon: "These tests have no device in common, so they can't be compared.",
    siteMissing: "Not every device was connected in each test. Only those that were are compared.",
    siteDetails: "Signal of each device",
    siteClear: "Delete tests",
    wizard: "Setup assistant",
    wizardHint: "Sets up the Wi-Fi step by step.",
    wizardStart: "Start",
    wizardProgress: "Step {step} of {count}: {title}",
    wizardRouter: "Router (recommended)",
    wizardRouterHint: "The devices get a network of their own, separate from your home network.",
    wizardBridge: "Bridge",
    wizardBridgeHint: "The devices join your home network and get addresses from it.",
    wizardRangeHint: "Free addresses of your home network for the Wi-Fi devices. Its router must not give them out itself.",
    wizardRange: "DHCP range",
    wizardExample: "e.g. {address}",
    wizardBridgeAccess: "In bridge mode, the devices usually need both: internet and home network.",
    wizardSummary: "Summary",
    wizardTest: "Test",
    wizardLater: "Later",
    wizardBack: "Back",
    wizardNext: "Next",
    wizardRestore: "Restore a backup instead",
    wizardBandHint: "Many IoT devices only support 2.4 GHz.",
    wizardApplyHint: "The Wi-Fi starts with these settings. You then confirm that everything works.",
    wizardUnchanged: "Nothing changed. The Wi-Fi keeps running as it is.",
    wizardApplying: "The Wi-Fi is starting…",
    wizardTestText: "The Wi-Fi “{ssid}” is running. Connect a device to it, and keep the settings if everything works.",
    showPassword: "Show password",
    hidePassword: "Hide password",
    downloadBackup: "Download backup",
    backupContents: "The file contains the devices and their rules, the DNS settings and the router settings.",
    includePassphrase: "Include the Wi-Fi password",
    includePassphraseHint: "It is readable in the file: keep the file in a safe place. Without it, the current password stays when you restore.",
    download: "Download",
    backupDone: "Backup downloaded.",
    restore: "Restore",
    restoreTitle: "Restore a backup",
    restoreAbout: "Backup from {date}, version {version}",
    restoreAboutOld: "Older backup: {file}",
    restoreHint: "What you select is replaced. Everything else stays as it is.",
    areaDevices: "Devices and their DNS rules",
    areaRewrites: "LAN DNS rewrites",
    areaDns: "DNS servers and diagnostics",
    areaRouter: "Router settings",
    deviceCount: "Devices in the file: {count}",
    ruleCount: "Rules in the file: {count}",
    dnsAreaInfo: "DNS servers for the Wi-Fi devices and the diagnostics' target",
    routerAreaInfo: "Wi-Fi “{ssid}”, access and addresses. The Wi-Fi restarts, and you confirm the settings afterwards.",
    routerAreaNoPassphrase: "The file has no Wi-Fi password: the current one stays.",
    notInFile: "Not in this file",
    invalidBackup: "The selected file is not a valid Wi-Fi Router backup.",
    restoreFailed: "Nothing was restored: {error}",
    restoreDone: "Restored: {areas}.",
    restoreCancelled: "The router settings were not kept, so nothing was restored.",
    restoreRestFailed: "The router settings are restored, but not the rest: {error}",
    countryChanges: "When you apply this page, the Wi-Fi country changes from {saved} to {country}, as set in Home Assistant.",
    adapterTitle: "Wi-Fi adapter",
    adapterHint: "Broadcasts the IoT Wi-Fi: the built-in Wi-Fi of your Home Assistant host, or e.g. a USB stick.",
    wifiTitle: "Wi-Fi network",
    adapterNone: "No adapter",
    adapterNoneText: "No Wi-Fi adapter found. Connect one, then search again.",
    adapterChoose: "Choose an adapter",
    adapterMissing: "Not found",
    adapterMissingText: "Connect it and search again, or choose another one.",
    adapterOff: "Turned off",
    adapterOffText: "Its radio is blocked in the system.",
    adapterUnsuitable: "Not suitable",
    adapterUnsuitableText: "It can't broadcast a Wi-Fi of its own. Choose another one.",
    adapterInUse: "Used elsewhere",
    adapterInUseText: "Home Assistant may be connected to your network through it. If you use it here, that connection can drop.",
    adapterSuitable: "Suitable",
    adapterSuitableText: "It can broadcast a Wi-Fi of its own.",
    adapterLimited: "Limited",
    adapterLimitedText: "It works, but can fail with your version of Home Assistant OS. A USB 2 port may help, and version 19.0 probably fixes it.",
    adapterUsb: "USB stick",
    adapterBuiltin: "Built-in Wi-Fi",
    adapterSilent: "The Wi-Fi has probably failed: nothing is received from any device anymore.",
    adapterSilentHint: "Or all devices were turned off at once. If a restart doesn't help, unplug and reconnect the USB stick, or choose another adapter on the Wi-Fi page. The cause may be in Home Assistant under Settings → System → Logs → Host.",
    adapterGone: "The Wi-Fi adapter isn't connected.",
    adapterGoneHint: "Connect it again: the Wi-Fi then starts by itself. Or choose another adapter on the Wi-Fi page.",
    restartWifi: "Restart Wi-Fi",
    restartingWifi: "Restarting …",
    wifiRestarted: "Wi-Fi restarted. The devices reconnect by themselves.",
    devicesBack: "{back} of {before} devices are connected again.",
    devicesMissing: "Missing: {names}.",
    adapterUnknown: "Unclear",
    adapterUnknownText: "Whether it is suitable can't be checked. Just try it: if it fails, the previous settings come back.",
  },
  de: {
    connected: "Verbunden",
    devicesPage: "Geräte",
    refreshAdapters: "Erneut suchen",
    adapterInspectError: "Host-Netzwerknutzung nicht vollständig prüfbar: {error}",
    routerSettingsHint: "Das WLAN startet dabei kurz neu. Bestätige die neuen Einstellungen danach vor Ablauf der Frist.",
    wifiAdapter: "Verwendeter Adapter",
    ssidLabel: "WLAN-Name (SSID)",
    passphrase: "WLAN-Passwort",
    band: "WLAN-Band",
    mode: "Modus",
    routerMode: "Router",
    bridgeMode: "Bridge",
    channel24: "Kanal für 2,4 GHz",
    channel5: "Kanal für 5 GHz",
    country: "WLAN-Land",
    selectCountry: "Land auswählen",
    channelUnavailable: "nicht verfügbar",
    chooseAvailableChannel: "Wähle Auto oder einen geprüften Kanal.",
    apAddress: "Access-Point-Adresse",
    netmask: "Netzmaske",
    dhcpStart: "DHCP-Start",
    dhcpEnd: "DHCP-Ende",
    leaseHours: "DHCP-Lease (Stunden)",
    upstreamInterface: "Verbindung zum Heimnetz",
    uplinkAutomatic: "Automatisch",
    uplinkMissing: "nicht gefunden",
    hideSsid: "SSID verbergen",
    allowInternet: "Internetzugriff erlauben",
    allowLan: "Zugriff auf das Heimnetz erlauben",
    clientIsolation: "WLAN-Geräte voneinander isolieren",
    expertOptions: "Expertenoptionen",
    zigbeeChannel: "Zigbee-Kanal (optional)",
    deviceTrackers: "Geräte-Tracker an Home Assistant senden",
    hostapdOptions: "Zusätzliche hostapd-Optionen",
    dnsmasqOptions: "Zusätzliche dnsmasq-Optionen",
    logLevel: "Protokollierungsstufe",
    applyAndTest: "Anwenden und testen",
    confirmSettingsTitle: "Neue Einstellungen behalten?",
    keepSettings: "Einstellungen behalten",
    rollback: "Zurückrollen",
    hostRiskConfirmation: "Dieser Adapter wird möglicherweise von Home Assistant für die Host-Netzwerkverbindung verwendet. Die Anwendung kann diese Verbindung unterbrechen. Fortfahren?",
    settingsApplied: "Einstellungen sind vorläufig aktiv. Bestätige sie vor Ablauf der Frist.",
    settingsKept: "Router-Einstellungen gespeichert.",
    settingsRolledBack: "Vorherige Router-Einstellungen wiederhergestellt.",
    transactionSeconds: "Automatischer Rollback in {seconds} Sekunden, falls du diese Einstellungen nicht bestätigst.",
    iotDnsTitle: "DNS-Server",
    wifiDnsServers: "DNS-Server für WLAN-Geräte",
    wifiDnsDefault: "WLAN-Router verwenden (empfohlen)",
    wifiDnsBridgeDefault: "Netzwerk-Gateway verwenden (Standard)",
    wifiDnsCustom: "Eigene DNS-Server verwenden",
    wifiDnsCustomRequired: "Füge vor dem Speichern mindestens einen DNS-Server hinzu.",
    wifiDnsInfo: "Die Geräte verwenden normalerweise den WLAN-Router für DNS-Anfragen. So können gerätespezifische DNS-Rewrites angewendet werden. Eigene DNS-Server können diese Rewrites umgehen. Im Bridge-Modus sind gerätespezifische Rewrites nicht verfügbar.",
    wifiDnsConfirm: "Geräte können DNS-Anfragen am Router vorbeisenden. Gerätespezifische DNS-Rewrites funktionieren dann möglicherweise nicht.",
    wifiDnsConfirmButton: "Trotzdem eigene Server verwenden",
    wifiDnsWorking: "WLAN-DNS-Server läuft.",
    wifiDnsBridge: "Der DNS-Dienst des WLAN-Routers ist im Bridge-Modus nicht verfügbar.",
    dnsInfoWarning: "Wichtiger Hinweis",
    dnsServer: "IPv4-Adresse des DNS-Servers",
    addServer: "DNS-Server hinzufügen",
    iotDnsStatus: "WLAN-DNS-Status",
    lanDnsTitle: "LAN-DNS-Rewrites",
    lanDnsHint: "Bestimmten Namen im LAN eine IP-Adresse zuweisen.",
    lanDnsInfo: "Trage auf dem Gerät die IP-Adresse von Home Assistant als bevorzugten DNS-Server ein. Den bisherigen DNS-Server kannst du zusätzlich eintragen. Voraussetzung ist ein DNS-Dienst unter dieser Adresse, der Anfragen für diese Namen an den Rewrite-Dienst weiterleitet. Dies ist kein vollständiger DNS-Server: Andere Namen werden nicht beantwortet oder weitergeleitet.",
    lanDnsStatus: "LAN-DNS-Status",
    lanDnsRunning: "Der Rewrite-Dienst läuft.",
    directDnsCheck: "1. Direkter LAN-DNS-Listener",
    haDnsCheck: "2. Interner Home-Assistant-DNS-Resolver (172.30.32.3)",
    serviceCheck: "3. Verbindung zu einem Dienst (optional)",
    serviceAddress: "IPv4-Adresse",
    servicePort: "Port",
    serviceInvalid: "Gib eine IPv4-Adresse und einen Port von 1 bis 65535 ein oder lass beide Felder leer.",
    notChecked: "Noch nicht geprüft.",
    runDiagnostics: "Diagnose starten",
    noHaDnsChange: "Die Diagnose ändert die DNS-Konfiguration von Home Assistant nicht.",
    enableDeviceRewrite: "DNS-Rewrite für dieses Gerät aktivieren",
    deviceRewriteBridgeWarning: "Gerätespezifische DNS-Rewrites sind im Bridge-Modus nicht verfügbar.",
    statusWorking: "Funktioniert",
    statusRunning: "Läuft",
    statusStopped: "Gestoppt",
    statusError: "Fehler",
    statusUnavailable: "Nicht verfügbar",
    statusNotConfigured: "Nicht konfiguriert",
    statusReachable: "Erreichbar",
    statusUnreachable: "Nicht erreichbar",
    statusMismatch: "Unerwartete Antwort",
    diagnosticDomain: "{domain}: erwartet {expected}; erhalten {answers}",
    diagnosticPassed: "Alle konfigurierten Domains wurden mit den erwarteten Adressen aufgelöst.",
    diagnosticNoRules: "Keine LAN-DNS-Rewrite-Regeln konfiguriert.",
    dnsSaveFailed: "DNS-Einstellungen konnten nicht gespeichert werden.",
    editRule: "Regel bearbeiten",
    saved: "Gespeichert",
    knownDevices: "Bekannte Geräte",
    blocked: "Blockiert",
    deviceBlocked: "Gesperrt",
    lastConnected: "Zuletzt verbunden",
    accessUnverified: "Es werden nur die Geräte angezeigt, weil Administratoren nicht erkannt werden können. Für die Router-Einstellungen wird Home Assistant Supervisor 2026.11.0 oder neuer benötigt.",
    internet: "Internet",
    network: "Netzwerk",
    general: "Allgemein",
    connection: "Verbindung",
    lan: "LAN",
    all: "Alle",
    search: "Suchen",
    searchPlaceholder: "Name, IP oder MAC suchen",
    device: "Gerät",
    ipAddress: "IP-Adresse",
    signal: "Signal",
    traffic: "Datenverkehr",
    actions: "Aktionen",
    close: "Schließen",
    editDevice: "Gerät bearbeiten",
    name: "Name",
    namePlaceholder: "z. B. Küchenlampe",
    reservedIp: "Reservierte IP-Adresse",
    freeAddress: "Automatisch",
    useCurrent: "Aktuelle verwenden",
    dns: "DNS",
    dnsRewrite: "DNS-Rewrite",
    dnsRewriteRules: "DNS-Rewrite-Regeln",
    rulesPerDevice: "Diese Regeln gelten nur für dieses Gerät.",
    domain: "Domain",
    targetIp: "Ziel-IP",
    addRule: "Regel hinzufügen",
    noDnsRules: "Keine DNS-Rewrite-Regeln.",
    cancel: "Abbrechen",
    save: "Speichern",
    running: "Aktiv",
    stopped: "Inaktiv",
    refreshing: "Wird aktualisiert",
    addToLanTitle: "Regel auch für das LAN übernehmen?",
    addToLanText: "{domain} → {ip} wird bei diesem Gerät hinzugefügt. Soll die Regel zusätzlich in die LAN-DNS-Rewrites übernommen werden?",
    addToLanReplace: "In den LAN-DNS-Rewrites gibt es bereits {domain} → {current}: Diese Regel würde ersetzt.",
    addToLan: "Auch für das LAN",
    onlyThisDevice: "Nur dieses Gerät",
    addToLanFailed: "Das Gerät ist gespeichert, aber die Regel konnte nicht in die LAN-DNS-Rewrites übernommen werden: {error}",
    unreachable: "Nicht erreichbar",
    allowed: "Erlaubt",
    unnamedDevice: "Unbenanntes Gerät",
    reservedAddress: "Reservierte Adresse",
    reserved: "IP reserviert",
    internetState: "Internetstatus",
    standardAllowed: "Standard (erlaubt)",
    standardBlocked: "Standard (blockiert)",
    defaultWithState: "Standard aus „Netzwerk“ ({state})",
    internetFollows: "Folgt „Internetzugriff erlauben“ auf der Seite Netzwerk. Änderst du es dort, gilt es auch für dieses Gerät.",
    internetOwn: "Gilt nur für dieses Gerät, egal was auf der Seite Netzwerk eingestellt ist.",
    alwaysAllow: "Immer erlauben",
    alwaysBlock: "Immer blockieren",
    renameDevice: "Umbenennen oder Adresse reservieren",
    disconnectDevice: "Verbindung trennen",
    disconnectHint: "Das Gerät kann sich automatisch wieder verbinden.",
    disconnectText: "{device} wird getrennt. Es kann sich automatisch wieder verbinden.",
    disconnectAction: "Trennen",
    blockDeviceSetting: "Dieses Gerät sperren",
    blockDeviceHint: "Verhindert, dass sich das Gerät verbindet.",
    forgetDevice: "Gerät löschen?",
    forgetText: "Name, reservierte Adresse, Sperre und Einstellungen werden entfernt. Das Gerät erscheint bei einer neuen Verbindung wieder.",
    forget: "Löschen",
    agoTemplate: "vor {duration}",
    never: "nie",
    noSearchResults: "Kein Gerät entspricht der Suche.",
    noConnected: "Kein Gerät ist verbunden.",
    noBlocked: "Kein Gerät ist gesperrt.",
    noKnown: "Noch kein Gerät hat sich verbunden.",
    channel: "Kanal",
    bridgedTo: "über {network} auf {upstream} verbunden",
    up: "aktiv",
    deleteRule: "{domain} löschen",
    disconnected: "{device} getrennt",
    editHint: "Möglich: {range}. Leer = automatisch. Ein verbundenes Gerät verbindet sich dafür neu.",
    ipInvalid: "Gib eine vollständige IPv4-Adresse ein, z. B. {example}.",
    ipOutside: "Hier nicht möglich. Wähle eine Adresse aus {range}.",
    netmaskInvalid: "Das ist keine Netzmaske. Meist passt 255.255.255.0.",
    netmaskSmall: "Zu wenig Platz für Geräte. Möglich ist höchstens 255.255.255.248.",
    addressReservedByNetwork: "Diese Adresse steht für das Netz selbst. Nimm z. B. {example}.",
    rangeOrder: "Das Ende darf nicht vor dem Start liegen.",
    rangeIncludesRouter: "Der Bereich darf die Access-Point-Adresse {address} nicht enthalten.",
    rangeNeeded: "Im Bridge-Modus nötig: eine freie Adresse aus deinem Heimnetz, die dessen Router nicht selbst vergibt.",
    leaseInvalid: "Mindestens 1 Stunde, nur ganze Stunden.",
    reservedMismatch: "Die reservierte Adresse von {devices} passt nicht mehr zu diesem Netz. Ändere sie danach auf der Seite Geräte.",
    ipRouter: "Diese Adresse nutzt der WLAN-Router selbst. Wähle eine andere.",
    ipReserved: "Schon für {device} reserviert. Wähle eine andere.",
    ipInUse: "{device} nutzt diese Adresse gerade. Dieses Gerät bekommt sie eventuell erst, wenn sie frei ist.",
    enterRule: "Domain und Ziel-IP eingeben.",
    invalidDomain: "Gib eine gültige Domain ein, z. B. api.example.com.",
    invalidDnsIp: "Gib eine gültige IPv4-Adresse ein, z. B. 192.168.50.10.",
    addPendingRule: "Füge die DNS-Regel vor dem Speichern hinzu oder leere beide Felder.",
    duplicateRule: "Eine Regel für '{domain}' existiert bereits.",
    wifiPage: "WLAN",
    systemPage: "System",
    accessTitle: "Zugriff",
    accessHint: "Gilt für alle Geräte. Den Internetzugriff kannst du pro Gerät abweichend einstellen.",
    modeTitle: "Netzwerkmodus",
    addressesTitle: "Adressen",
    diagnosticsTitle: "DNS-Diagnose",
    transactionRestores: "Danach wird noch wiederhergestellt: {areas}.",
    transactionInterface: "Der Adapter aus der Sicherung ist hier nicht vorhanden, es wird ein anderer verwendet.",
    transactionChannel: "Der Kanal aus der Sicherung ist hier gerade nicht nutzbar: Er wird automatisch gewählt.",
    backup: "Sicherung",
    backupHint: "Sichert Geräte, DNS und Router-Einstellungen in einer Datei.",
    ofLimit: "von {limit}",
    ofAboutLimit: "von ca. {limit}",
    clientLimit: "So viele Geräte kann der WLAN-Adapter gleichzeitig bedienen",
    clientLimitReached: "Der WLAN-Adapter ist vermutlich voll. Weitere Geräte können sich eventuell nicht verbinden.",
    signalGood: "Gut",
    signalFair: "Ausreichend",
    signalWeak: "Schwach",
    siteTest: "Standort testen",
    siteTestHint: "Prüft in einer halben Minute, wie gut der Adapter die Geräte empfängt.",
    siteMeasure: "Testen",
    siteMeasuring: "Wird getestet … noch {seconds} s",
    siteNoSignal: "Von keinem verbundenen Gerät liegt ein Signal vor. Prüfe auf der Seite Geräte, ob das WLAN läuft.",
    siteAllGood: "Alle Geräte haben ein gutes Signal.",
    siteEnough: "Das Signal reicht für alle Geräte.",
    siteMostly: "Gutes Signal bei {count} von {total} Geräten, bei den übrigen reicht es.",
    siteSomeGood: "Gutes Signal bei {count} von {total} Geräten.",
    siteWeak: "Schwaches Signal: {devices}.",
    siteTips: "Das hilft oft: mindestens 50 cm Abstand zu Zigbee-Stick und Router, frei und erhöht aufstellen, Antenne senkrecht.",
    siteCompare: "Standorte vergleichen",
    siteNext: "Stell den Adapter um oder wechsle die Antenne, warte etwa eine Minute und teste noch einmal. Ein Saugroboter sollte jedes Mal in der Station stehen.",
    siteColumn: "Test {number}",
    siteBestTag: "Am besten",
    siteEqual: "Es gibt kaum einen Unterschied.",
    siteNothingCommon: "In diesen Tests kommt kein Gerät gemeinsam vor, deshalb lassen sie sich nicht vergleichen.",
    siteMissing: "Nicht jedes Gerät war bei jedem Test verbunden. Verglichen werden nur die, die es waren.",
    siteDetails: "Signal der einzelnen Geräte",
    siteClear: "Tests löschen",
    wizard: "Einrichtungsassistent",
    wizardHint: "Richtet das WLAN Schritt für Schritt ein.",
    wizardStart: "Starten",
    wizardProgress: "Schritt {step} von {count}: {title}",
    wizardRouter: "Router (empfohlen)",
    wizardRouterHint: "Die Geräte bekommen ein eigenes Netz, getrennt von deinem Heimnetz.",
    wizardBridge: "Bridge",
    wizardBridgeHint: "Die Geräte kommen in dein Heimnetz und erhalten Adressen daraus.",
    wizardRangeHint: "Freie Adressen aus deinem Heimnetz für die WLAN-Geräte. Dessen Router darf sie nicht selbst vergeben.",
    wizardRange: "DHCP-Bereich",
    wizardExample: "z. B. {address}",
    wizardBridgeAccess: "Im Bridge-Modus brauchen die Geräte meist beides: Internet und Heimnetz.",
    wizardSummary: "Übersicht",
    wizardTest: "Test",
    wizardLater: "Später",
    wizardBack: "Zurück",
    wizardNext: "Weiter",
    wizardRestore: "Stattdessen Sicherung wiederherstellen",
    wizardBandHint: "Viele IoT-Geräte können nur 2,4 GHz.",
    wizardApplyHint: "Das WLAN startet mit diesen Einstellungen. Danach bestätigst du, dass alles klappt.",
    wizardUnchanged: "Nichts geändert. Das WLAN läuft weiter wie bisher.",
    wizardApplying: "Das WLAN startet …",
    wizardTestText: "Das WLAN „{ssid}“ läuft. Verbinde ein Gerät damit und behalte die Einstellungen, wenn alles klappt.",
    showPassword: "Passwort anzeigen",
    hidePassword: "Passwort verbergen",
    downloadBackup: "Sicherung herunterladen",
    backupContents: "Die Datei enthält die Geräte mit ihren Regeln, die DNS-Einstellungen und die Router-Einstellungen.",
    includePassphrase: "WLAN-Passwort mitsichern",
    includePassphraseHint: "Es steht lesbar in der Datei: Bewahre sie sicher auf. Ohne Passwort bleibt beim Wiederherstellen das aktuelle.",
    download: "Herunterladen",
    backupDone: "Sicherung heruntergeladen.",
    restore: "Wiederherstellen",
    restoreTitle: "Sicherung wiederherstellen",
    restoreAbout: "Sicherung vom {date}, Version {version}",
    restoreAboutOld: "Ältere Sicherung: {file}",
    restoreHint: "Was du auswählst, wird ersetzt. Alles andere bleibt, wie es ist.",
    areaDevices: "Geräte und ihre DNS-Regeln",
    areaRewrites: "LAN-DNS-Rewrites",
    areaDns: "DNS-Server und Diagnose",
    areaRouter: "Router-Einstellungen",
    deviceCount: "Geräte in der Datei: {count}",
    ruleCount: "Regeln in der Datei: {count}",
    dnsAreaInfo: "DNS-Server für die WLAN-Geräte und Ziel der Diagnose",
    routerAreaInfo: "WLAN „{ssid}“, Zugriff und Adressen. Das WLAN startet neu, danach bestätigst du die Einstellungen.",
    routerAreaNoPassphrase: "Die Datei enthält kein WLAN-Passwort: Das aktuelle bleibt.",
    notInFile: "Nicht in dieser Datei",
    invalidBackup: "Die ausgewählte Datei ist keine gültige Wi-Fi-Router-Sicherung.",
    restoreFailed: "Es wurde nichts wiederhergestellt: {error}",
    restoreDone: "Wiederhergestellt: {areas}.",
    restoreCancelled: "Die Router-Einstellungen wurden nicht behalten, daher wurde nichts wiederhergestellt.",
    restoreRestFailed: "Die Router-Einstellungen sind wiederhergestellt, der Rest nicht: {error}",
    countryChanges: "Beim Anwenden dieser Seite ändert sich das WLAN-Land von {saved} zu {country}, wie in Home Assistant eingestellt.",
    adapterTitle: "WLAN-Adapter",
    adapterHint: "Sendet das IoT-WLAN aus: das interne WLAN deines Home-Assistant-Geräts oder z. B. ein USB-Stick.",
    wifiTitle: "WLAN-Netz",
    adapterNone: "Kein Adapter",
    adapterNoneText: "Kein WLAN-Adapter gefunden. Schließe einen an und suche dann erneut.",
    adapterChoose: "Adapter auswählen",
    adapterMissing: "Nicht gefunden",
    adapterMissingText: "Schließe ihn an und suche erneut, oder wähle einen anderen.",
    adapterOff: "Ausgeschaltet",
    adapterOffText: "Der Funk ist im System gesperrt.",
    adapterUnsuitable: "Nicht geeignet",
    adapterUnsuitableText: "Er kann kein eigenes WLAN aussenden. Wähle einen anderen.",
    adapterInUse: "Anderweitig genutzt",
    adapterInUseText: "Home Assistant ist darüber vermutlich mit deinem Netzwerk verbunden. Nutzt du ihn hier, kann diese Verbindung abbrechen.",
    adapterSuitable: "Geeignet",
    adapterSuitableText: "Er kann ein eigenes WLAN aussenden.",
    adapterLimited: "Eingeschränkt",
    adapterLimitedText: "Funktioniert, kann mit deiner Version von Home Assistant OS aber ausfallen. Ein USB-2-Anschluss hilft eventuell, und Version 19.0 behebt es voraussichtlich.",
    adapterUsb: "USB-Stick",
    adapterBuiltin: "Internes WLAN",
    adapterSilent: "Das WLAN ist vermutlich ausgefallen: Von keinem Gerät kommt mehr etwas an.",
    adapterSilentHint: "Oder alle Geräte wurden gleichzeitig ausgeschaltet. Hilft ein Neustart nicht, steck den USB-Stick neu ein oder wähle auf der Seite WLAN einen anderen Adapter. Die Ursache steht eventuell in Home Assistant unter Einstellungen → System → Protokolle → Host.",
    adapterGone: "Der WLAN-Adapter ist nicht angeschlossen.",
    adapterGoneHint: "Steck ihn wieder ein, dann startet das WLAN von selbst. Oder wähle auf der Seite WLAN einen anderen Adapter.",
    restartWifi: "WLAN neu starten",
    restartingWifi: "Startet neu …",
    wifiRestarted: "WLAN neu gestartet. Die Geräte verbinden sich von selbst wieder.",
    devicesBack: "{back} von {before} Geräten sind wieder verbunden.",
    devicesMissing: "Es fehlen: {names}.",
    adapterUnknown: "Unklar",
    adapterUnknownText: "Ob er geeignet ist, lässt sich nicht prüfen. Probiere ihn einfach aus: Klappt es nicht, gelten wieder die alten Einstellungen.",
  },
};

// The page Home Assistant shows this one in, or null when opened on its own
function homeAssistantDocument() {
  try {
    return window.parent !== window ? window.parent.document : null;
  } catch {
    return null;
  }
}

// Take over the colors, font and corners of Home Assistant's current theme, which
// can differ from the system's light or dark mode. style.css has its defaults.
const THEME_VARIABLES = [
  "--primary-color", "--text-primary-color", "--primary-text-color", "--secondary-text-color",
  "--primary-background-color", "--secondary-background-color", "--divider-color",
  "--app-header-background-color", "--app-header-text-color",
  "--input-fill-color", "--input-idle-line-color", "--input-hover-line-color",
  "--input-ink-color", "--input-label-ink-color",
  "--error-color", "--warning-color", "--success-color", "--info-color",
  "--ha-color-fill-primary-normal-resting", "--ha-color-fill-primary-normal-hover",
  "--ha-color-on-primary-normal", "--ha-color-fill-primary-loud-hover",
  "--ha-color-fill-danger-loud-resting", "--ha-color-on-danger-normal",
  "--ha-color-on-success-normal", "--ha-color-on-warning-normal", "--ha-card-border-radius", "--ha-font-family-body",
];

function applyTheme() {
  const home = homeAssistantDocument();
  if (!home) return;
  const theme = getComputedStyle(home.documentElement);
  const own = document.documentElement.style;
  const copy = (name, value) => (value ? own.setProperty(name, value) : own.removeProperty(name));
  for (const name of THEME_VARIABLES) copy(name, theme.getPropertyValue(name).trim());
  copy("--card-background-color", (theme.getPropertyValue("--ha-card-background")
    || theme.getPropertyValue("--card-background-color")).trim());
  const dark = home.querySelector("home-assistant")?.hass?.themes?.darkMode;
  own.colorScheme = dark === undefined ? "" : dark ? "dark" : "light";
}

function followTheme() {
  applyTheme();
  const home = homeAssistantDocument();
  if (!home) return;
  // Home Assistant sets its theme as the style of the page
  const observer = new MutationObserver(applyTheme);
  const observe = () => observer.observe(home.documentElement, { attributes: true, attributeFilter: ["style"] });
  observe();
  window.addEventListener("pagehide", () => observer.disconnect());
  window.addEventListener("pageshow", (event) => { if (event.persisted) { applyTheme(); observe(); } });
}
followTheme();

// Home Assistant keeps the edges of the screen free, such as the home bar of a
// phone, which leaves an empty strip below the tabs. Ask it to leave them to this
// page. Older versions don't, and keep the space themselves.
function useWholeScreen() {
  const home = homeAssistantDocument();
  if (!home) return;
  window.addEventListener("message", (event) => {
    if (event.source !== window.parent || event.data?.type !== "home-assistant/properties") return;
    const frame = window.frameElement;
    const own = frame?.classList.contains("handle-safe-area");
    for (const side of ["top", "right", "bottom", "left"]) {
      // Home Assistant's own bar is above the page on a phone
      const covered = side === "top" && frame?.getBoundingClientRect().top > 0;
      const inset = own && !covered ? parseFloat(event.data.safeAreaInsets?.[side]) : 0;
      document.documentElement.style.setProperty(`--safe-${side}`, `${inset || 0}px`);
    }
  });
  window.parent.postMessage({ type: "home-assistant/subscribe-properties", handleSafeArea: true }, location.origin);
}
useWholeScreen();

// The language of the Home Assistant user: German, or English for all others
function detectLanguage() {
  let detected = homeAssistantDocument()?.documentElement.lang;
  if (!detected) {
    try {
      detected = JSON.parse(localStorage.getItem("selectedLanguage"));
    } catch { /* not set by Home Assistant */ }
  }
  return /^de([-_]|$)/i.test(detected || navigator.language) ? "de" : "en";
}

// The country in Home Assistant's general settings, or "" when it isn't known
function detectCountry() {
  try {
    const { country } = homeAssistantDocument().querySelector("home-assistant").hass.config;
    return countryCodes?.includes(country) ? country : "";
  } catch {
    return "";
  }
}

let language = detectLanguage();

function t(key, values = {}) {
  let text = TRANSLATIONS[language][key] || TRANSLATIONS.en[key] || key;
  for (const [name, value] of Object.entries(values)) {
    text = text.replaceAll(`{${name}}`, value);
  }
  return text;
}

// The button next to a password field
function showPassword(button, show) {
  button.parentElement.querySelector("input").type = show ? "text" : "password";
  button.replaceChildren(icon(show ? "hide" : "show"));
  button.title = t(show ? "hidePassword" : "showPassword");
  button.setAttribute("aria-label", button.title);
}

for (const button of document.querySelectorAll(".show-password")) {
  button.addEventListener("click", () =>
    showPassword(button, button.parentElement.querySelector("input").type === "password"));
}

function applyTranslations() {
  for (const button of document.querySelectorAll(".show-password")) {
    showPassword(button, button.parentElement.querySelector("input").type === "text");
  }
  document.documentElement.lang = language;
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    node.textContent = t(node.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
    node.placeholder = t(node.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
    node.setAttribute("aria-label", t(node.dataset.i18nAria));
    if (node.id === "refresh-adapters") node.title = t(node.dataset.i18nAria);
  });
  document.querySelectorAll(".router-field").forEach((wrapper) => {
    const label = wrapper.querySelector("label [data-i18n]");
    const button = wrapper.querySelector(".router-field-info-button");
    if (label && button) button.setAttribute("aria-label", `${label.textContent} – Info`);
  });
  document.querySelectorAll("[data-help]").forEach((node) => {
    node.textContent = ROUTER_FIELD_HELP[language][node.dataset.help];
  });
  if (state) renderInternetChoice();
}
const ICONS = {
  edit: "M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25M20.71 7.04a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z",
  kick: "M16 17v-3H9v-4h7V7l5 5-5 5M14 2a2 2 0 0 1 2 2v2h-2V4H5v16h9v-2h2v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9z",
  block: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20M4 12a8 8 0 0 1 12.9-6.32L5.68 16.9A7.95 7.95 0 0 1 4 12m8 8a7.95 7.95 0 0 1-4.9-1.68L18.32 7.1A8 8 0 0 1 12 20z",
  unblock: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m-2 15-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z",
  info: "M11,18H13V16H11V18M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,20C7.59,20 4,16.41 4,12C4,7.59 7.59,4 12,4C16.41,4 20,7.59 20,12C20,16.41 16.41,20 12,20M12,6A4,4 0 0,0 8,10H10A2,2 0 0,1 12,8A2,2 0 0,1 14,10C14,12 11,11.75 11,15H13C13,12.75 16,12.5 16,10A4,4 0 0,0 12,6Z",
  warning: "M12,2L1,21H23M12,6L19.53,19H4.47M11,10V14H13V10M11,16V18H13V16",
  show: "M12,9A3,3 0 0,0 9,12A3,3 0 0,0 12,15A3,3 0 0,0 15,12A3,3 0 0,0 12,9M12,17A5,5 0 0,1 7,12A5,5 0 0,1 12,7A5,5 0 0,1 17,12A5,5 0 0,1 12,17M12,4.5C7,4.5 2.73,7.61 1,12C2.73,16.39 7,19.5 12,19.5C17,19.5 21.27,16.39 23,12C21.27,7.61 17,4.5 12,4.5Z",
  hide: "M11.83,9L15,12.16C15,12.11 15,12.05 15,12A3,3 0 0,0 12,9C11.94,9 11.89,9 11.83,9M7.53,9.8L9.08,11.35C9.03,11.56 9,11.77 9,12A3,3 0 0,0 12,15C12.22,15 12.44,14.97 12.65,14.92L14.2,16.47C13.53,16.8 12.79,17 12,17A5,5 0 0,1 7,12C7,11.21 7.2,10.47 7.53,9.8M2,4.27L4.28,6.55L4.73,7C3.08,8.3 1.78,10 1,12C2.73,16.39 7,19.5 12,19.5C13.55,19.5 15.03,19.2 16.38,18.66L16.81,19.08L19.73,22L21,20.73L3.27,3M12,7A5,5 0 0,1 17,12C17,12.64 16.87,13.26 16.64,13.82L19.57,16.75C21.07,15.5 22.27,13.86 23,12C21.27,7.61 17,4.5 12,4.5C10.6,4.5 9.26,4.75 8,5.2L10.17,7.35C10.74,7.13 11.35,7 12,7Z",
  forget: "M19 4h-3.5l-1-1h-5l-1 1H5v2h14M6 19a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V7H6v12z",
};

let state = null;
let filter = "online";
let editing = null;
let dnsSettings = { dns_servers: [], lan_dns_rewrites: [] };
let dnsRuntime = null;
let lanDnsEditIndex = null;
let iotDnsDirty = false;
let lanDnsDirty = false;
let diagnosticDirty = false;
let wifiDnsMode = "default";
let customDnsDraft = [];
let dnsRefreshError = false;
let adapterInventory = [];
let currentSettings = null;
let settingsTransaction = null;
// The forms with changes that aren't applied yet: kept, whatever happens to the others
const editedForms = new Set();
let countryCodes = null;
let channelAvailability = null;
let channelRequest = 0;

// Formatting

function duration(seconds) {
  if (seconds == null) return "";
  const d = Math.floor(seconds / 86400), h = Math.floor(seconds % 86400 / 3600), m = Math.floor(seconds % 3600 / 60);
  if (d) return `${d} d ${h} h`;
  if (h) return `${h} h ${m} ${language === "de" ? "Min." : "min"}`;
  if (m) return `${m} ${language === "de" ? "Min." : "min"}`;
  return `${Math.floor(seconds)} s`;
}

function ago(timestamp) {
  if (!timestamp || !state) return t("never");
  return t("agoTemplate", { duration: duration(Math.max(0, state.now - timestamp)) });
}

function bytes(n) {
  if (n == null) return "–";
  const units = ["B", "kB", "MB", "GB", "TB"];
  let i = 0;
  while (n >= 1000 && i < units.length - 1) { n /= 1000; i++; }
  return `${n.toFixed(n < 10 && i ? 1 : 0)} ${units[i]}`;
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value !== false && value != null) node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children) if (child != null) node.append(child);
  return node;
}

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", ICONS[name]);
  svg.append(path);
  return svg;
}

function iconButton(name, label, onclick, extra = "") {
  return el("button", { class: `icon-btn ${extra}`, title: label, "aria-label": label, onclick }, icon(name));
}

function signalQuality(dbm) {
  return dbm >= -65 ? "signalGood" : dbm >= -75 ? "signalFair" : "signalWeak";
}

function signalBars(dbm) {
  if (dbm == null) return null;
  const level = dbm >= -55 ? 4 : dbm >= -65 ? 3 : dbm >= -75 ? 2 : 1;
  const bars = el("span", { class: `bars${level <= 2 ? " weak" : ""}`, "aria-hidden": "true" });
  for (let i = 1; i <= 4; i++) bars.append(el("i", { class: i <= level ? "lit" : "" }));
  return el("span", { class: "num" }, bars, `${dbm} dBm · ${t(signalQuality(dbm))}`);
}

// "192.168.50.100 – 200", or both in full when more than the last number differs
function addressRange([first, last]) {
  const prefix = first.slice(0, first.lastIndexOf(".") + 1);
  return `${first} – ${last.startsWith(prefix) ? last.slice(prefix.length) : last}`;
}

// Rendering

function render() {
  const ap = state.ap;
  $("ssid").textContent = ap.ssid;
  document.title = `${ap.ssid} · Wi-Fi Router`;
  const meta = $("meta");
  meta.hidden = !access?.admin;
  if (access?.admin) meta.replaceChildren(...[
    el("span", { text: [ap.interface, ap.country, `${ap.band} GHz`,
      ap.channel ? `${t("channel")} ${ap.channel}` : ""].filter(Boolean).join(" · ") }),
    el("span", { text: ap.mode === "bridge"
      ? t("bridgedTo", { network: ap.network, upstream: ap.upstream }) : ap.address }),
    el("span", { text: `DHCP ${addressRange(ap.dhcp_range)}` }),
    ap.started_at && ap.running ? el("span", { text: `${t("up")} ${duration(state.now - ap.started_at)}` }) : null,
  ].filter(Boolean));
  showStatus(ap.running ? "running" : "stopped", ap.running ? "ok" : "bad");
  $("adapter-gone").hidden = !ap.adapter_missing;
  $("adapter-gone-hint").hidden = !access?.admin;
  $("error").hidden = !ap.error || Boolean(ap.adapter_missing);
  $("error").textContent = ap.error || "";

  const limit = ap.running && ap.client_limit;
  const online = state.counts.online;
  // More than an estimated limit shows that it is wrong
  const limited = limit && online <= limit.count;
  $("count-online").replaceChildren(String(online), ...(limited
    ? [" ", el("small", { text: t(limit.exact ? "ofLimit" : "ofAboutLimit", { limit: limit.count }) })] : []));
  $("count-online").title = limited ? t("clientLimit") : "";
  $("count-online").classList.toggle("full", Boolean(limited && online >= limit.count - 1));
  $("silent-note").hidden = !(ap.running && ap.silent);
  $("silent-admin").hidden = !access?.admin || Boolean(settingsTransaction);
  $("client-limit-note").hidden = !(limited && online === limit.count) || !$("silent-note").hidden;
  $("count-known").textContent = state.counts.known;
  $("count-blocked").textContent = state.counts.blocked;
  for (const [id, on] of [["policy-internet", ap.client_internet], ["policy-lan", ap.client_lan]]) {
    $(id).textContent = on ? t("allowed") : t("blocked");
    $(id).className = `value small ${on ? "on" : "off"}`;
  }

  const query = $("search").value.trim().toLowerCase();
  const rows = state.clients.filter((c) => {
    if (filter === "online" && !c.online) return false;
    if (filter === "blocked" && !c.blocked) return false;
    if (!query) return true;
    return [c.name, c.hostname, c.ip, c.mac].some((v) => (v || "").toLowerCase().includes(query));
  });
  $("rows").replaceChildren(...rows.map(row));
  const empty = $("empty");
  empty.hidden = rows.length > 0;
  empty.textContent = query ? t("noSearchResults")
    : filter === "online" ? t("noConnected")
    : filter === "blocked" ? t("noBlocked") : t("noKnown");
}

function row(c) {
  const classes = [c.online ? "online" : "offline", c.blocked ? "blocked" : ""].join(" ");
  const name = el("div", { class: "name" }, c.name || t("unnamedDevice"));
  if (c.blocked) name.append(el("span", { class: "tag bad", text: t("deviceBlocked") }));
  const secondary = [c.custom_name && c.hostname && c.hostname !== c.custom_name ? c.hostname : null, c.mac]
    .filter(Boolean).join(" · ");
  const device = el("div", { class: "device" }, el("span", { class: "dot" }),
    el("div", {}, name, el("div", { class: "sub mono", text: secondary })));

  const ip = el("span", { class: "mono", text: c.ip || "–" });
  const ipCell = el("td", { "data-label": "IP" }, ip);
  if (c.reserved_ip) ipCell.append(el("span", {
    class: "tag", title: t("reservedAddress"), text: t("reserved"),
  }));
  if (c.dns === "rewrite" && c.dns_rules?.length) {
    ipCell.append(el("span", {
      class: "tag", title: t("dnsRewriteRules"), text: t("dnsRewrite"),
    }));
  }
  const internetState = c.internet === "allow"
    ? { label: t("alwaysAllow"), className: "ok" }
    : c.internet === "deny"
      ? { label: t("alwaysBlock"), className: "bad" }
      : {
          label: state.ap.client_internet ? t("standardAllowed") : t("standardBlocked"),
          className: state.ap.client_internet ? "ok" : "bad",
        };
  const connected = c.online ? duration(c.connected_time) : ago(c.last_seen);
  const traffic = c.online ? `↓ ${bytes(c.tx_bytes)}  ↑ ${bytes(c.rx_bytes)}` : "";

  const actions = !access?.admin ? el("td", { class: "actions" }) : el("td", { class: "actions" },
    !c.online ? iconButton("forget", t("forget"), () => confirmAction(t("forgetDevice"),
      t("forgetText"), t("forget"), () => forget(c)), "danger") : null,
    iconButton("edit", t("renameDevice"), () => openEdit(c)),
  );

  return el("tr", { class: classes },
    el("td", { class: "c-device" }, device),
    ipCell,
    el("td", { "data-label": t("signal") }, c.online ? signalBars(c.signal) : null),
    el("td", { class: "num", "data-label": t(c.online ? "connected" : "lastConnected"), text: connected }),
    el("td", { class: "num", "data-label": c.online ? t("traffic") : "", text: traffic }),
    el("td", { class: "internet-cell", "data-label": t("internet") }, el("span", {
      class: "internet-status",
      title: t("internetState"),
    }, el("span", { class: `tag ${internetState.className}`, text: internetState.label }))),
    actions);
}

// API

async function api(method, path, body) {
  const response = await fetch(path, {
    method, headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.error || `${response.status} ${response.statusText}`);
    error.responseData = data;
    throw error;
  }
  return data;
}

// {admin, verified}: only administrators may change anything. The server
// enforces it; this only hides what the user can't use.
let access = null;

async function loadAccess() {
  access = await api("GET", "api/access");
  $("page-nav").hidden = !access.admin;
  $("access-note").hidden = access.verified;
  if (access.admin) refreshTransaction();
}

// The devices of the last successful refresh, shown until the first one of this
// visit is done. Only what every user may see: browsers can be shared.
const DEVICES_CACHE = "wifi-router-devices";
const CACHED_AP_FIELDS = ["ssid", "running", "client_internet", "client_lan", "client_limit"];

function saveDevices() {
  const pick = ([key]) => CACHED_AP_FIELDS.includes(key);
  try {
    localStorage.setItem(DEVICES_CACHE, JSON.stringify({
      ap: Object.fromEntries(Object.entries(state.ap).filter(pick)),
      counts: state.counts, now: state.now,
      clients: state.clients.map(({ dns, dns_rules, ...client }) => client),
    }));
  } catch { /* storage is full or turned off */ }
}

function showSavedDevices() {
  try {
    const saved = JSON.parse(localStorage.getItem(DEVICES_CACHE));
    if (!saved) return;
    state = saved;
    render();
  } catch {
    state = null;
    localStorage.removeItem(DEVICES_CACHE);
  }
}

function showStatus(key, className) {
  $("status").textContent = t(key);
  $("status").className = `pill ${className}`;
}

let refreshed = false;
let refreshId = 0;
let refreshesRunning = 0;

async function refresh() {
  const id = ++refreshId;
  const busy = () => showStatus("refreshing", "busy");
  // Later on, only when it takes a while: not a flicker every 5 s
  const timer = refreshed ? setTimeout(busy, 500) : busy();
  refreshesRunning++;
  try {
    if (!access?.verified) await loadAccess();
    const result = await api("GET", "api/state");
    // A newer refresh, e.g. after a change, is on its way
    if (id !== refreshId) return;
    state = result;
    refreshed = true;
    render();
    saveDevices();
    if (!$("network-page").hidden) renderDnsGateway();
  } catch {
    if (id !== refreshId) return;
    refreshed = true;
    showStatus("unreachable", "bad");
  } finally {
    clearTimeout(timer);
    refreshesRunning--;
  }
}

function toast(message) {
  const t = $("toast");
  t.textContent = message;
  t.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { t.hidden = true; }, 4000);
}

async function update(c, changes) {
  try {
    await api("POST", `api/clients/${c.mac}`, changes);
    await refresh();
    return true;
  } catch (err) {
    toast(err.message);
    await refresh();
    return err;
  }
}

async function refreshDns() {
  try {
    dnsRuntime = await api("GET", "api/dns");
    if (!iotDnsDirty) {
      dnsSettings.dns_servers = [...dnsRuntime.settings.dns_servers];
      customDnsDraft = [...dnsSettings.dns_servers];
      wifiDnsMode = customDnsDraft.length ? "custom" : "default";
    }
    if (!lanDnsDirty) {
      dnsSettings.lan_dns_rewrites =
        dnsRuntime.settings.lan_dns_rewrites.map((rule) => ({ ...rule }));
    }
    if (dnsRefreshError) $("iot-dns-error").hidden = true;
    dnsRefreshError = false;
    renderDns();
  } catch (err) {
    dnsRuntime = null;
    renderDns();
    dnsRefreshError = true;
    $("iot-dns-error").textContent = err.message;
    $("iot-dns-error").hidden = false;
  }
}

async function refreshAdapters() {
  const button = $("refresh-adapters");
  const error = $("adapter-error");
  button.disabled = true;
  error.hidden = true;
  try {
    const result = await api("GET", "api/adapters");
    renderAdapters(result);
    refreshChannels();
  } catch (err) {
    error.textContent = err.message;
    error.hidden = false;
  } finally {
    button.disabled = false;
  }
}

// What an adapter's state means for the user: [name, color], or null for the
// running one, as the top of the page shows that
function adapterState(adapter) {
  if (!adapter.recognized) return ["adapterMissing", "bad"];
  if (!adapter.available) return ["adapterOff", "bad"];
  if (adapter.ap_mode_supported === false) return ["adapterUnsuitable", "bad"];
  // While it is the access point, it has the app's own address
  if (adapter.host_connection_reasons.some((reason) => reason === "default_route"
      || (reason === "host_address" && !adapter.usable))) return ["adapterInUse", "bad"];
  if (adapter.usable) return null;
  if (adapter.unreliable) return ["adapterLimited", "warn"];
  return adapter.ap_mode_supported ? ["adapterSuitable", "ok"] : ["adapterUnknown", ""];
}

// E.g. "USB stick RTL8812BU (wlan1)"
function adapterName(name) {
  const { kind, chip } = adapterInventory.find((adapter) => adapter.name === name) || {};
  const label = [kind && t(kind === "usb" ? "adapterUsb" : "adapterBuiltin"), chip].filter(Boolean).join(" ");
  return label ? `${label} (${name})` : name;
}

function renderAdapterStatus(select = $("setting-interface"), target = $("adapter-status")) {
  const adapter = adapterInventory.find(({ name }) => name === select.value);
  const status = adapter ? adapterState(adapter)
    : adapterInventory.length ? null : ["adapterNone", "bad"];
  target.hidden = !status;
  if (!status) return;
  const [name, color] = status;
  target.replaceChildren(
    el("span", { class: `tag ${color}`, text: t(name) }),
    el("span", { text: t(`${name}Text`) }));
}

function renderAdapters(result) {
  adapterInventory = result.interfaces || [];
  const error = $("adapter-error");
  error.hidden = !result.error;
  if (result.error) error.textContent = t("adapterInspectError", { error: result.error });
  const select = $("setting-interface");
  const selected = (editedForms.has($("wifi-form")) && select.value)
    || currentSettings?.interface || select.value;
  select.replaceChildren(
    ...(adapterInventory.some(({ name }) => name === selected) ? []
      : [el("option", { value: "", text: t(adapterInventory.length ? "adapterChoose" : "adapterNone") })]),
    ...adapterInventory.map((adapter) => {
      const status = adapterState(adapter);
      return el("option", {
        value: adapter.name,
        text: [adapterName(adapter.name), status && t(status[0])].filter(Boolean).join(" – "),
        disabled: !adapter.available,
      });
    }));
  select.value = adapterInventory.some(({ name }) => name === selected) ? selected : "";
  renderAdapterStatus();
}

function settingsForms() {
  return [$("wifi-form"), $("access-form"), $("network-form")];
}

function showSettingsError(message, forms = settingsForms()) {
  for (const form of forms) {
    const error = form.querySelector(".settings-error");
    error.textContent = message;
    error.hidden = !message;
  }
}

// A change can await confirmation when the page opens
async function refreshTransaction() {
  try {
    const result = await api("GET", "api/settings");
    currentSettings = result.settings;
    if (result.transaction) renderSettingsTransaction(result);
    offerWizard();
  } catch { /* the settings show the error */ }
}

async function refreshRouterSettings() {
  try {
    if (!countryCodes) {
      const countries = await api("GET", "api/countries");
      countryCodes = countries.countries;
      renderCountries();
    }
    const result = await api("GET", "api/settings");
    currentSettings = result.settings;
    try {
      uplinks = await api("GET", "api/uplinks");
    } catch {
      uplinks = { interfaces: [], automatic: null }; // the saved one can still be kept
    }
    renderUplinks();
    showSettingsError("");
    fillRouterSettings(currentSettings);
    renderSettingsTransaction(result);
    const adapters = await api("GET", "api/adapters");
    renderAdapters(adapters);
    refreshChannels();
  } catch (err) {
    showSettingsError(err.message);
    await refreshAdapters();
  }
}

let uplinks = { interfaces: [], automatic: null };

function renderUplinks(selected = $("network-form").elements.upstream_interface.value) {
  const { interfaces, automatic } = uplinks;
  const option = (value, note) => el("option", { value, text: note ? `${value} – ${note}` : value });
  const field = $("network-form").elements.upstream_interface;
  field.replaceChildren(
    el("option", { value: "", text: t("uplinkAutomatic") + (automatic ? `: ${automatic}` : "") }),
    ...interfaces.map(({ name, address }) => option(name, address)));
  if (selected && !interfaces.some(({ name }) => name === selected)) {
    field.append(option(selected, interfaces.length ? t("uplinkMissing") : ""));
  }
  field.value = selected;
}

function countryName(code) {
  const names = code && typeof Intl.DisplayNames === "function"
    ? new Intl.DisplayNames([language], { type: "region" }) : null;
  return names?.of(code) || code || "";
}

function renderCountries() {
  const field = $("wifi-form").elements.country_select;
  const selected = field.value;
  const options = countryCodes.map((code) => ({
    code, label: `${countryName(code)} (${code})`,
  })).sort((a, b) => a.label.localeCompare(b.label, language));
  field.replaceChildren(el("option", { value: "", text: t("selectCountry") }),
    ...options.map(({ code, label }) => el("option", { value: code, text: label })));
  field.value = selected;
}

function renderChannelOptions() {
  const form = $("wifi-form");
  for (const [band, name] of [["2.4", "channel_24"], ["5", "channel_5"]]) {
    const field = form.elements[name];
    const current = field.value;
    for (const option of field.options) {
      if (option.value === "auto") continue;
      const available = channelAvailability?.[band]?.includes(Number(option.value)) || false;
      option.hidden = !available && option.value !== current;
      option.disabled = !available;
      option.textContent = !available && option.value === current
        ? `${option.value} – ${t("channelUnavailable")}` : option.value;
    }
    field.value = current;
    const invalid = current !== "auto" && !channelAvailability?.[band]?.includes(Number(current));
    field.setCustomValidity(invalid && form.elements.band.value === band
      ? t("chooseAvailableChannel") : "");
  }
}

async function refreshChannels() {
  const request = ++channelRequest;
  const form = $("wifi-form");
  channelAvailability = null;
  renderChannelOptions();
  const country = form.elements.country_select.value;
  const adapter = form.elements.interface.value;
  if (!country || !adapter) return;
  try {
    const params = new URLSearchParams({ interface: adapter, country });
    const result = await api("GET", `api/channels?${params}`);
    if (request !== channelRequest) return;
    channelAvailability = result.channels;
  } catch {
    // Only Auto can be chosen then, as when the adapter doesn't report its channels
    if (request !== channelRequest) return;
  }
  renderChannelOptions();
}

function fillRouterSettings(settings) {
  for (const form of settingsForms()) {
    if (editedForms.has(form)) continue;
    for (const [key, value] of Object.entries(settings)) {
      const field = form.elements.namedItem(key);
      if (!field) continue;
      if (field.type === "checkbox") field.checked = Boolean(value);
      else if (Array.isArray(value)) field.value = value.join("\n");
      else if (key === "upstream_interface") renderUplinks(value || "");
      else if (key === "country_select" && typeof value === "string") {
        const saved = value.match(/^([A-Z]{2})(?: \(|$)/)?.[1];
        const detected = detectCountry();
        field.value = detected || saved || "";
        $("country-changes").hidden = !saved || !detected || saved === detected;
        $("country-changes").textContent = t("countryChanges", {
          saved: countryName(saved), country: countryName(detected),
        });
      } else field.value = value ?? "";
    }
    if (form === $("network-form")) {
      showAutomaticRange();
      checkNetwork();
    }
  }
  updateRouterFields();
}

// The DHCP range the app uses when none is set: default_dhcp_range() in config.py
function automaticRange(address, netmask) {
  const number = (ip) => (/^\d{1,3}(\.\d{1,3}){3}$/.test(ip) && ip.split(".").every((n) => n < 256)
    ? ip.split(".").reduce((sum, n) => sum * 256 + Number(n), 0) : NaN);
  const ip = number(address);
  const size = 2 ** 32 - number(netmask);
  if (Number.isNaN(ip) || size < 8 || !Number.isInteger(Math.log2(size))) return null;
  const network = ip - (ip % size);
  let [start, end] = size >= 256 ? [network + 100, network + 200]
    : [network + size / 2, network + size - 2];
  if (start <= ip && ip <= end) start = ip + 1;
  return [start, end].map((n) => [24, 16, 8, 0].map((bit) => Math.floor(n / 2 ** bit) % 256).join("."));
}

// Show the automatic range instead of empty fields, following the router's
// address. Bridge mode has none: there it must fit the home network.
function showAutomaticRange() {
  const { mode, address, netmask, dhcp_start: start, dhcp_end: end } = $("network-form").elements;
  const range = mode.value === "bridge" ? ["", ""]
    : automaticRange(address.value.trim(), netmask.value.trim());
  if (!range) return;
  [start, end].forEach((field, i) => {
    if (!field.value.trim() || field.value.trim() === field.dataset.automatic) field.value = range[i];
    field.dataset.automatic = range[i];
  });
}

const ipNumber = (ip) => ip.split(".").reduce((sum, n) => sum * 256 + Number(n), 0);
const ipText = (n) => [24, 16, 8, 0].map((bit) => Math.floor(n / 2 ** bit) % 256).join(".");

// What is wrong with the network, as {field: message}: like parse() in config.py,
// which has the final say
function networkErrors(value) {
  const errors = {};
  if (!/^[1-9]\d*$/.test(value.lease_hours)) errors.lease_hours = t("leaseInvalid");
  const invalid = (name, example) => {
    if (!validIpv4(value[name])) errors[name] = t("ipInvalid", { example });
    return Boolean(errors[name]);
  };
  const bridge = value.mode === "bridge";
  let inNetwork = () => true;
  if (bridge) {
    for (const name of ["dhcp_start", "dhcp_end"]) if (!value[name]) errors[name] = t("rangeNeeded");
  } else {
    const size = validIpv4(value.netmask) ? 2 ** 32 - ipNumber(value.netmask) : 0;
    if (!Number.isInteger(Math.log2(size))) errors.netmask = t("netmaskInvalid");
    else if (size < 8) errors.netmask = t("netmaskSmall");
    if (invalid("address", "192.168.50.1") || errors.netmask) return errors;
    const ip = ipNumber(value.address);
    const network = ip - (ip % size);
    const [first, last] = [network + 1, network + size - 2];
    if (ip < first || ip > last) {
      errors.address = t("addressReservedByNetwork", { example: ipText(first) });
      return errors;
    }
    inNetwork = (address) => ipNumber(address) >= first && ipNumber(address) <= last;
    for (const name of ["dhcp_start", "dhcp_end"]) {
      if (!value[name] || invalid(name, ipText(network + size / 2)) || inNetwork(value[name])) continue;
      errors[name] = t("ipOutside", { range: addressRange([ipText(first), ipText(last)]) });
    }
  }
  const automatic = bridge ? [] : automaticRange(value.address, value.netmask);
  const start = value.dhcp_start || automatic[0];
  const end = value.dhcp_end || automatic[1];
  if (bridge) for (const name of ["dhcp_start", "dhcp_end"]) if (value[name]) invalid(name, "192.168.1.230");
  if (errors.dhcp_start || errors.dhcp_end) return errors;
  if (ipNumber(start) > ipNumber(end)) errors.dhcp_end = t("rangeOrder");
  else if (!bridge && ipNumber(start) <= ipNumber(value.address) && ipNumber(value.address) <= ipNumber(end)) {
    errors.dhcp_start = t("rangeIncludesRouter", { address: value.address });
  }
  return errors;
}

const CHECKED_NETWORK_FIELDS = ["address", "netmask", "dhcp_start", "dhcp_end", "lease_hours"];

// Shows the errors below their fields. Returns the first field with one.
function checkNetwork() {
  const form = $("network-form");
  const value = { mode: form.elements.mode.value };
  for (const name of CHECKED_NETWORK_FIELDS) value[name] = form.elements[name].value.trim();
  const errors = networkErrors(value);
  for (const name of CHECKED_NETWORK_FIELDS) {
    const field = form.elements[name];
    field.setAttribute("aria-invalid", String(Boolean(errors[name])));
    const wrapper = field.closest(".router-field");
    let message = wrapper.querySelector(".form-error");
    if (!message) wrapper.append(message = el("p", { class: "form-error", role: "alert" }));
    message.textContent = errors[name] || "";
    message.hidden = !errors[name];
  }
  const lost = Object.keys(errors).length ? [] : lostReservations(value);
  $("network-reserved").hidden = !lost.length;
  $("network-reserved").textContent = t("reservedMismatch", {
    devices: lost.map((c) => c.name || c.mac).join(", "),
  });
  const first = CHECKED_NETWORK_FIELDS.find((name) => errors[name]);
  return first && form.elements[first];
}

// The devices whose reserved address doesn't fit the network
function lostReservations(value) {
  let first = ipNumber(value.dhcp_start || "0.0.0.0");
  let last = ipNumber(value.dhcp_end || "0.0.0.0");
  if (value.mode !== "bridge") {
    const size = 2 ** 32 - ipNumber(value.netmask);
    const ip = ipNumber(value.address);
    [first, last] = [ip - (ip % size) + 1, ip - (ip % size) + size - 2];
  }
  return (state?.clients || []).filter(({ reserved_ip: ip }) => ip
    && (ipNumber(ip) < first || ipNumber(ip) > last
      || (value.mode !== "bridge" && ip === value.address)));
}

function updateRouterFields() {
  const band = $("wifi-form").elements.band.value;
  const mode = $("network-form").elements.mode.value;
  for (const wrapper of document.querySelectorAll(".router-field")) {
    const label = wrapper.querySelector("label");
    const visible = (!label.dataset.mode || label.dataset.mode === mode)
      && (!label.dataset.band || label.dataset.band === band)
      // Only asked for when Home Assistant doesn't know it
      && (label.dataset.unknown !== "country" || !detectCountry());
    wrapper.hidden = !visible;
    for (const field of label.querySelectorAll("[data-required-when-visible]")) {
      field.required = visible;
    }
  }
  renderChannelOptions();
}

const ROUTER_FIELD_HELP = {
  en: {
    ssid: "Network name shown to devices; up to 32 UTF-8 bytes.",
    passphrase: "Wi-Fi password: 8–63 printable ASCII characters or 64 hexadecimal digits.",
    band: "Select the Wi-Fi frequency band. The adapter must support it.",
    mode: "Router creates a separate network; bridge uses a reserved range in the home network.",
    channel_24: "Select a 2.4 GHz channel or Auto. Hardware and the rules of your country limit availability. Only Auto is offered while the adapter doesn't report which channels it may use.",
    channel_5: "Select a 5 GHz channel or Auto. Hardware and the rules of your country limit availability. Only Auto is offered while the adapter doesn't report which channels it may use.",
    country_select: "Choose the country where the adapter operates. An incorrect country can prevent operation.",
    address: "Gateway IPv4 address of the separate router-mode network.",
    netmask: "IPv4 netmask of the separate router-mode network.",
    dhcp_start: "First DHCP address. Set automatically to match the router's address until you change it. In bridge mode, reserve a range outside the LAN DHCP pool.",
    dhcp_end: "Last DHCP address. Set automatically to match the router's address until you change it. In bridge mode, use an unused address in the home network.",
    lease_hours: "How long a DHCP lease is valid, in hours; at least 1.",
    upstream_interface: "The network port of your Home Assistant host through which the Wi-Fi devices reach the home network and the internet. Automatic uses the one Home Assistant itself uses. Only choose another one if the host has several connections and the wrong one is used.",
    client_internet: "Allow clients to reach the internet unless overridden per device.",
    client_lan: "Allow clients to initiate connections to the home network.",
    client_isolation: "Prevent Wi-Fi clients from communicating directly with one another.",
    zigbee_channel: "Optional Zigbee channel 11–26 considered when choosing a 2.4 GHz channel automatically.",
    device_trackers: "Publish device trackers through Home Assistant MQTT discovery.",
    hostapd_options: "Additional hostapd configuration lines, in order. Incorrect options can prevent startup.",
    dnsmasq_options: "Additional dnsmasq configuration lines, in order. Incorrect options can prevent startup.",
    log_level: "Minimum severity of messages written to the app log.",
  },
  de: {
    ssid: "Für Geräte sichtbarer WLAN-Name; höchstens 32 UTF-8-Bytes.",
    passphrase: "WLAN-Passwort: 8–63 druckbare ASCII-Zeichen oder 64 Hexadezimalzeichen.",
    band: "WLAN-Frequenzband auswählen. Der Adapter muss es unterstützen.",
    mode: "Router erstellt ein eigenes Netz; Bridge nutzt einen reservierten Bereich im Heimnetz.",
    channel_24: "2,4-GHz-Kanal oder Auto. Hardware und die Regeln deines Landes begrenzen die Auswahl. Meldet der Adapter nicht, welche Kanäle er nutzen darf, steht nur Auto zur Wahl.",
    channel_5: "5-GHz-Kanal oder Auto. Hardware und die Regeln deines Landes begrenzen die Auswahl. Meldet der Adapter nicht, welche Kanäle er nutzen darf, steht nur Auto zur Wahl.",
    country_select: "Land auswählen, in dem der Adapter betrieben wird. Ein falsches Land kann den Betrieb verhindern.",
    address: "IPv4-Gateway-Adresse des getrennten Netzwerks im Router-Modus.",
    netmask: "IPv4-Netzmaske des getrennten Netzwerks im Router-Modus.",
    dhcp_start: "Erste DHCP-Adresse. Passt sich automatisch der Router-Adresse an, bis du sie änderst. Im Bridge-Modus einen Bereich außerhalb des LAN-DHCP-Pools reservieren.",
    dhcp_end: "Letzte DHCP-Adresse. Passt sich automatisch der Router-Adresse an, bis du sie änderst. Im Bridge-Modus eine freie Adresse im Heimnetz verwenden.",
    lease_hours: "Gültigkeitsdauer einer DHCP-Lease in Stunden; mindestens 1.",
    upstream_interface: "Der Netzwerkanschluss deines Home-Assistant-Geräts, über den die WLAN-Geräte ins Heimnetz und ins Internet kommen. Automatisch nimmt den, den Home Assistant selbst nutzt. Wähle nur dann einen anderen, wenn das Gerät mehrere Verbindungen hat und die falsche benutzt wird.",
    client_internet: "Internetzugriff erlauben, sofern er nicht pro Gerät überschrieben wird.",
    client_lan: "Geräten erlauben, Verbindungen ins Heimnetz aufzubauen.",
    client_isolation: "Direkte Verbindungen zwischen WLAN-Geräten verhindern.",
    zigbee_channel: "Optionaler Zigbee-Kanal 11–26 für die automatische 2,4-GHz-Kanalwahl.",
    device_trackers: "Gerätetracker über Home Assistant MQTT Discovery veröffentlichen.",
    hostapd_options: "Zusätzliche hostapd-Zeilen in Reihenfolge. Fehler können den Start verhindern.",
    dnsmasq_options: "Zusätzliche dnsmasq-Zeilen in Reihenfolge. Fehler können den Start verhindern.",
    log_level: "Mindestschwere der Meldungen im App-Protokoll.",
  },
};

function initializeRouterFieldHelp() {
  const form = $("wifi-form");
  for (const label of document.querySelectorAll(".settings-form label")) {
    const field = label.querySelector("[name]");
    if (!field || !ROUTER_FIELD_HELP.en[field.name]) continue;
    const wrapper = document.createElement("div");
    wrapper.className = "router-field";
    label.before(wrapper);
    wrapper.append(label);
    if (field.required) field.dataset.requiredWhenVisible = "";
    if (field.type === "checkbox") {
      // As in Home Assistant, the explanation is below the name of a switch
      const text = el("span");
      label.append(text);
      text.append(label.querySelector("[data-i18n]"),
        el("span", { class: "hint", "data-help": field.name, text: ROUTER_FIELD_HELP[language][field.name] }));
      continue;
    }
    const button = el("button", { type: "button", class: "router-field-info-button" }, icon("info"));
    button.addEventListener("click", () => {
      const title = label.querySelector("[data-i18n]")?.textContent || field.name;
      $("router-field-info-title").textContent = title;
      $("router-field-info-text").textContent = ROUTER_FIELD_HELP[language][field.name];
      $("router-field-info").showModal();
    });
    button.setAttribute("aria-label", `${label.querySelector("[data-i18n]")?.textContent || field.name} – Info`);
    wrapper.append(button);
  }
  $("network-form").elements.mode.addEventListener("change", updateRouterFields);
  for (const name of ["mode", "address", "netmask"]) {
    $("network-form").elements[name].addEventListener("change", showAutomaticRange);
  }
  $("network-form").addEventListener("change", checkNetwork);
  // Not while still typing, except to take back an error
  $("network-form").addEventListener("input", (event) => {
    if (event.target.getAttribute("aria-invalid") === "true") checkNetwork();
  });
  form.elements.band.addEventListener("change", updateRouterFields);
  form.elements.interface.addEventListener("change", () => {
    renderAdapterStatus();
    refreshChannels();
  });
  form.elements.country_select.addEventListener("change", refreshChannels);
  form.elements.channel_24.addEventListener("change", renderChannelOptions);
  form.elements.channel_5.addEventListener("change", renderChannelOptions);
  $("router-field-info-close").addEventListener("click", () => $("router-field-info").close());
  updateRouterFields();
}

// The settings with the changes of one form; those of the others stay as saved
function collectRouterSettings(form) {
  const settings = { ...currentSettings };
  for (const field of form.elements) {
    if (!field.name || field.type === "submit" || field.type === "button"
      || (field.type === "radio" && !field.checked)) continue;
    if (field.type === "checkbox") settings[field.name] = field.checked;
    else if (field.name === "hostapd_options" || field.name === "dnsmasq_options") {
      settings[field.name] = field.value.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
    } else if (field.name === "lease_hours") settings[field.name] = Number(field.value);
    // Saved as empty, so that it keeps following the address
    else if (field.dataset.automatic === field.value.trim()) settings[field.name] = "";
    else settings[field.name] = field.value.trim();
  }
  if (!settings.country_select || settings.country_select === "none") {
    // Not on this form, or not chosen yet
    settings.country_select = (form !== $("wifi-form") && detectCountry()) || "none";
  }
  if (currentSettings?.country_select?.match(/^([A-Z]{2})(?: \(|$)/)?.[1]
      === settings.country_select) settings.country_select = currentSettings.country_select;
  if (!settings.zigbee_channel) settings.zigbee_channel = "none";
  return settings;
}

function areaNames(areas) {
  const names = { devices: "areaDevices", rewrites: "areaRewrites", dns: "areaDns", router: "areaRouter" };
  return areas.map((area) => t(names[area])).join(", ");
}

function renderSettingsTransaction(result) {
  settingsTransaction = result.transaction;
  const pending = Boolean(settingsTransaction);
  $("settings-transaction").hidden = !pending;
  $("open-restore").disabled = $("open-wizard").disabled = pending;
  for (const form of settingsForms()) {
    for (const field of form.elements) {
      if (!field.classList.contains("router-field-info-button")) field.disabled = pending;
    }
  }
  if (pending) {
    $("transaction-countdown").textContent = $("wizard-countdown").textContent = t("transactionSeconds", {
      seconds: settingsTransaction.seconds_remaining,
    });
    const { before = 0, back = 0, missing = [] } = settingsTransaction.devices || {};
    for (const id of ["transaction-devices", "wizard-devices"]) {
      $(id).hidden = !before;
      $(id).classList.toggle("missing", back < before);
      $(id).textContent = [t("devicesBack", { back, before }),
        missing.length ? t("devicesMissing", { names: missing.join(", ") }) : ""].filter(Boolean).join(" ");
    }
    $("wizard-test").textContent = t("wizardTestText", { ssid: currentSettings.ssid });
    const { restores = [], adjusted = [] } = settingsTransaction;
    const notes = [];
    if (adjusted.includes("interface")) notes.push(t("transactionInterface"));
    if (adjusted.includes("channel")) notes.push(t("transactionChannel"));
    if (restores.length) notes.push(t("transactionRestores", { areas: areaNames(restores) }));
    $("transaction-restore").textContent = notes.join(" ");
    $("transaction-restore").hidden = !notes.length;
  } else {
    $("transaction-error").hidden = true;
  }
  renderDns();
}

function showTransactionError(message) {
  $("transaction-error").textContent = message;
  $("transaction-error").hidden = false;
  if (wizardStep === "test") showWizardError(message);
}

async function submitRouterSettings(form, confirmHostRisk = false) {
  showSettingsError("", [form]);
  if (!currentSettings) return;
  const wrong = form === $("network-form") && checkNetwork();
  if (wrong) {
    const expert = wrong.closest("details");
    if (expert) expert.open = true;
    wrong.focus();
    return;
  }
  const request = {
    settings: collectRouterSettings(form),
    confirmed_start: true,
    confirm_host_risk: confirmHostRisk,
  };
  const button = form.querySelector("[type=submit]");
  button.disabled = true;
  try {
    const result = await api("POST", "api/settings/apply", request);
    currentSettings = result.settings;
    editedForms.delete(form);
    renderSettingsTransaction(result);
    if (settingsTransaction) toast(t("settingsApplied"));
    else toast(t("settingsKept"));
    refresh();
  } catch (err) {
    button.disabled = false;
    if (err.responseData?.confirmation_required === "host_connection_risk"
        && !confirmHostRisk) {
      confirmAction(t("confirmSettingsTitle"), t("hostRiskConfirmation"),
        t("applyAndTest"), () => submitRouterSettings(form, true));
      return;
    }
    showSettingsError(err.message, [form]);
  }
}

// The transaction is over: show what is in use now
async function finishTransaction(result, kept) {
  const restoring = settingsTransaction?.restore;
  currentSettings = result.settings;
  fillRouterSettings(currentSettings);
  renderSettingsTransaction(result);
  refreshChannels();
  toast(t(kept ? "settingsKept" : "settingsRolledBack"));
  if (restoring) await finishRestore(result, kept);
  if (wizardStep === "test") finishWizard(kept);
  await refresh();
}

async function confirmRouterSettings(keep) {
  if (!settingsTransaction) return;
  try {
    const endpoint = keep ? "api/settings/confirm" : "api/settings/rollback";
    const result = await api("POST", endpoint, { transaction_id: settingsTransaction.id });
    await finishTransaction(result, keep);
  } catch (err) {
    showTransactionError(err.message);
  }
}

async function pollSettingsTransaction() {
  if (!settingsTransaction) return;
  const { id } = settingsTransaction;
  try {
    const result = await api("GET", "api/settings");
    // Confirmed or rolled back here in the meantime
    if (settingsTransaction?.id !== id) return;
    if (result.transaction) {
      currentSettings = result.settings;
      renderSettingsTransaction(result);
    } else {
      const same = JSON.stringify(result.settings) === JSON.stringify(currentSettings);
      await finishTransaction(result, same && !result.error);
    }
  } catch (err) {
    showTransactionError(err.message);
  }
}

function statusLabel(status) {
  const keys = {
    working: "statusWorking", running: "statusRunning", stopped: "statusStopped",
    error: "statusError", unavailable: "statusUnavailable",
    not_configured: "statusNotConfigured", reachable: "statusReachable",
    unreachable: "statusUnreachable", mismatch: "statusMismatch",
  };
  return t(keys[status] || "statusError");
}

function renderDnsGateway() {
  const bridge = state?.ap?.mode === "bridge";
  $("wifi-dns-default-label").textContent = t(bridge ? "wifiDnsBridgeDefault" : "wifiDnsDefault");
  $("wifi-dns-default-address").textContent = state?.ap?.gateway || t("statusUnavailable");
}

function renderDnsInfo(id, title, warning) {
  const button = $(id);
  button.replaceChildren(icon(warning ? "warning" : "info"));
  button.classList.toggle("warning", warning);
  button.setAttribute("aria-label", `${t(title)} – ${warning ? t("dnsInfoWarning") : "Info"}`);
  button.title = button.getAttribute("aria-label");
}

function renderDns() {
  $("iot-dns-list").replaceChildren(...dnsSettings.dns_servers.map((server, index) =>
    el("div", { class: "dns-rule" },
      el("span", { class: "mono", text: server }),
      el("span", { class: "dns-arrow", text: "" }),
      el("span", { text: "" }),
      el("span", { class: "rule-actions" },
        iconButton("forget", t("deleteRule", { domain: server }), () => {
          dnsSettings.dns_servers.splice(index, 1);
          customDnsDraft = [...dnsSettings.dns_servers];
          iotDnsDirty = true;
          renderDns();
        }, "danger")))));
  $("lan-dns-list").replaceChildren(...dnsSettings.lan_dns_rewrites.map((rule, index) =>
    el("div", { class: "dns-rule" },
      el("span", { class: "mono", text: rule.domain }),
      el("span", { class: "dns-arrow", text: "→" }),
      el("span", { class: "mono", text: rule.ip }),
      el("span", { class: "rule-actions" },
        iconButton("edit", `${t("editRule")}: ${rule.domain}`, () => {
          lanDnsEditIndex = index;
          $("lan-dns-domain").value = rule.domain;
          $("lan-dns-ip").value = rule.ip;
          $("lan-dns-add").textContent = t("save");
          showLanDnsForm(true);
        }),
        iconButton("forget", t("deleteRule", { domain: rule.domain }), () => {
          dnsSettings.lan_dns_rewrites.splice(index, 1);
          lanDnsDirty = true;
          if (lanDnsEditIndex === index) resetLanDnsEditor();
          else if (lanDnsEditIndex > index) lanDnsEditIndex--;
          renderDns();
        }, "danger")))));
  $("lan-dns-empty").hidden = dnsSettings.lan_dns_rewrites.length > 0;

  renderDnsGateway();
  renderDnsInfo("iot-dns-info", "iotDnsTitle", wifiDnsMode === "custom");
  renderDnsInfo("lan-dns-info", "lanDnsTitle", dnsSettings.lan_dns_rewrites.length > 0);
  $("wifi-dns-default").checked = wifiDnsMode === "default";
  $("wifi-dns-custom").checked = wifiDnsMode === "custom";
  $("wifi-dns-default").disabled = !dnsRuntime;
  $("wifi-dns-custom").disabled = !dnsRuntime;
  $("wifi-dns-custom-settings").hidden = wifiDnsMode !== "custom";
  const iot = dnsRuntime?.iot;
  $("iot-dns-status").textContent = iot
    ? iot.status === "working" ? t("wifiDnsWorking")
      : iot.status === "unavailable" ? t("wifiDnsBridge")
        : `${statusLabel(iot.status)} — ${iot.message}`
    : t("notChecked");
  $("iot-dns-status").className = iot?.status === "working" ? "ok" : iot ? "bad" : "";
  const lan = dnsRuntime?.lan;
  $("lan-dns-status").textContent = lan
    ? lan.status === "running" ? t("lanDnsRunning")
      : lan.status === "not_configured" ? t("statusNotConfigured")
        : `${statusLabel(lan.status)} — ${lan.message}`
    : t("notChecked");
  $("lan-dns-status").className = lan?.status === "running" ? "ok"
    : !lan || lan.status === "not_configured" ? "" : "bad";
  $("restrict-dns-error").textContent = dnsRuntime?.restricted?.error || "";
  $("restrict-dns-error").hidden = !dnsRuntime?.restricted?.error;
  if (dnsRuntime && !diagnosticDirty) {
    $("diagnostic-host").value = dnsRuntime.settings.diagnostic_host || "";
    $("diagnostic-port").value = dnsRuntime.settings.diagnostic_port || "";
  }
  $("save-iot-dns").disabled = !dnsRuntime || !iotDnsDirty || Boolean(settingsTransaction)
    || (wifiDnsMode === "custom" && !dnsSettings.dns_servers.length);
  $("save-lan-dns").disabled = !dnsRuntime || !lanDnsDirty || Boolean(settingsTransaction);
}

$("diagnostic-form").addEventListener("input", () => { diagnosticDirty = true; });
$("diagnostic-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const host = $("diagnostic-host").value.trim();
  const port = Number($("diagnostic-port").value);
  const error = $("diagnostic-error");
  error.hidden = true;
  if ((host || port) && !(validIpv4(host) && Number.isInteger(port) && port >= 1 && port <= 65535)) {
    error.textContent = t("serviceInvalid");
    error.hidden = false;
    return;
  }
  try {
    dnsRuntime = await api("POST", "api/dns/settings",
      { diagnostic_host: host, diagnostic_port: port });
    diagnosticDirty = false;
    renderDns();
    toast(t("saved"));
  } catch (err) {
    error.textContent = err.message;
    error.hidden = false;
  }
});

async function saveDnsSettings(section) {
  $("iot-dns-error").hidden = true;
  $("lan-dns-error").hidden = true;
  const key = section === "iot" ? "dns_servers" : "lan_dns_rewrites";
  try {
    dnsRuntime = await api("POST", "api/dns/settings", { [key]: dnsSettings[key] });
    if (section === "iot") {
      iotDnsDirty = false;
      dnsSettings.dns_servers = [...dnsRuntime.settings.dns_servers];
      customDnsDraft = [...dnsSettings.dns_servers];
      wifiDnsMode = customDnsDraft.length ? "custom" : "default";
    } else {
      lanDnsDirty = false;
      dnsSettings.lan_dns_rewrites =
        dnsRuntime.settings.lan_dns_rewrites.map((rule) => ({ ...rule }));
    }
    renderDns();
    toast(t("saved"));
  } catch (err) {
    toast(err.message || t("dnsSaveFailed"));
    await refreshDns();
  }
}

function renderDiagnostic(container, result) {
  container.replaceChildren();
  container.className = `hint ${["working", "reachable"].includes(result.status) ? "ok"
    : ["not_configured"].includes(result.status) ? "" : "bad"}`;
  const summary = el("strong", { text: statusLabel(result.status) });
  container.append(summary);
  if (result.checks?.length) {
    for (const check of result.checks) {
      const answers = check.answers?.length ? check.answers.join(", ") : t("statusUnavailable");
      container.append(el("div", { text: t("diagnosticDomain", {
        domain: check.domain, expected: check.expected, answers,
      }) + (check.message ? ` — ${check.message}` : "") }));
    }
  } else if (result.message) {
    container.append(document.createTextNode(` — ${result.message}`));
  } else if (result.status === "not_configured" && result.checks) {
    container.append(document.createTextNode(` — ${t("diagnosticNoRules")}`));
  } else if (result.status === "working") {
    container.append(document.createTextNode(` — ${t("diagnosticPassed")}`));
  }
}

async function runDnsDiagnostics() {
  const button = $("run-dns-diagnostics");
  button.disabled = true;
  try {
    const results = await api("POST", "api/dns/diagnose", {});
    renderDiagnostic($("diagnostic-direct"), results.lan_listener);
    renderDiagnostic($("diagnostic-ha"), results.home_assistant_resolver);
    renderDiagnostic($("diagnostic-service"), results.service);
  } catch (err) {
    for (const id of ["diagnostic-direct", "diagnostic-ha", "diagnostic-service"]) {
      $(id).textContent = err.message;
      $(id).className = "hint bad";
    }
  } finally {
    button.disabled = false;
  }
}

function resetLanDnsEditor() {
  lanDnsEditIndex = null;
  $("lan-dns-domain").value = "";
  $("lan-dns-ip").value = "";
  $("lan-dns-add").textContent = t("addRule");
  $("lan-dns-error").hidden = true;
  showLanDnsForm(false);
}

function showLanDnsForm(show) {
  $("lan-dns-form").hidden = !show;
  $("lan-dns-open").hidden = show;
  if (show) $("lan-dns-domain").focus();
}

$("wifi-dns-default").addEventListener("change", () => {
  customDnsDraft = [...dnsSettings.dns_servers];
  dnsSettings.dns_servers = [];
  wifiDnsMode = "default";
  iotDnsDirty = true;
  $("iot-dns-error").hidden = true;
  renderDns();
});
$("wifi-dns-custom").addEventListener("change", () => {
  renderDns();
  confirmAction(t("iotDnsTitle"), t("wifiDnsConfirm"), t("wifiDnsConfirmButton"), () => {
    wifiDnsMode = "custom";
    dnsSettings.dns_servers = [...customDnsDraft];
    iotDnsDirty = true;
    renderDns();
  });
});
for (const [id, title, text] of [
  ["iot-dns-info", "iotDnsTitle", "wifiDnsInfo"],
  ["lan-dns-info", "lanDnsTitle", "lanDnsInfo"],
]) {
  $(id).addEventListener("click", () => {
    $("router-field-info-title").textContent = t(title);
    $("router-field-info-text").textContent = t(text);
    $("router-field-info").showModal();
  });
}

$("iot-dns-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = $("iot-dns-input");
  const server = input.value.trim();
  const error = $("iot-dns-error");
  if (!validIpv4(server)) {
    error.textContent = t("invalidDnsIp");
    error.hidden = false;
    return;
  }
  if (dnsSettings.dns_servers.includes(server)) {
    error.textContent = t("duplicateRule", { domain: server });
    error.hidden = false;
    return;
  }
  dnsSettings.dns_servers.push(server);
  customDnsDraft = [...dnsSettings.dns_servers];
  iotDnsDirty = true;
  showWifiDnsForm(false);
  renderDns();
});

function showWifiDnsForm(show) {
  $("iot-dns-input").value = "";
  $("iot-dns-error").hidden = true;
  $("iot-dns-form").hidden = !show;
  $("iot-dns-open").hidden = show;
  if (show) $("iot-dns-input").focus();
}
$("iot-dns-open").addEventListener("click", () => showWifiDnsForm(true));
$("iot-dns-cancel").addEventListener("click", () => showWifiDnsForm(false));
$("save-iot-dns").addEventListener("click", () => saveDnsSettings("iot"));

$("lan-dns-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const domain = $("lan-dns-domain").value.trim().toLowerCase().replace(/\.+$/, "");
  const ip = $("lan-dns-ip").value.trim();
  const error = $("lan-dns-error");
  if (!domain || !ip) {
    error.textContent = t("enterRule");
    error.hidden = false;
    return;
  }
  if (!validDnsDomain(domain)) {
    error.textContent = t("invalidDomain");
    error.hidden = false;
    return;
  }
  if (!validIpv4(ip)) {
    error.textContent = t("invalidDnsIp");
    error.hidden = false;
    return;
  }
  const duplicate = dnsSettings.lan_dns_rewrites.some((rule, index) =>
    rule.domain === domain && index !== lanDnsEditIndex);
  if (duplicate) {
    error.textContent = t("duplicateRule", { domain });
    error.hidden = false;
    return;
  }
  const rule = { domain, ip };
  if (lanDnsEditIndex == null) dnsSettings.lan_dns_rewrites.push(rule);
  else dnsSettings.lan_dns_rewrites[lanDnsEditIndex] = rule;
  lanDnsDirty = true;
  resetLanDnsEditor();
  error.hidden = true;
  renderDns();
});
$("lan-dns-cancel").addEventListener("click", resetLanDnsEditor);
$("lan-dns-open").addEventListener("click", () => showLanDnsForm(true));
$("save-lan-dns").addEventListener("click", () => saveDnsSettings("lan"));
$("run-dns-diagnostics").addEventListener("click", runDnsDiagnostics);
async function kick(c) {
  try {
    await api("POST", `api/clients/${c.mac}/kick`);
    toast(t("disconnected", { device: c.name || c.mac }));
  } catch (err) { toast(err.message); }
  setTimeout(refresh, 1000);
}

async function forget(c) {
  try { await api("DELETE", `api/clients/${c.mac}`); } catch (err) { toast(err.message); }
  refresh();
}

// Backup

let restoreFile = null;

function showBackupError(message) {
  $("backup-error").textContent = message;
  $("backup-error").hidden = !message;
}

function showRestoreResult(message) {
  $("restore-result").textContent = message;
  $("restore-result").hidden = !message;
}

async function downloadBackup(includePassphrase) {
  const data = await api("GET", `api/backup${includePassphrase ? "?passphrase=1" : ""}`);
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const now = new Date();
  const date = [now.getFullYear(), now.getMonth() + 1, now.getDate()]
    .map((part) => String(part).padStart(2, "0")).join("-");
  const link = document.createElement("a");
  link.href = url;
  link.download = `wifi-router-backup-${date}.json`;
  link.click();
  URL.revokeObjectURL(url);
}

async function openRestore(file) {
  showBackupError("");
  showRestoreResult("");
  let summary;
  try {
    const data = JSON.parse(await file.text());
    summary = await api("POST", "api/backup/inspect", data);
    restoreFile = data;
  } catch (err) {
    showBackupError(err instanceof SyntaxError || err.responseData?.error?.startsWith("backup:")
      ? t("invalidBackup") : err.message);
    return;
  }
  const { created, app_version: version, areas } = summary;
  const date = new Date(created);
  $("restore-about").textContent = created && !Number.isNaN(date.getTime())
    ? t("restoreAbout", {
        date: date.toLocaleString(language, { dateStyle: "medium", timeStyle: "short" }), version: version || "–",
      })
    : t("restoreAboutOld", { file: file.name });
  const info = {
    devices: () => t("deviceCount", areas.devices),
    rewrites: () => t("ruleCount", areas.rewrites),
    dns: () => t("dnsAreaInfo"),
    router: () => [t("routerAreaInfo", areas.router),
      areas.router.passphrase ? "" : t("routerAreaNoPassphrase")].join(" ").trim(),
  };
  for (const box of $("restore-form").querySelectorAll("[name=area]")) {
    const area = box.value;
    box.disabled = !areas[area];
    // The Wi-Fi restarts for the router settings: only when asked for
    box.checked = Boolean(areas[area]) && (area !== "router" || Object.keys(areas).length === 1);
    box.closest("label").classList.toggle("disabled", box.disabled);
    document.querySelector(`[data-area-info=${area}]`).textContent =
      areas[area] ? info[area]() : t("notInFile");
  }
  $("restore-error").hidden = true;
  updateRestoreButton();
  $("restore-dialog").showModal();
}

function selectedAreas() {
  return [...$("restore-form").querySelectorAll("[name=area]:checked")].map((box) => box.value);
}

function updateRestoreButton() {
  $("restore-submit").disabled = !selectedAreas().length;
}

async function restoreBackup(areas, confirmHostRisk = false) {
  $("restore-error").hidden = true;
  $("restore-submit").disabled = true;
  try {
    const result = await api("POST", "api/backup/restore", {
      backup: restoreFile, areas, confirm_host_risk: confirmHostRisk,
    });
    $("restore-dialog").close();
    if (areas.includes("router")) {
      editedForms.clear();
      currentSettings = result.settings;
    }
    renderSettingsTransaction(result);
    if (settingsTransaction) {
      toast(t("settingsApplied"));
      refresh();
    } else await finishRestore(result, true);
  } catch (err) {
    if (err.responseData?.confirmation_required === "host_connection_risk" && !confirmHostRisk) {
      confirmAction(t("areaRouter"), t("hostRiskConfirmation"),
        t("applyAndTest"), () => restoreBackup(areas, true));
      return;
    }
    $("restore-error").textContent = t("restoreFailed", { error: err.message });
    $("restore-error").hidden = false;
  } finally {
    updateRestoreButton();
  }
}

// Say what became of a restore, at once or after the router settings were confirmed
async function finishRestore(result, kept) {
  showPage("system");
  if (!kept) {
    showRestoreResult(t("restoreCancelled"));
    return;
  }
  if (result.restore_error) {
    showBackupError(t("restoreRestFailed", { error: result.restore_error }));
  } else if (result.restored) {
    const message = t("restoreDone", { areas: areaNames(result.restored) });
    showRestoreResult(message);
    toast(message);
    // Not over the restored settings
    if (result.restored.includes("dns")) iotDnsDirty = diagnosticDirty = false;
    if (result.restored.includes("rewrites")) {
      lanDnsDirty = false;
      resetLanDnsEditor();
    }
  }
  await refresh();
}

$("open-backup").addEventListener("click", () => {
  $("backup-form").reset();
  $("backup-dialog-error").hidden = true;
  $("backup-dialog").showModal();
});
$("backup-cancel").addEventListener("click", () => $("backup-dialog").close());
$("backup-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await downloadBackup(event.target.passphrase.checked);
    $("backup-dialog").close();
    toast(t("backupDone"));
  } catch (err) {
    $("backup-dialog-error").textContent = err.message;
    $("backup-dialog-error").hidden = false;
  }
});
$("open-restore").addEventListener("click", () => $("restore-file").click());
$("restore-file").addEventListener("change", (event) => {
  const [file] = event.target.files;
  if (file) openRestore(file);
  event.target.value = "";
});
$("restore-form").addEventListener("change", updateRestoreButton);
$("restore-cancel").addEventListener("click", () => $("restore-dialog").close());
$("restore-form").addEventListener("submit", (event) => {
  event.preventDefault();
  restoreBackup(selectedAreas());
});

// Dialogs

function confirmAction(title, text, okLabel, action,
  { cancelLabel = t("cancel"), okClass = "danger" } = {}) {
  $("confirm-title").textContent = title;
  $("confirm-text").textContent = text;
  $("confirm-ok").textContent = okLabel;
  $("confirm-ok").className = okClass;
  $("confirm-cancel").textContent = cancelLabel;
  const dialog = $("confirm");
  dialog.onclose = () => { if (dialog.returnValue === "ok") action(); };
  dialog.returnValue = "";
  dialog.showModal();
}

// Where the internet setting of the device comes from
function renderInternetChoice() {
  const field = $("edit-form").internet;
  field.options[0].textContent = t("defaultWithState", {
    state: (state.ap.client_internet ? t("allowed") : t("blocked")).toLowerCase(),
  });
  $("edit-internet-hint").textContent = t(field.value === "default" ? "internetFollows" : "internetOwn");
}
$("edit-form").internet.addEventListener("change", renderInternetChoice);

function openEdit(c) {
  editing = c;
  const form = $("edit-form");
  form.device_name.value = c.custom_name || "";
  form.device_name.placeholder = c.hostname || t("namePlaceholder");
  form.reserved_ip.value = c.reserved_ip || "";
  form.internet.value = c.internet || "default";
  renderInternetChoice();
  form.dns.checked = c.dns === "rewrite";
  showDeviceDnsForm(false);
  form.blocked.checked = c.blocked;
  editingDnsRules = (c.dns_rules || []).map((rule) => ({ ...rule }));
  rulesForLan = new Set();
  lanRules = [];
  api("GET", "api/dns").then(({ settings }) => { lanRules = settings.lan_dns_rewrites; })
    .catch(() => { /* only used to mention a rule that would be replaced */ });
  renderEditingDnsRules();
  $("edit-dns-rules").hidden = !form.dns.checked;
  $("edit-dns-warning").hidden = state.ap.mode !== "bridge" || !form.dns.checked;
  $("disconnect-row").hidden = !c.online || c.blocked;
  $("edit-mac").textContent = [c.hostname !== c.name && c.hostname, c.mac, c.ip].filter(Boolean).join(" · ");
  $("use-current").hidden = !c.ip;
  checkReservedIp();
  $("edit-error").hidden = true;
  $("edit-dns-error").hidden = true;
  $("edit").returnValue = "";
  $("edit").showModal();
}

let editingDnsRules = [];
// Domains of rules added in the dialog to also save as LAN rewrites
let rulesForLan = new Set();
let lanRules = [];

function showDeviceDnsForm(show) {
  const form = $("edit-form");
  form.dns_domain.value = "";
  form.dns_ip.value = "";
  $("edit-dns-error").hidden = true;
  $("edit-dns-form").hidden = !show;
  $("edit-dns-open").hidden = show;
  if (show) form.dns_domain.focus();
}
$("edit-dns-open").addEventListener("click", () => showDeviceDnsForm(true));
$("edit-dns-cancel").addEventListener("click", () => showDeviceDnsForm(false));
$("edit-cancel").addEventListener("click", () => $("edit").close());
// Enter adds the rule; elsewhere in the dialog it saves the device
$("edit-dns-form").addEventListener("keydown", (event) => {
  if (event.key !== "Enter" || event.target.tagName !== "INPUT") return;
  event.preventDefault();
  $("dns-add-rule").click();
});

function offerLanRule({ domain, ip }) {
  const current = lanRules.find((rule) => rule.domain === domain)?.ip;
  if (current === ip) return;
  const text = t("addToLanText", { domain, ip });
  confirmAction(t("addToLanTitle"),
    current ? `${text} ${t("addToLanReplace", { domain, current })}` : text,
    t("addToLan"), () => rulesForLan.add(domain),
    { cancelLabel: t("onlyThisDevice"), okClass: "primary" });
}

async function saveRulesForLan() {
  const added = editingDnsRules.filter((rule) => rulesForLan.has(rule.domain));
  if (!added.length) return;
  const merge = (rules) => [...rules.filter((rule) => !rulesForLan.has(rule.domain)), ...added]
    .map((rule) => ({ ...rule }));
  const { lan_dns_rewrites: current } = (await api("GET", "api/dns")).settings;
  dnsRuntime = await api("POST", "api/dns/settings", { lan_dns_rewrites: merge(current) });
  // Keep changes on the network page that aren't saved yet
  dnsSettings.lan_dns_rewrites = lanDnsDirty ? merge(dnsSettings.lan_dns_rewrites)
    : dnsRuntime.settings.lan_dns_rewrites.map((rule) => ({ ...rule }));
  if (lanDnsEditIndex != null) resetLanDnsEditor();
  rulesForLan.clear();
  renderDns();
}

function validDnsDomain(domain) {
  return domain.length <= 253 && domain.split(".").every((label) =>
    /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(label));
}

function validIpv4(ip) {
  const parts = ip.split(".");
  return parts.length === 4 && parts.every((part) =>
    /^(0|[1-9][0-9]{0,2})$/.test(part) && Number(part) <= 255);
}

function renderEditingDnsRules() {
  $("edit-dns-rule-list").replaceChildren(...editingDnsRules.map((rule) =>
    el("div", { class: "dns-rule" },
      el("span", { class: "mono", text: rule.domain }),
      el("span", { class: "dns-arrow", text: "→" }),
      el("span", { class: "mono", text: rule.ip }),
      iconButton("forget", t("deleteRule", { domain: rule.domain }), () => {
        editingDnsRules = editingDnsRules.filter((item) => item.domain !== rule.domain);
        rulesForLan.delete(rule.domain);
        renderEditingDnsRules();
      }, "danger"))));
  $("edit-dns-empty").hidden = editingDnsRules.length > 0;
}

$("use-current").addEventListener("click", () => {
  if (editing && editing.ip) $("edit-form").reserved_ip.value = editing.ip;
  checkReservedIp();
});

// The addresses a device can get: _check_ip() in clients.py
function possibleAddresses() {
  if (state.ap.mode === "bridge") return state.ap.dhcp_range;
  const [network, prefix] = state.ap.network.split("/");
  let first = ipNumber(network) + 1;
  let last = ipNumber(network) + 2 ** (32 - prefix) - 2;
  if (first === ipNumber(state.ap.gateway)) first += 1;
  if (last === ipNumber(state.ap.gateway)) last -= 1;
  return [ipText(first), ipText(last)];
}

// Tells below the field what is wrong with the address. False if it can't be saved.
function checkReservedIp() {
  const ip = $("edit-form").reserved_ip.value.trim();
  const possible = possibleAddresses();
  const range = addressRange(possible);
  const others = state.clients.filter((c) => c.mac !== editing.mac);
  const reserved = others.find((c) => c.reserved_ip === ip);
  const user = others.find((c) => c.online && c.ip === ip);
  let error = "";
  if (!ip) { /* any free address */ }
  else if (!validIpv4(ip)) error = t("ipInvalid", { example: state.ap.dhcp_range[0] });
  else if (ip === state.ap.gateway) error = t("ipRouter");
  else if (ipNumber(ip) < ipNumber(possible[0]) || ipNumber(ip) > ipNumber(possible[1])) {
    error = t("ipOutside", { range });
  } else if (reserved) error = t("ipReserved", { device: reserved.name || reserved.mac });
  const hint = $("edit-ip-hint");
  hint.textContent = error || (ip && user ? t("ipInUse", { device: user.name || user.mac })
    : t("editHint", { range }));
  hint.className = error ? "form-error" : "hint";
  $("edit-form").reserved_ip.setAttribute("aria-invalid", String(Boolean(error)));
  return !error;
}
// Not while still typing, except to take back an error
$("edit-form").reserved_ip.addEventListener("change", checkReservedIp);
$("edit-form").reserved_ip.addEventListener("input", (event) => {
  if (event.target.getAttribute("aria-invalid") === "true") checkReservedIp();
});

$("edit-form").dns.addEventListener("change", (event) => {
  $("edit-dns-rules").hidden = !event.target.checked;
  $("edit-dns-warning").hidden = state.ap.mode !== "bridge" || !event.target.checked;
});

$("disconnect-device").addEventListener("click", () => {
  if (!editing) return;
  confirmAction(t("disconnectDevice"), t("disconnectText", { device: editing.name || editing.mac }),
    t("disconnectAction"), () => kick(editing));
});

$("dns-add-rule").addEventListener("click", () => {
  const form = $("edit-form");
  const domain = form.dns_domain.value.trim().toLowerCase().replace(/\.+$/, "");
  const ip = form.dns_ip.value.trim();
  if (!domain || !ip) {
    $("edit-dns-error").textContent = t("enterRule");
    $("edit-dns-error").hidden = false;
    return;
  }
  if (!validDnsDomain(domain)) {
    $("edit-dns-error").textContent = t("invalidDomain");
    $("edit-dns-error").hidden = false;
    form.dns_domain.focus();
    return;
  }
  if (!validIpv4(ip)) {
    $("edit-dns-error").textContent = t("invalidDnsIp");
    $("edit-dns-error").hidden = false;
    form.dns_ip.focus();
    return;
  }
  if (editingDnsRules.some((rule) => rule.domain === domain)) {
    $("edit-dns-error").textContent = t("duplicateRule", { domain });
    $("edit-dns-error").hidden = false;
    return;
  }
  editingDnsRules.push({ domain, ip });
  showDeviceDnsForm(false);
  $("edit-error").hidden = true;
  renderEditingDnsRules();
  offerLanRule({ domain, ip });
});

$("edit-form").addEventListener("submit", async (event) => {
  if (event.submitter && event.submitter.value !== "save") return;
  event.preventDefault();
  const form = event.target;
  if (!checkReservedIp()) {
    form.reserved_ip.focus();
    return;
  }
  if (form.dns.checked && (form.dns_domain.value.trim() || form.dns_ip.value.trim())) {
    $("edit-error").textContent = t("addPendingRule");
    $("edit-error").hidden = false;
    return;
  }
  const result = await update(editing, {
    name: form.device_name.value,
    reserved_ip: form.reserved_ip.value,
    internet: form.internet.value,
    dns: form.dns.checked ? "rewrite" : "default",
    dns_rules: editingDnsRules,
    blocked: form.blocked.checked,
  });
  if (result === true) {
    try {
      await saveRulesForLan();
      $("edit").close();
    } catch (err) {
      $("edit-error").textContent = t("addToLanFailed", { error: err.message });
      $("edit-error").hidden = false;
    }
  } else {
    $("edit-error").textContent = result.message;
    $("edit-error").hidden = false;
  }
});

// Filters

for (const tab of document.querySelectorAll(".tabs button")) {
  tab.addEventListener("click", () => {
    filter = tab.dataset.filter;
    document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("active", b === tab));
    if (state) render();
  });
}
function showPage(page) {
  showPassword($("show-password"), false);
  window.scrollTo(0, 0);
  for (const button of document.querySelectorAll(".page-nav button")) {
    const active = button.dataset.page === page;
    button.classList.toggle("active", active);
    $(`${button.dataset.page}-page`).hidden = !active;
  }
  if (page === "network") refreshDns();
  if (page === "system") renderSite();
  if (page === "wifi" || page === "network") refreshRouterSettings();
}
$("page-nav")?.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-page]");
  if (!button) return;
  showPage(button.dataset.page);
});
$("refresh-adapters").addEventListener("click", refreshAdapters);
for (const form of settingsForms()) {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    submitRouterSettings(form);
  });
  for (const type of ["input", "change"]) form.addEventListener(type, () => editedForms.add(form));
}
$("confirm-settings").addEventListener("click", () => confirmRouterSettings(true));
$("rollback-settings").addEventListener("click", () => confirmRouterSettings(false));
$("restart-wifi").addEventListener("click", async () => {
  const button = $("restart-wifi");
  button.disabled = true;
  button.textContent = t("restartingWifi");
  try {
    await api("POST", "api/restart", {});
    toast(t("wifiRestarted"));
  } catch (err) {
    toast(err.message);
  }
  button.disabled = false;
  button.textContent = t("restartWifi");
  refresh();
});
$("search").addEventListener("input", () => state && render());
// Test and compare locations: the average signal of each device over half a minute, for up
// to three measurements. Kept in the browser, as moving the adapter takes a while.
const SITE_KEY = "wifi-router-site-test";
const SITE_SAMPLES = 7;
const SITE_INTERVAL = 5; // seconds, how often the app reads the signals
const SITE_KEPT = 3;
let siteMeasurements = [];
try {
  siteMeasurements = JSON.parse(localStorage.getItem(SITE_KEY)) || [];
} catch { /* start without */ }

function saveSite() {
  try {
    localStorage.setItem(SITE_KEY, JSON.stringify(siteMeasurements));
  } catch { /* storage is full or turned off */ }
}

// How many dB the devices are short of a good signal: 0 is best. Squared, since
// one weak device is worse than several that are a little short.
function siteShortfall(measurement, macs) {
  const sum = macs.reduce((total, mac) => total + Math.max(0, -65 - measurement.devices[mac].signal) ** 2, 0);
  return Math.sqrt(sum / macs.length);
}

function siteCommon() {
  return Object.keys(siteMeasurements[0].devices)
    .filter((mac) => siteMeasurements.every((m) => m.devices[mac]));
}

// What more than half of the devices have at least: a single one in a far corner
// says little about the location, and is named instead
function siteQuality({ devices }) {
  const signals = Object.values(devices).map((d) => d.signal).sort((a, b) => a - b);
  return signalQuality(signals[Math.floor((signals.length - 1) / 2)]);
}

function siteTag(measurement) {
  const quality = siteQuality(measurement);
  return { class: `tag ${{ signalGood: "ok", signalFair: "warn", signalWeak: "bad" }[quality]}`, text: t(quality) };
}

function renderSite() {
  const latest = siteMeasurements[siteMeasurements.length - 1];
  $("site-result").hidden = $("site-compare").hidden = !latest;
  if (!latest) return;
  const names = {};
  for (const m of siteMeasurements) for (const [mac, d] of Object.entries(m.devices)) names[mac] = d.name || mac;
  for (const c of state?.clients || []) if (names[c.mac] && c.name) names[c.mac] = c.name;

  const { class: className, text } = siteTag(latest);
  $("site-tag").className = className;
  $("site-tag").textContent = text;
  const macs = Object.keys(latest.devices);
  const weak = macs.filter((mac) => signalQuality(latest.devices[mac].signal) === "signalWeak");
  const total = macs.length;
  const good = macs.filter((mac) => signalQuality(latest.devices[mac].signal) === "signalGood").length;
  $("site-summary").textContent = weak.length
    ? [good ? t("siteSomeGood", { count: good, total }) : "",
      t("siteWeak", { devices: weak.map((mac) => names[mac]).join(", ") })].filter(Boolean).join(" ")
    : t(good === total ? "siteAllGood" : good ? "siteMostly" : "siteEnough", { count: good, total });
  $("site-tips").hidden = !weak.length;
  renderSiteComparison(names);
}

function renderSiteComparison(names) {
  const several = siteMeasurements.length > 1;
  const common = siteCommon();
  let best = null;
  if (several && common.length) {
    const ranked = [...siteMeasurements].sort((a, b) => siteShortfall(a, common) - siteShortfall(b, common));
    // Less than 2 dB is within the usual variation
    if (siteShortfall(ranked[1], common) - siteShortfall(ranked[0], common) >= 2) best = ranked[0];
  }
  $("site-next").hidden = several;
  $("site-list").replaceChildren(...siteMeasurements.map((m) => el("li", {},
    el("span", {}, t("siteColumn", { number: m.number }), " ", el("span", { class: "sub", text: siteTime(m) })),
    m === best ? el("span", { class: "tag", text: t("siteBestTag") }) : null, el("span", siteTag(m)))));
  // The best one has a tag in the list
  $("site-verdict").hidden = !several || Boolean(best);
  $("site-verdict").textContent = t(common.length ? "siteEqual" : "siteNothingCommon");

  const macs = Object.keys(names).sort((a, b) => names[a].localeCompare(names[b]));
  $("site-missing").hidden = !several || !common.length || common.length === macs.length;
  $("site-head").replaceChildren(el("tr", {}, el("th", { scope: "col", text: t("device") }),
    ...siteMeasurements.map((m) => el("th", { scope: "col", text: t("siteColumn", { number: m.number }) }))));
  $("site-rows").replaceChildren(...macs.map((mac) => el("tr", {}, el("th", { scope: "row", text: names[mac] }),
    ...siteMeasurements.map(({ devices: { [mac]: d } }) => (d
      ? el("td", { class: signalQuality(d.signal) }, `${d.signal} dBm`, el("span", { class: "sub", text: t(signalQuality(d.signal)) }))
      : el("td", { text: "–" }))))));
}

function siteTime({ time }) {
  return new Date(time).toLocaleTimeString(language, { hour: "2-digit", minute: "2-digit" });
}

async function measureSite() {
  const button = $("site-measure");
  const progress = $("site-progress");
  button.disabled = $("site-clear").disabled = true;
  $("site-error").hidden = true;
  progress.hidden = false;
  const seen = {};
  let samples = 0;
  // Some requests may fail while the adapter or the page is moved
  for (let attempt = 0; samples < SITE_SAMPLES && attempt < SITE_SAMPLES * 2; attempt++) {
    if (attempt) {
      for (let s = 0; s < SITE_INTERVAL; s++) {
        progress.textContent = t("siteMeasuring", { seconds: (SITE_SAMPLES - samples) * SITE_INTERVAL - s });
        await new Promise((resolve) => { setTimeout(resolve, 1000); });
      }
    } else progress.textContent = t("siteMeasuring", { seconds: (SITE_SAMPLES - 1) * SITE_INTERVAL });
    try {
      const { clients } = await api("GET", "api/state");
      samples++;
      for (const c of clients) {
        if (!c.online || c.signal == null) continue;
        (seen[c.mac] ||= { name: c.name || c.hostname, signals: [] }).signals.push(c.signal);
      }
    } catch { /* try again */ }
  }
  const devices = {};
  for (const [mac, { name, signals }] of Object.entries(seen)) {
    if (signals.length * 2 < samples) continue; // connected only shortly
    devices[mac] = { name, signal: Math.round(signals.reduce((a, b) => a + b, 0) / signals.length) };
  }
  if (Object.keys(devices).length) {
    const number = Math.max(0, ...siteMeasurements.map((m) => m.number)) + 1;
    siteMeasurements.push({ number, time: Date.now(), devices });
    if (siteMeasurements.length > SITE_KEPT) {
      // The best one so far must stay to compare with
      const common = siteCommon();
      const old = siteMeasurements.slice(0, -1);
      const worst = common.length
        ? old.reduce((a, b) => (siteShortfall(b, common) > siteShortfall(a, common) ? b : a)) : old[0];
      siteMeasurements = siteMeasurements.filter((m) => m !== worst);
    }
    saveSite();
  } else {
    $("site-error").textContent = t("siteNoSignal");
    $("site-error").hidden = false;
  }
  progress.hidden = true;
  button.disabled = $("site-clear").disabled = false;
  renderSite();
}

$("site-measure").addEventListener("click", measureSite);
$("site-clear").addEventListener("click", () => {
  siteMeasurements = [];
  saveSite();
  $("site-error").hidden = true;
  renderSite();
});

// The setup assistant: opens by itself until router settings are saved for the
// first time, which is when there is an adapter
const WIZARD_STEPS = ["adapter", "wifi", "mode", "access", "summary", "test"];
let wizardStep = "adapter";
let wizardOffered = false;

function offerWizard() {
  if (wizardOffered || !currentSettings || currentSettings.interface || settingsTransaction) return;
  wizardOffered = true;
  openWizard();
}

async function openWizard() {
  await refreshRouterSettings();
  if (!currentSettings || settingsTransaction || document.querySelector("dialog[open]")) return;
  const form = $("wizard-form");
  const fields = form.elements;
  const first = !currentSettings.interface;
  for (const name of ["ssid", "passphrase", "band"]) fields[name].value = currentSettings[name];
  for (const name of ["client_internet", "client_lan", "client_isolation"]) fields[name].checked = currentSettings[name];
  fields.country_select.replaceChildren(
    ...[...$("wifi-form").elements.country_select.options].map((option) => option.cloneNode(true)));
  fields.country_select.value = detectCountry()
    || currentSettings.country_select.match(/^([A-Z]{2})(?: \(|$)/)?.[1] || "";
  $("wizard-country").hidden = Boolean(detectCountry());
  $("wizard-restore").hidden = !first;
  fields.mode.value = currentSettings.mode;
  // The range of a separate network is on the Network page
  const bridge = currentSettings.mode === "bridge";
  const home = uplinks.interfaces.find(({ name }) => name === (currentSettings.upstream_interface || uplinks.automatic));
  const prefix = home ? home.address.slice(0, home.address.lastIndexOf(".") + 1) : "192.168.1.";
  for (const [name, example] of [["dhcp_start", 230], ["dhcp_end", 250]]) {
    fields[name].value = bridge ? currentSettings[name] : "";
    fields[name].placeholder = t("wizardExample", { address: prefix + example });
  }
  renderWizardMode();
  // The password of a new installation is made up: it must be seen
  showPassword($("wizard-show-password"), first);
  renderWizardAdapters(currentSettings.interface);
  showWizardStep("adapter");
  $("wizard").showModal();
}

function renderWizardMode() {
  const bridge = $("wizard-form").elements.mode.value === "bridge";
  $("wizard-range").hidden = $("wizard-bridge-access").hidden = !bridge;
}

function renderWizardAdapters(selected) {
  const suitable = (adapter) => ["adapterSuitable", undefined].includes(adapterState(adapter)?.[0]);
  if (!adapterInventory.some(({ name, available }) => name === selected && available)) {
    selected = (adapterInventory.find(suitable)
      || adapterInventory.find((adapter) => adapterState(adapter)?.[0] === "adapterLimited"))?.name || "";
  }
  const field = $("wizard-form").elements.interface;
  field.replaceChildren(
    ...(selected ? [] : [el("option", { value: "", text: t(adapterInventory.length ? "adapterChoose" : "adapterNone") })]),
    ...adapterInventory.map((adapter) => {
      const status = adapterState(adapter);
      return el("option", { value: adapter.name, disabled: !adapter.available,
        text: [adapterName(adapter.name), status && t(status[0])].filter(Boolean).join(" – ") });
    }));
  field.value = selected;
  renderWizardAdapterStatus();
}

function renderWizardAdapterStatus() {
  renderAdapterStatus($("wizard-form").elements.interface, $("wizard-adapter-status"));
}

function showWizardError(message = "") {
  $("wizard-error").textContent = message;
  $("wizard-error").hidden = !message;
}

function showWizardStep(step, error) {
  wizardStep = step;
  const titles = { adapter: "adapterTitle", wifi: "wifiTitle", mode: "modeTitle", access: "accessTitle", summary: "wizardSummary", test: "wizardTest" };
  const number = WIZARD_STEPS.indexOf(step) + 1;
  $("wizard-progress").textContent = t("wizardProgress", { step: number, count: WIZARD_STEPS.length, title: t(titles[step]) });
  $("wizard-bar").value = number;
  for (const part of document.querySelectorAll("#wizard [data-step]")) part.hidden = part.dataset.step !== step;
  $("wizard-back").textContent = t(step === "adapter" ? (currentSettings.interface ? "cancel" : "wizardLater") : step === "test" ? "rollback" : "wizardBack");
  const unchanged = step === "summary" && wizardUnchanged();
  $("wizard-apply-hint").textContent = t(unchanged ? "wizardUnchanged" : "wizardApplyHint");
  $("wizard-next").textContent = t(unchanged ? "close" : step === "summary" ? "applyAndTest" : step === "test" ? "keepSettings" : "wizardNext");
  $("wizard-back").disabled = $("wizard-next").disabled = false;
  if (step === "summary") renderWizardSummary();
  showWizardError(error);
  $("wizard").scrollTop = 0;
}

// What is wrong with the current step, if anything
function wizardStepError() {
  const { interface: adapter, ssid, passphrase, country_select: country } = $("wizard-form").elements;
  if (wizardStep === "adapter") {
    const selected = adapterInventory.find(({ name }) => name === adapter.value);
    if (!selected) return t(adapterInventory.length ? "adapterChoose" : "adapterNoneText");
    if (selected.ap_mode_supported === false) return t("adapterUnsuitableText");
  }
  if (wizardStep === "wifi") {
    const help = ROUTER_FIELD_HELP[language];
    const length = new TextEncoder().encode(ssid.value.trim()).length;
    if (!length || length > 32) return help.ssid;
    if (!/^([ -~]{8,63}|[0-9A-Fa-f]{64})$/.test(passphrase.value.trim())) return help.passphrase;
    if (!country.value) return t("selectCountry");
  }
  if (wizardStep === "mode" && $("wizard-form").elements.mode.value === "bridge") {
    const errors = networkErrors(wizardSettings());
    return errors.dhcp_start || errors.dhcp_end || "";
  }
  return "";
}

function wizardSettings() {
  const settings = collectRouterSettings($("wizard-form"));
  // A fixed channel may not fit another adapter, band or country
  if (["interface", "band", "country_select"].some((name) => settings[name] !== currentSettings[name])) {
    settings[settings.band === "5" ? "channel_5" : "channel_24"] = "auto";
  }
  const newMode = settings.mode !== currentSettings.mode;
  if (settings.mode === "router") {
    for (const name of ["dhcp_start", "dhcp_end"]) settings[name] = newMode ? "" : currentSettings[name];
  }
  if (settings.mode === "router" && (newMode || !currentSettings.interface)) {
    // Not the network that Home Assistant is in
    const network = (ip) => ip.slice(0, ip.lastIndexOf("."));
    const used = uplinks.interfaces.map(({ address }) => network(address));
    if (used.includes(network(settings.address))) {
      const free = [60, 70, 80, 90].map((n) => `192.168.${n}.1`).find((ip) => !used.includes(network(ip)));
      if (free) settings.address = free;
    }
  }
  return settings;
}

// Going through the steps again must not restart the Wi-Fi
function wizardUnchanged() {
  return Boolean(state?.ap?.running) && JSON.stringify(wizardSettings()) === JSON.stringify(currentSettings);
}

function renderWizardSummary() {
  const settings = wizardSettings();
  const allowed = (value) => t(value ? "allowed" : "blocked");
  $("wizard-summary").replaceChildren(...[
    ["wifiAdapter", adapterName(settings.interface)],
    ["ssidLabel", settings.ssid],
    ["band", `${settings.band} GHz`],
    ["country", countryName(settings.country_select.slice(0, 2))],
    ["mode", t(settings.mode === "bridge" ? "bridgeMode" : "routerMode")],
    settings.mode === "bridge" ? ["wizardRange", addressRange([settings.dhcp_start, settings.dhcp_end])]
      : ["apAddress", settings.address],
    ["internet", allowed(settings.client_internet)],
    ["lan", allowed(settings.client_lan)],
  ].flatMap(([label, value]) => [el("dt", { text: t(label) }), el("dd", { text: value })]));
  const lost = lostReservations(settings);
  $("wizard-reserved").hidden = !lost.length;
  $("wizard-reserved").textContent = t("reservedMismatch", { devices: lost.map((c) => c.name || c.mac).join(", ") });
}

async function applyWizard(confirmHostRisk = false) {
  $("wizard-back").disabled = $("wizard-next").disabled = true;
  $("wizard-next").textContent = t("wizardApplying");
  showWizardError();
  try {
    const result = await api("POST", "api/settings/apply",
      { settings: wizardSettings(), confirmed_start: true, confirm_host_risk: confirmHostRisk });
    currentSettings = result.settings;
    // Unsaved entries on the pages are replaced by what the assistant set
    editedForms.clear();
    fillRouterSettings(currentSettings);
    renderSettingsTransaction(result);
    refresh();
    if (!settingsTransaction) finishWizard(true);
    else showWizardStep("test");
  } catch (err) {
    const risk = err.responseData?.confirmation_required === "host_connection_risk" && !confirmHostRisk;
    showWizardStep("summary", risk ? "" : err.message);
    if (risk && $("wizard").open) {
      confirmAction(t("confirmSettingsTitle"), t("hostRiskConfirmation"), t("applyAndTest"), () => applyWizard(true));
    }
  }
}

function finishWizard(kept) {
  if (!$("wizard").open) return;
  if (!kept) {
    showWizardStep("summary", t("settingsRolledBack"));
    return;
  }
  $("wizard").close();
  showPage("devices");
  toast(t("settingsKept"));
}

$("open-wizard").addEventListener("click", openWizard);
$("wizard-refresh").addEventListener("click", async () => {
  await refreshAdapters();
  renderWizardAdapters($("wizard-form").elements.interface.value);
  showWizardError();
});
$("wizard-form").elements.interface.addEventListener("change", renderWizardAdapterStatus);
$("wizard-form").addEventListener("input", () => showWizardError());
$("wizard-form").addEventListener("change", renderWizardMode);
$("wizard-restore").addEventListener("click", () => {
  $("wizard").close();
  showPage("system");
  $("restore-file").click();
});
$("wizard-back").addEventListener("click", () => {
  if (wizardStep === "adapter") $("wizard").close();
  else if (wizardStep === "test") confirmRouterSettings(false);
  else showWizardStep(WIZARD_STEPS[WIZARD_STEPS.indexOf(wizardStep) - 1]);
});
$("wizard-form").addEventListener("submit", (event) => {
  event.preventDefault();
  if ($("wizard-next").disabled) return;
  if (wizardStep === "test") confirmRouterSettings(true);
  else if (wizardStep === "summary" && wizardUnchanged()) $("wizard").close();
  else if (wizardStep === "summary") applyWizard();
  else {
    const error = wizardStepError();
    if (error) showWizardError(error);
    else showWizardStep(WIZARD_STEPS[WIZARD_STEPS.indexOf(wizardStep) + 1]);
  }
});

function updateLanguage() {
  if (detectLanguage() === language) return;
  language = detectLanguage();
  if (countryCodes) renderCountries();
  renderUplinks();
  applyTranslations();
  if (adapterInventory.length) renderAdapters({ interfaces: adapterInventory });
  renderChannelOptions();
  if (state) render();
  renderDns();
}
const haDocument = homeAssistantDocument();
if (haDocument) {
  new MutationObserver(updateLanguage).observe(haDocument.documentElement,
    { attributes: true, attributeFilter: ["lang"] });
}

initializeRouterFieldHelp();
applyTranslations();
renderDns();
localStorage.removeItem("wifi-router-language");
showSavedDevices();
refresh();
setInterval(() => {
  // Don't redraw under an open dialog or a focused control
  if (!refreshesRunning && !document.querySelector("dialog[open]") && document.activeElement?.tagName !== "SELECT") refresh();
}, 5000);

// Home Assistant fades the page in once it has loaded. The mobile app can then
// show nothing until something changes on the page, which was the next refresh:
// have every frame drawn until the page is shown. The opacities look the same.
let redrawUntil = Infinity;
let redrawing = false;
function redraw() {
  redrawing = performance.now() < redrawUntil;
  document.body.style.opacity = redrawing && document.body.style.opacity !== "0.99" ? "0.99" : "1";
  if (redrawing) requestAnimationFrame(redraw);
}
function redrawFor(ms) {
  redrawUntil = performance.now() + ms;
  if (!redrawing) redraw();
}
redraw();
if (document.readyState === "complete") redrawFor(1500);
else window.addEventListener("load", () => redrawFor(1500));
document.addEventListener("visibilitychange", () => { if (!document.hidden) redrawFor(1500); });
setInterval(() => {
  if (!$("network-page").hidden && !document.querySelector("dialog[open]")
      && !["INPUT", "BUTTON"].includes(document.activeElement?.tagName)) refreshDns();
}, 15000);
setInterval(pollSettingsTransaction, 2000);
