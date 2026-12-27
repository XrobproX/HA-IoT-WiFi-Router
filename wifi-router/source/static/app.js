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
    mode: "Network mode",
    routerMode: "Router",
    bridgeMode: "Bridge",
    channel24: "2.4 GHz channel",
    channel5: "5 GHz channel",
    country: "Wi-Fi country",
    selectCountry: "Select country",
    channelsUnverified: "Channels cannot be verified for this adapter and country. Apply Auto first, then check again.",
    channelUnavailable: "Saved channel unavailable or unverified",
    chooseAvailableChannel: "Choose Auto or a verified channel.",
    apAddress: "Access point address",
    netmask: "Netmask",
    dhcpStart: "DHCP start",
    dhcpEnd: "DHCP end",
    leaseHours: "DHCP lease (hours)",
    upstreamInterface: "Connection to the home network",
    uplinkAutomatic: "Automatic (recommended)",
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
    restrictDnsHint: "Devices without internet automatically get local DNS only, so they can't send data out through DNS either.",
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
    internetAllowed: "Internet allowed",
    internetBlocked: "Internet blocked",
    internetAlwaysAllowed: "Internet always allowed",
    internetAlwaysBlocked: "Internet always blocked",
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
    devicesIntro: "All devices in your IoT Wi-Fi. Name them, block them or allow them internet access here.",
    devicesIntroViewer: "All devices in the IoT Wi-Fi.",
    wifiIntro: "Name, password and radio settings of your IoT Wi-Fi.",
    networkIntro: "What the devices may reach, which addresses they get, and where names lead.",
    systemIntro: "Backup and settings of the app.",
    accessTitle: "Access",
    accessHint: "Applies to all devices. Internet access can be set differently for each device.",
    addressesTitle: "Mode and addresses",
    addressesHint: "How the devices join the network, and which IP addresses they get (DHCP).",
    diagnosticsTitle: "DNS diagnostics",
    transactionRestores: "Then also restored: {areas}.",
    transactionInterface: "The adapter in the backup isn't available here, another one is used.",
    transactionChannel: "The channel in the backup can't be used here right now: it is chosen automatically.",
    backup: "Backup",
    backupHint: "Saves devices, DNS and router settings in one file.",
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
    mode: "Netzwerkmodus",
    routerMode: "Router",
    bridgeMode: "Bridge",
    channel24: "Kanal für 2,4 GHz",
    channel5: "Kanal für 5 GHz",
    country: "WLAN-Land",
    selectCountry: "Land auswählen",
    channelsUnverified: "Kanäle für Adapter und Land nicht prüfbar. Zuerst Auto anwenden und anschließend erneut prüfen.",
    channelUnavailable: "Gespeicherter Kanal nicht verfügbar oder nicht geprüft",
    chooseAvailableChannel: "Wähle Auto oder einen geprüften Kanal.",
    apAddress: "Access-Point-Adresse",
    netmask: "Netzmaske",
    dhcpStart: "DHCP-Start",
    dhcpEnd: "DHCP-Ende",
    leaseHours: "DHCP-Lease (Stunden)",
    upstreamInterface: "Verbindung zum Heimnetz",
    uplinkAutomatic: "Automatisch (empfohlen)",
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
    restrictDnsHint: "Geräte ohne Internet erhalten automatisch nur lokales DNS und können so auch darüber keine Daten nach außen senden.",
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
    internetAllowed: "Internet erlaubt",
    internetBlocked: "Internet blockiert",
    internetAlwaysAllowed: "Internet immer erlaubt",
    internetAlwaysBlocked: "Internet immer blockiert",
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
    blockDeviceSetting: "Dieses Gerät blockieren",
    blockDeviceHint: "Verhindert, dass sich das Gerät verbindet.",
    forgetDevice: "Gerät löschen?",
    forgetText: "Name, reservierte Adresse, Blockierung und Einstellungen werden entfernt. Das Gerät erscheint bei einer neuen Verbindung wieder.",
    forget: "Löschen",
    agoTemplate: "vor {duration}",
    never: "nie",
    noSearchResults: "Kein Gerät entspricht der Suche.",
    noConnected: "Kein Gerät ist verbunden.",
    noBlocked: "Kein Gerät ist blockiert.",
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
    devicesIntro: "Alle Geräte in deinem IoT-WLAN. Hier gibst du ihnen Namen, sperrst sie oder erlaubst Internet.",
    devicesIntroViewer: "Alle Geräte im IoT-WLAN.",
    wifiIntro: "Name, Passwort und Funkeinstellungen deines IoT-WLANs.",
    networkIntro: "Was die Geräte erreichen dürfen, welche Adressen sie bekommen und wohin Namen führen.",
    systemIntro: "Sicherung und Einstellungen der App.",
    accessTitle: "Zugriff",
    accessHint: "Gilt für alle Geräte. Den Internetzugriff kannst du pro Gerät abweichend einstellen.",
    addressesTitle: "Modus und Adressen",
    addressesHint: "Wie die Geräte ins Netz kommen und welche IP-Adressen sie erhalten (DHCP).",
    diagnosticsTitle: "DNS-Diagnose",
    transactionRestores: "Danach wird noch wiederhergestellt: {areas}.",
    transactionInterface: "Der Adapter aus der Sicherung ist hier nicht vorhanden, es wird ein anderer verwendet.",
    transactionChannel: "Der Kanal aus der Sicherung ist hier gerade nicht nutzbar: Er wird automatisch gewählt.",
    backup: "Sicherung",
    backupHint: "Sichert Geräte, DNS und Router-Einstellungen in einer Datei.",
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
  "--ha-color-on-success-normal", "--ha-card-border-radius", "--ha-font-family-body",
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

