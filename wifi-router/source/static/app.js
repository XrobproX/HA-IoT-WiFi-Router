"use strict";
// Device names come from the clients (DHCP), so text is always set with
// textContent, never as HTML.

const $ = (id) => document.getElementById(id);
const TRANSLATIONS = {
  en: {
    language: "Language",
    loading: "Loading…",
    connected: "Connected",
    knownDevices: "Known devices",
    blocked: "Blocked",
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
    deviceConfiguration: "Device configuration",
    configurationHint: "Download or restore all device settings.",
    close: "Close",
    backup: "Backup",
    restore: "Restore",
    backupHint: "Save the current device configuration as JSON.",
    restoreHint: "Replace the device configuration from a JSON file.",
    backupDone: "Device configuration downloaded.",
    restoreConfirm: "Restore device configuration?",
    restoreText: "The current device configuration will be replaced by this backup.",
    restoreDone: "Device configuration restored.",
    invalidBackup: "The selected file is not a valid Wi-Fi Router backup.",
    footnote: "Network settings (name, passphrase, addresses, internet and LAN access) are in the app's <strong>Configuration</strong> tab. Changes here apply right away.",
    editDevice: "Edit device",
    name: "Name",
    namePlaceholder: "e.g. Kitchen lamp",
    reservedIp: "Reserved IP address",
    freeAddress: "Any free address",
    useCurrent: "Use current",
    dns: "DNS",
    defaultDns: "Default DNS",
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
    stopped: "Stopped",
    unreachable: "Unreachable",
    allowed: "Always allow",
    unnamedDevice: "Unnamed device",
    reservedAddress: "Reserved address",
    reserved: "reserved",
    internetAccess: "Internet access",
    internetState: "Internet status",
    standardAllowed: "Standard (allowed)",
    standardBlocked: "Standard (blocked)",
    defaultWithState: "Default (add-on: {state})",
    alwaysAllow: "Always allow",
    alwaysBlock: "Always block",
    renameDevice: "Rename or reserve an address",
    disconnectDevice: "Disconnect (it may reconnect)",
    disconnectText: "{device} will be disconnected. It may reconnect automatically.",
    disconnectAction: "Disconnect",
    unblock: "Unblock",
    blockDevice: "Block device?",
    block: "Always block",
    blockDeviceSetting: "Block this device",
    blockDeviceHint: "Prevents the device from connecting.",
    blockText: "{device} is disconnected and can't connect again until you unblock it.",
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
    editHint: "Within {network}. A connected device reconnects to get its new address.",
    enterRule: "Enter both a domain and target IP.",
    invalidDomain: "Enter a valid domain, e.g. api.example.com.",
    invalidDnsIp: "Enter a valid IPv4 address, e.g. 192.168.50.10.",
    addPendingRule: "Add the DNS rule before saving, or clear both fields.",
    duplicateRule: "A rule for '{domain}' already exists.",
  },
  de: {
    language: "Sprache",
    loading: "Wird geladen…",
    connected: "Verbunden",
    knownDevices: "Bekannte Geräte",
    blocked: "Blockiert",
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
    deviceConfiguration: "Gerätekonfiguration",
    configurationHint: "Alle Geräteeinstellungen sichern oder wiederherstellen.",
    close: "Schließen",
    backup: "Sicherung",
    restore: "Wiederherstellen",
    backupHint: "Aktuelle Gerätekonfiguration als JSON speichern.",
    restoreHint: "Gerätekonfiguration aus einer JSON-Datei ersetzen.",
    backupDone: "Gerätekonfiguration heruntergeladen.",
    restoreConfirm: "Gerätekonfiguration wiederherstellen?",
    restoreText: "Die aktuelle Gerätekonfiguration wird durch diese Sicherung ersetzt.",
    restoreDone: "Gerätekonfiguration wiederhergestellt.",
    invalidBackup: "Die ausgewählte Datei ist keine gültige Wi-Fi-Router-Sicherung.",
    footnote: "Netzwerkeinstellungen (Name, Passphrase, Adressen, Internet- und LAN-Zugriff) befinden sich im <strong>Konfiguration</strong>-Tab. Änderungen hier werden sofort angewendet.",
    editDevice: "Gerät bearbeiten",
    name: "Name",
    namePlaceholder: "z. B. Küchenlampe",
    reservedIp: "Reservierte IP-Adresse",
    freeAddress: "Beliebige freie Adresse",
    useCurrent: "Aktuelle verwenden",
    dns: "DNS",
    defaultDns: "Standard-DNS",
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
    stopped: "Gestoppt",
    unreachable: "Nicht erreichbar",
    allowed: "Immer erlauben",
    unnamedDevice: "Unbenanntes Gerät",
    reservedAddress: "Reservierte Adresse",
    reserved: "reserviert",
    internetAccess: "Internetzugriff",
    internetState: "Internetstatus",
    standardAllowed: "Standard (erlaubt)",
    standardBlocked: "Standard (blockiert)",
    defaultWithState: "Standard (Add-on: {state})",
    alwaysAllow: "Immer erlauben",
    alwaysBlock: "Immer blockieren",
    renameDevice: "Umbenennen oder Adresse reservieren",
    disconnectDevice: "Trennen (mögliche automatische Wiederverbindung)",
    disconnectText: "{device} wird getrennt. Es kann sich automatisch wieder verbinden.",
    disconnectAction: "Trennen",
    unblock: "Entblocken",
    blockDevice: "Gerät blockieren?",
    block: "Immer blockieren",
    blockDeviceSetting: "Dieses Gerät blockieren",
    blockDeviceHint: "Verhindert, dass sich das Gerät verbindet.",
    blockText: "{device} wird getrennt und kann erst nach dem Entblocken wieder verbinden.",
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
    editHint: "Innerhalb von {network}. Ein verbundenes Gerät verbindet sich neu, um die neue Adresse zu erhalten.",
    enterRule: "Domain und Ziel-IP eingeben.",
    invalidDomain: "Gib eine gültige Domain ein, z. B. api.example.com.",
    invalidDnsIp: "Gib eine gültige IPv4-Adresse ein, z. B. 192.168.50.10.",
    addPendingRule: "Füge die DNS-Regel vor dem Speichern hinzu oder leere beide Felder.",
    duplicateRule: "Eine Regel für '{domain}' existiert bereits.",
  },
};

