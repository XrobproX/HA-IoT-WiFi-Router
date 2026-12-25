"""Choose an access-point channel from a Wi-Fi scan and optional Zigbee channel."""

import logging
import re
import subprocess

log = logging.getLogger(__name__)

AUTO_CHANNELS = {
    "2.4": (1, 6, 11),
    # Avoid DFS channels: they require radar detection and can delay startup.
    "5": (36, 40, 44, 48, 149, 153, 157, 161, 165, 169, 173, 177),
}
MANUAL_CHANNELS = {
    # Channel 14 requires 802.11b, while hostapd is configured for 802.11g/n.
    "2.4": frozenset(range(1, 14)),
    "5": frozenset((36, 40, 44, 48, 52, 56, 60, 64, 100, 104, 108, 112, 116,
                    120, 124, 128, 132, 136, 140, 144, 149, 153, 157, 161, 165,
                    169, 173, 177)),
}


def _iw(*args):
    try:
        result = subprocess.run(["iw", *args], capture_output=True, text=True, timeout=45)
    except (OSError, subprocess.TimeoutExpired) as err:
        raise RuntimeError(f"Wi-Fi channel scan: iw {' '.join(args)} failed: {err}") from err
    if result.returncode:
        raise RuntimeError(f"Wi-Fi channel scan: iw {' '.join(args)} failed: "
                           f"{result.stderr.strip() or result.stdout.strip() or result.returncode}")
    return result.stdout


def available_channels(phy_info, band):
    channels = {}
    for line in phy_info.splitlines():
        match = re.match(r"\s*\*\s+(\d+)(?:\.0+)?\s+MHz\s+\[(\d+)\](.*)", line)
        if not match:
            continue
        frequency, channel = int(match[1]), int(match[2])
        flags = match[3].lower()
        if (channel in AUTO_CHANNELS[band]
                and ((band == "2.4" and 2400 <= frequency < 2500)
                     or (band == "5" and 5000 <= frequency < 5900))
                and not any(flag in flags for flag in ("disabled", "no ir", "radar"))):
            channels[channel] = frequency
    return channels


def inspect_channels(interface, country):
    """Read currently effective regulatory and PHY restrictions without changing them."""
    info = _iw("dev", interface, "info")
    phy = re.search(r"(?m)^\s*wiphy\s+(\d+)\s*$", info)
    if not phy:
        raise RuntimeError("Cannot determine the adapter's PHY")
    regulatory = _iw("reg", "get")
    global_part = re.split(r"(?m)^phy#\d+", regulatory, maxsplit=1)[0]
    global_country = re.search(r"(?m)^country\s+([A-Z0-9]{2}):", global_part)
    if not global_country or global_country[1] != country:
        raise RuntimeError("Selected country is not the currently effective regulatory domain")
    phy_part = re.search(rf"(?ms)^phy#{phy[1]}\b[^\n]*\n(.*?)(?=^phy#\d+|\Z)", regulatory)
    if phy_part:
        phy_country = re.search(r"(?m)^country\s+([A-Z0-9]{2}):", phy_part[1])
        if not phy_country or phy_country[1] != country:
            raise RuntimeError("Adapter regulatory domain differs from the selected country")
    phy_info = _iw("phy", f"phy{phy[1]}", "info")
    modes = re.search(r"Supported interface modes:\s*((?:\n\s+\*.*)+)", phy_info)
    if not modes or not re.search(r"(?m)^\s+\*\s+AP\s*$", modes[1]):
        raise RuntimeError("Adapter AP-mode support is unavailable or not reported")
    channels = {"2.4": [], "5": []}
    for line in phy_info.splitlines():
        match = re.match(r"\s*\*\s+(\d+)(?:\.0+)?\s+MHz\s+\[(\d+)\](.*)", line)
        if not match:
            continue
        frequency, channel = int(match[1]), int(match[2])
        if _channel_for_frequency(frequency) != channel:
            continue
        if any(flag in match[3].lower() for flag in
               ("disabled", "no ir", "no-ir", "radar", "no 20mhz")):
            continue
        for band, allowed in MANUAL_CHANNELS.items():
            if channel in allowed and ((band == "2.4" and 2400 <= frequency < 2500)
                                       or (band == "5" and 5000 <= frequency < 5900)):
                channels[band].append(channel)
    if not any(channels.values()):
        raise RuntimeError("Adapter reported no verifiable access-point channels")
    return {band: sorted(set(values)) for band, values in channels.items()}