function applyTranslations() {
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
  internet: "M16.36,14C16.44,13.34 16.5,12.68 16.5,12C16.5,11.32 16.44,10.66 16.36,10H19.74C19.9,10.64 20,11.31 20,12C20,12.69 19.9,13.36 19.74,14M14.59,19.56C15.19,18.45 15.65,17.25 15.97,16H18.92C17.96,17.65 16.43,18.93 14.59,19.56M14.34,14H9.66C9.56,13.34 9.5,12.68 9.5,12C9.5,11.32 9.56,10.65 9.66,10H14.34C14.43,10.65 14.5,11.32 14.5,12C14.5,12.68 14.43,13.34 14.34,14M12,19.96C11.17,18.76 10.5,17.43 10.09,16H13.91C13.5,17.43 12.83,18.76 12,19.96M8,8H5.08C6.03,6.34 7.57,5.06 9.4,4.44C8.8,5.55 8.35,6.75 8,8M5.08,16H8C8.35,17.25 8.8,18.45 9.4,19.56C7.57,18.93 6.03,17.65 5.08,16M4.26,14C4.1,13.36 4,12.69 4,12C4,11.31 4.1,10.64 4.26,10H7.64C7.56,10.66 7.5,11.32 7.5,12C7.5,12.68 7.56,13.34 7.64,14M12,4.03C12.83,5.23 13.5,6.57 13.91,8H10.09C10.5,6.57 11.17,5.23 12,4.03M18.92,8H15.97C15.65,6.75 15.19,5.55 14.59,4.44C16.43,5.07 17.96,6.34 18.92,8M12,2C6.47,2 2,6.5 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z",
  noInternet: "M9.4 4.44C9.19 4.83 9 5.23 8.84 5.64L10.37 7.17C10.78 6.05 11.33 5 12 4.03C12.83 5.23 13.5 6.57 13.91 8H11.2L13.2 10H14.34C14.4 10.41 14.44 10.84 14.47 11.27L16.44 13.24C16.47 12.83 16.5 12.42 16.5 12C16.5 11.32 16.44 10.66 16.36 10H19.74C19.9 10.64 20 11.31 20 12S19.9 13.36 19.74 14H17.2L20.5 17.28C21.44 15.75 22 13.94 22 12C22 6.5 17.5 2 12 2C10.06 2 8.25 2.56 6.72 3.5L8.18 5C8.57 4.77 9 4.58 9.4 4.44M18.92 8H15.97C15.65 6.75 15.19 5.55 14.59 4.44C16.43 5.07 17.96 6.34 18.92 8M2.39 1.73L1.11 3L4.06 5.95C2.77 7.63 2 9.73 2 12C2 17.5 6.5 22 12 22C14.28 22 16.37 21.23 18.06 19.95L20.84 22.73L22.11 21.46L2.39 1.73M5.5 7.37L6.11 8H5.08C5.2 7.78 5.34 7.58 5.5 7.37M4.26 14C4.1 13.36 4 12.69 4 12S4.1 10.64 4.26 10H7.64C7.56 10.66 7.5 11.32 7.5 12S7.56 13.34 7.64 14H4.26M5.08 16H8C8.35 17.25 8.8 18.45 9.4 19.56C7.57 18.93 6.03 17.65 5.08 16M9.5 12C9.5 11.8 9.5 11.61 9.53 11.42L12.11 14H9.66C9.56 13.34 9.5 12.68 9.5 12M12 19.96C11.17 18.76 10.5 17.43 10.09 16H13.91C13.5 17.43 12.83 18.76 12 19.96M14.59 19.56C14.96 18.88 15.26 18.15 15.5 17.41L16.62 18.5C16 18.95 15.32 19.31 14.59 19.56Z",
  pin: "M16,12V4H17V2H7V4H8V12L6,14V16H11.2V22H12.8V16H18V14L16,12Z",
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

function signalBars(dbm) {
  if (dbm == null) return null;
  const level = dbm >= -55 ? 4 : dbm >= -65 ? 3 : dbm >= -75 ? 2 : 1;
  const bars = el("span", { class: `bars${level <= 2 ? " weak" : ""}`, "aria-hidden": "true" });
  for (let i = 1; i <= 4; i++) bars.append(el("i", { class: i <= level ? "lit" : "" }));
  return el("span", { class: "num" }, bars, `${dbm} dBm`);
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
  if (access?.admin) meta.replaceChildren(
    el("span", { text: [ap.interface, ap.country, `${ap.band} GHz`,
      `${t("channel")} ${ap.channel}`].filter(Boolean).join(" · ") }),
    el("span", { text: ap.mode === "bridge"
      ? t("bridgedTo", { network: ap.network, upstream: ap.upstream }) : ap.address }),
    el("span", { text: `DHCP ${addressRange(ap.dhcp_range)}` }),
    ap.started_at ? el("span", { text: `${t("up")} ${duration(state.now - ap.started_at)}` }) : null,
  );
  showStatus(ap.running ? "running" : "stopped", ap.running ? "ok" : "bad");
  $("error").hidden = !ap.error;
  $("error").textContent = ap.error || "";

  $("count-online").textContent = state.counts.online;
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

// A symbol of the list on a phone. Tapping it says what it means.
function symbol(name, label, extra = "") {
  return el("span", { class: `symbol in-list ${extra}`, role: "img", "aria-label": label, title: label,
    onclick: () => toast(label) }, icon(name));
}

function row(c) {
  const classes = [c.online ? "online" : "offline", c.blocked ? "blocked" : ""].join(" ");
  const name = el("div", { class: "name" }, c.name || t("unnamedDevice"));
  if (c.blocked) name.append(el("span", { class: "tag bad", text: t("blocked") }));
  const secondary = [c.custom_name && c.hostname && c.hostname !== c.custom_name ? c.hostname : null, c.mac]
    .filter(Boolean).join(" · ");
  const device = el("div", { class: "device" }, el("span", { class: "dot" }),
    el("div", {}, name, el("div", { class: `sub mono${c.name ? " details" : ""}`, text: secondary })));

  const ip = el("span", { class: "mono", text: c.ip || "–" });
  const ipCell = el("td", { class: "ip-cell", "data-label": "IP" }, ip);
  if (c.reserved_ip) ipCell.append(symbol("pin", t("reserved")), el("span", {
    class: "tag in-table", title: t("reservedAddress"), text: t("reserved"),
  }));
  if (c.dns === "rewrite" && c.dns_rules?.length) {
    ipCell.append(el("span", {
      class: "tag in-table", title: t("dnsRewriteRules"), text: t("dnsRewrite"),
    }));
    name.append(el("span", {
      class: "tag in-list", title: t("dnsRewriteRules"), text: "DNS", onclick: () => toast(t("dnsRewriteRules")),
    }));
  }
  const internetState = c.internet === "allow"
    ? { label: t("alwaysAllow"), full: t("internetAlwaysAllowed"), className: "ok" }
    : c.internet === "deny"
      ? { label: t("alwaysBlock"), full: t("internetAlwaysBlocked"), className: "bad" }
      : {
          label: state.ap.client_internet ? t("standardAllowed") : t("standardBlocked"),
          full: state.ap.client_internet ? t("internetAllowed") : t("internetBlocked"),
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
    el("td", { class: "num", "data-label": c.online ? t("connected") : "", text: connected }),
    el("td", { class: "num traffic", "data-label": c.online ? t("traffic") : "", text: traffic }),
    el("td", { class: "internet-cell", "data-label": t("internet") }, el("span", {
      class: "internet-status",
      title: t("internetState"),
    }, el("span", { class: `tag in-table ${internetState.className}`, text: internetState.label }),
      symbol(internetState.className === "ok" ? "internet" : "noInternet", internetState.full, internetState.className))),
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

function renderIntro() {
  $("devices-intro").textContent = access ? t(access.admin ? "devicesIntro" : "devicesIntroViewer") : "";
}

async function loadAccess() {
  access = await api("GET", "api/access");
  $("page-nav").hidden = !access.admin;
  $("access-note").hidden = access.verified;
  renderIntro();
  if (access.admin) refreshTransaction();
}

// The devices of the last successful refresh, shown until the first one of this
// visit is done. Only what every user may see: browsers can be shared.
const DEVICES_CACHE = "wifi-router-devices";
const CACHED_AP_FIELDS = ["ssid", "running", "client_internet", "client_lan"];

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
  return adapter.ap_mode_supported ? ["adapterSuitable", "ok"] : ["adapterUnknown", ""];
}

function renderAdapterStatus() {
  const adapter = adapterInventory.find(({ name }) => name === $("setting-interface").value);
  const status = adapter ? adapterState(adapter)
    : adapterInventory.length ? null : ["adapterNone", "bad"];
  $("adapter-status").hidden = !status;
  if (!status) return;
  const [name, color] = status;
  $("adapter-status").replaceChildren(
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
        text: status ? `${adapter.name} – ${t(status[0])}` : adapter.name,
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
    if (result.transaction) {
      currentSettings = result.settings;
      renderSettingsTransaction(result);
    }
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
  const warning = $("channel-warning");
  warning.textContent = t("channelsUnverified");
  warning.hidden = false;
  const country = form.elements.country_select.value;
  const adapter = form.elements.interface.value;
  if (!country || !adapter) return;
  try {
    const params = new URLSearchParams({ interface: adapter, country });
    const result = await api("GET", `api/channels?${params}`);
    if (request !== channelRequest) return;
    channelAvailability = result.channels;
    warning.hidden = !result.error;
    if (result.error) warning.textContent = `${t("channelsUnverified")} ${result.error}`;
  } catch (err) {
    if (request !== channelRequest) return;
    warning.textContent = `${t("channelsUnverified")} ${err.message}`;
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
    channel_24: "Select a 2.4 GHz channel or Auto. Hardware and the rules of your country limit availability.",
    channel_5: "Select a 5 GHz channel or Auto. Hardware and the rules of your country limit availability.",
    country_select: "Choose the country where the adapter operates. An incorrect country can prevent operation.",
    address: "Gateway IPv4 address of the separate router-mode network.",
    netmask: "IPv4 netmask of the separate router-mode network.",
    dhcp_start: "First DHCP address. Set automatically to match the router's address until you change it. In bridge mode, reserve a range outside the LAN DHCP pool.",
    dhcp_end: "Last DHCP address. Set automatically to match the router's address until you change it. In bridge mode, use an unused address in the home network.",
    lease_hours: "How long a DHCP lease is valid, in hours; at least 1.",
    upstream_interface: "The network port of your Home Assistant host through which the Wi-Fi devices reach the home network and the internet. Automatic uses the one Home Assistant itself uses. Only choose another one if the host has several connections and the wrong one is used.",
    hide_ssid: "Do not broadcast the network name. Devices must already know it.",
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
    channel_24: "2,4-GHz-Kanal oder Auto. Hardware und die Regeln deines Landes begrenzen die Auswahl.",
    channel_5: "5-GHz-Kanal oder Auto. Hardware und die Regeln deines Landes begrenzen die Auswahl.",
    country_select: "Land auswählen, in dem der Adapter betrieben wird. Ein falsches Land kann den Betrieb verhindern.",
    address: "IPv4-Gateway-Adresse des getrennten Netzwerks im Router-Modus.",
    netmask: "IPv4-Netzmaske des getrennten Netzwerks im Router-Modus.",
    dhcp_start: "Erste DHCP-Adresse. Passt sich automatisch der Router-Adresse an, bis du sie änderst. Im Bridge-Modus einen Bereich außerhalb des LAN-DHCP-Pools reservieren.",
    dhcp_end: "Letzte DHCP-Adresse. Passt sich automatisch der Router-Adresse an, bis du sie änderst. Im Bridge-Modus eine freie Adresse im Heimnetz verwenden.",
    lease_hours: "Gültigkeitsdauer einer DHCP-Lease in Stunden; mindestens 1.",
    upstream_interface: "Der Netzwerkanschluss deines Home-Assistant-Geräts, über den die WLAN-Geräte ins Heimnetz und ins Internet kommen. Automatisch nimmt den, den Home Assistant selbst nutzt. Wähle nur dann einen anderen, wenn das Gerät mehrere Verbindungen hat und die falsche benutzt wird.",
    hide_ssid: "WLAN-Namen nicht aussenden. Geräte müssen ihn bereits kennen.",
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
    if (!field.name || field.type === "submit" || field.type === "button") continue;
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
  $("open-restore").disabled = pending;
  for (const form of settingsForms()) {
    for (const field of form.elements) {
      if (!field.classList.contains("router-field-info-button")) field.disabled = pending;
    }
  }
  if (pending) {
    $("transaction-countdown").textContent = t("transactionSeconds", {
      seconds: settingsTransaction.seconds_remaining,
    });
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
  $("restrict-dns-hint").hidden = state?.ap?.mode === "bridge";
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
  for (const button of document.querySelectorAll(".page-nav button")) {
    const active = button.dataset.page === page;
    button.classList.toggle("active", active);
    $(`${button.dataset.page}-page`).hidden = !active;
  }
  if (page === "network") refreshDns();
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
$("search").addEventListener("input", () => state && render());
function updateLanguage() {
  if (detectLanguage() === language) return;
  language = detectLanguage();
  if (countryCodes) renderCountries();
  renderUplinks();
  applyTranslations();
  renderIntro();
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