let language = localStorage.getItem("wifi-router-language")
  || (navigator.language.toLowerCase().startsWith("de") ? "de" : "en");
if (!TRANSLATIONS[language]) language = "en";

function t(key, values = {}) {
  let text = TRANSLATIONS[language][key] || TRANSLATIONS.en[key] || key;
  for (const [name, value] of Object.entries(values)) {
    text = text.replaceAll(`{${name}}`, value);
  }
  return text;
}

function applyTranslations() {
  document.documentElement.lang = language;
  $("language").value = language;
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    node.textContent = t(node.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
    node.placeholder = t(node.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
    node.setAttribute("aria-label", t(node.dataset.i18nAria));
  });
  document.querySelectorAll("[data-i18n-html]").forEach((node) => {
    node.innerHTML = t(node.dataset.i18nHtml);
  });
  if (state && $("edit-form")?.internet) {
    $("edit-form").internet.options[0].textContent = t("defaultWithState", {
      state: state.ap.client_internet ? t("alwaysAllow") : t("alwaysBlock"),
    });
  }
}
const ICONS = {
  edit: "M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25M20.71 7.04a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z",
  kick: "M16 17v-3H9v-4h7V7l5 5-5 5M14 2a2 2 0 0 1 2 2v2h-2V4H5v16h9v-2h2v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9z",
  block: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20M4 12a8 8 0 0 1 12.9-6.32L5.68 16.9A7.95 7.95 0 0 1 4 12m8 8a7.95 7.95 0 0 1-4.9-1.68L18.32 7.1A8 8 0 0 1 12 20z",
  unblock: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m-2 15-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z",
  forget: "M19 4h-3.5l-1-1h-5l-1 1H5v2h14M6 19a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V7H6v12z",
};

let state = null;
let filter = "online";
let editing = null;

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

// Rendering