def scan_networks(output):
    networks = []
    for block in re.split(r"(?m)^BSS\s+", output)[1:]:
        frequency = re.search(r"(?m)^\s*freq:\s*(\d+)(?:\.0+)?\s*$", block)
        if not frequency:
            raise RuntimeError("Wi-Fi channel scan: a scan result has no frequency")
        signal = re.search(r"(?m)^\s*signal:\s*(-?\d+(?:\.\d+)?)\s*dBm", block)
        primary = int(frequency[1])
        center, width = primary, 20
        vht_width = re.search(r"channel width:.*?\((80|160) MHz\)", block)
        vht_center = re.search(r"center freq segment 1:\s*(\d+)", block)
        if primary >= 5000 and vht_width and vht_center and int(vht_center[1]):
            center = 5000 + 5 * int(vht_center[1])
            width = int(vht_width[1])
        else:
            secondary = re.search(r"secondary channel offset:\s*(above|below)", block)
            if secondary:
                center += 10 if secondary[1] == "above" else -10
                width = 40
        networks.append((primary, center, width, float(signal[1]) if signal else -90.0))
    if output.strip() and not networks:
        raise RuntimeError("Wi-Fi channel scan: unrecognized scan output")
    return networks


def _channel_for_frequency(frequency):
    if frequency == 2484:
        return 14
    if 2412 <= frequency <= 2472 and (frequency - 2407) % 5 == 0:
        return (frequency - 2407) // 5
    if 5000 <= frequency < 5900 and (frequency - 5000) % 5 == 0:
        return (frequency - 5000) // 5
    return None


def select_channel(channels, networks, band, zigbee_channel=None):
    zigbee_frequency = 2405 + 5 * (zigbee_channel - 11) if zigbee_channel else None

    def score(item):
        channel, frequency = item
        zigbee_overlap = (max(0, 12 - abs(frequency - zigbee_frequency))
                          if band == "2.4" and zigbee_frequency else 0)
        own_width = 22 if band == "2.4" else 20
        wifi_load = sum(max(0, (own_width + width) / 2 - abs(frequency - center))
                        / ((own_width + width) / 2)
                        * 10 ** ((min(signal, -30) + 100) / 20)
                        for _, center, width, signal in networks)
        return zigbee_overlap, wifi_load, channel

    return min(channels.items(), key=score)[0]


def choose(interface, band, country, zigbee_channel):
    if country:
        _iw("reg", "set", country)
    info = _iw("dev", interface, "info")
    phy = re.search(r"(?m)^\s*wiphy\s+(\d+)\s*$", info)
    if not phy:
        raise RuntimeError(f"Wi-Fi channel scan: cannot find the radio for {interface}")
    phy_info = _iw("phy", f"phy{phy[1]}", "info")
    channels = available_channels(phy_info, band)
    if not channels:
        frequencies = [line.strip() for line in phy_info.splitlines()
                       if re.search(r"\bMHz\s+\[\d+\]", line)]
        log.warning("Adapter frequencies: %s", "; ".join(frequencies) or "none reported")
        raise RuntimeError(f"Wi-Fi channel scan: no usable automatic {band} GHz channels; "
                           "check the adapter and country setting, or select a channel manually")
    log.info("Scanning nearby Wi-Fi networks on %s", interface)
    networks = scan_networks(_iw("dev", interface, "scan"))
    counts = {}
    for frequency, _, _, _ in networks:
        channel = _channel_for_frequency(frequency)
        if channel is not None:
            counts[(frequency, channel)] = counts.get((frequency, channel), 0) + 1
    summary = ", ".join(f"{freq} MHz (channel {channel}): {count}"
                        for (freq, channel), count in sorted(counts.items()))
    log.info("Wi-Fi scan: %s", summary or "no networks found")
    if zigbee_channel and band == "2.4":
        log.info("Considering Zigbee channel %s (%s MHz)", zigbee_channel,
                 2405 + 5 * (zigbee_channel - 11))
    selected = select_channel(channels, networks, band, zigbee_channel)
    log.info("Automatic channel: %s (%s MHz); available candidates: %s", selected,
             channels[selected], ", ".join(str(channel) for channel in sorted(channels)))
    return selected