function render() {
  const ap = state.ap;
  $("ssid").textContent = ap.ssid;
  document.title = `${ap.ssid} · Wi-Fi Router`;
  const meta = $("meta");
  meta.replaceChildren(
    el("span", { text: `${ap.interface} · ${ap.band} GHz · ${t("channel")} ${ap.channel}` }),
    el("span", { text: ap.mode === "bridge"
      ? t("bridgedTo", { network: ap.network, upstream: ap.upstream }) : ap.address }),
    el("span", { text: `DHCP ${ap.dhcp_range[0]} – ${ap.dhcp_range[1]}` }),
    ap.started_at ? el("span", { text: `${t("up")} ${duration(state.now - ap.started_at)}` }) : null,
  );
  const status = $("status");
  status.textContent = ap.running ? t("running") : t("stopped");
  status.className = `pill ${ap.running ? "ok" : "bad"}`;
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

function row(c) {
  const classes = [c.online ? "online" : "offline", c.blocked ? "blocked" : ""].join(" ");
  const name = el("div", { class: "name" }, c.name || t("unnamedDevice"));
  if (c.blocked) name.append(el("span", { class: "tag bad", text: t("blocked") }));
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

  const actions = el("td", { class: "actions" },
    iconButton("edit", t("renameDevice"), () => openEdit(c)),
    !c.online ? iconButton("forget", t("forget"), () => confirmAction(t("forgetDevice"),
      t("forgetText"), t("forget"), () => forget(c)), "danger") : null,
  );

  return el("tr", { class: classes },
    el("td", { class: "c-device" }, device),
    ipCell,
    el("td", { "data-label": t("signal") }, c.online ? signalBars(c.signal) : null),
    el("td", { class: "num", "data-label": c.online ? t("connected") : "", text: connected }),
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
  if (!response.ok) throw new Error(data.error || `${response.status} ${response.statusText}`);
  return data;
}

async function refresh() {
  try {
    state = await api("GET", "api/state");
    render();
  } catch (err) {
    $("status").textContent = t("unreachable");
    $("status").className = "pill bad";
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

async function backupConfig() {
  try {
    const data = await api("GET", "./api/clients/config");
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `wifi-router-clients-${new Date().toISOString().slice(0, 10)}.json`;
    link.click();
    URL.revokeObjectURL(url);
    toast(t("backupDone"));
  } catch (err) {
    toast(err.message);
  }
}

async function restoreConfig(file) {
  let data;
  try {
    data = JSON.parse(await file.text());
  } catch {
    toast(t("invalidBackup"));
    return;
  }
  confirmAction(t("restoreConfirm"), t("restoreText"), t("restore"), async () => {
    try {
      await api("POST", "./api/clients/config", data);
      await refresh();
      toast(t("restoreDone"));
    } catch (err) {
      toast(err.message);
    }
  });
}

// Dialogs

function confirmAction(title, text, okLabel, action) {
  $("confirm-title").textContent = title;
  $("confirm-text").textContent = text;
  $("confirm-ok").textContent = okLabel;
  const dialog = $("confirm");
  dialog.onclose = () => { if (dialog.returnValue === "ok") action(); };
  dialog.returnValue = "";
  dialog.showModal();
}

function openEdit(c) {
  editing = c;
  const form = $("edit-form");
  form.device_name.value = c.custom_name || "";
  form.device_name.placeholder = c.hostname || t("namePlaceholder");
  form.reserved_ip.value = c.reserved_ip || "";
  form.internet.value = c.internet || "default";
  form.internet.options[0].textContent = t("defaultWithState", {
    state: state.ap.client_internet ? t("alwaysAllow") : t("alwaysBlock"),
  });
  form.dns.value = c.dns || "default";
  form.dns_domain.value = "";
  form.dns_ip.value = "";
  form.blocked.checked = c.blocked;
  editingDnsRules = (c.dns_rules || []).map((rule) => ({ ...rule }));
  renderEditingDnsRules();
  $("edit-dns-rules").hidden = form.dns.value !== "rewrite";
  $("disconnect-device").hidden = !c.online || c.blocked;
  $("edit-mac").textContent = `${c.mac}${c.ip ? " · " + c.ip : ""}`;
  $("use-current").hidden = !c.ip;
  const within = state.ap.mode === "bridge" ? `${state.ap.dhcp_range[0]} – ${state.ap.dhcp_range[1]}` : state.ap.address;
  $("edit-hint").textContent = t("editHint", { network: within });
  $("edit-error").hidden = true;
  $("edit-dns-error").hidden = true;
  $("edit").returnValue = "";
  $("edit").showModal();
}

let editingDnsRules = [];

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
        renderEditingDnsRules();
      }, "danger"))));
  $("edit-dns-empty").hidden = editingDnsRules.length > 0;
}

$("use-current").addEventListener("click", () => {
  if (editing && editing.ip) $("edit-form").reserved_ip.value = editing.ip;
});

$("edit-form").dns.addEventListener("change", (event) => {
  $("edit-dns-rules").hidden = event.target.value !== "rewrite";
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
  form.dns_domain.value = "";
  form.dns_ip.value = "";
  $("edit-dns-error").hidden = true;
  $("edit-error").hidden = true;
  renderEditingDnsRules();
});

$("edit-form").addEventListener("submit", async (event) => {
  if (event.submitter && event.submitter.value !== "save") return;
  event.preventDefault();
  const form = event.target;
  if (form.dns.value === "rewrite" && (form.dns_domain.value.trim() || form.dns_ip.value.trim())) {
    $("edit-error").textContent = t("addPendingRule");
    $("edit-error").hidden = false;
    return;
  }
  const result = await update(editing, {
    name: form.device_name.value,
    reserved_ip: form.reserved_ip.value,
    internet: form.internet.value,
    dns: form.dns.value,
    dns_rules: editingDnsRules,
    blocked: form.blocked.checked,
  });
  if (result === true) {
    $("edit").close();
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
$("search").addEventListener("input", () => state && render());
$("config-menu").addEventListener("click", () => $("config").showModal());
$("config-close").addEventListener("click", () => $("config").close());
$("backup-config").addEventListener("click", async () => {
  await backupConfig();
  $("config").close();
});
$("restore-config").addEventListener("click", () => {
  $("config").close();
  $("restore-file").click();
});
$("restore-file").addEventListener("change", (event) => {
  const [file] = event.target.files;
  if (file) restoreConfig(file);
  event.target.value = "";
});
$("language").addEventListener("change", (event) => {
  language = event.target.value;
  localStorage.setItem("wifi-router-language", language);
  applyTranslations();
  if (state) render();
});

applyTranslations();
refresh();
setInterval(() => {
  // Don't redraw under an open dialog or a focused control
  if (!document.querySelector("dialog[open]") && document.activeElement?.tagName !== "SELECT") refresh();
}, 5000);
