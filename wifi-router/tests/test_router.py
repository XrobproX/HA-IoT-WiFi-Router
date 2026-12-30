"""Tests of the parts that don't need a Wi-Fi adapter. Run: python3 -m unittest discover tests"""

import contextlib
import http.client
import ipaddress
import json
import os
import re
import signal
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
import urllib.request
from email.message import Message

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))

import access  # noqa: E402
import backup  # noqa: E402
import channel_scan  # noqa: E402
import config  # noqa: E402
import countries  # noqa: E402
import dnsmasq  # noqa: E402
import dns_proxy  # noqa: E402
import dns_probe  # noqa: E402
import dns_settings  # noqa: E402
import firewall  # noqa: E402
import hostapd  # noqa: E402
import main  # noqa: E402
import mqtt_ha  # noqa: E402
import netsetup  # noqa: E402
import router_manager  # noqa: E402
import router_settings  # noqa: E402
import web  # noqa: E402
from clients import ClientStore  # noqa: E402
from config import ConfigError  # noqa: E402
from router import Router  # noqa: E402

BASE = {"interface": "wlan0", "ssid": "IoT", "passphrase": "secret123"}


def cfg(**options):
    return config.parse({**BASE, **options})


def dns_values(**values):
    """The global DNS settings, by default as on a new installation."""
    return {"dns_servers": [], "lan_dns_rewrites": [],
            "diagnostic_host": "", "diagnostic_port": 0, **values}


class TestConfig(unittest.TestCase):
    def test_defaults(self):
        c = cfg()
        self.assertEqual(c.address, ipaddress.IPv4Interface("192.168.50.1/24"))
        self.assertEqual((str(c.dhcp_start), str(c.dhcp_end)), ("192.168.50.100", "192.168.50.200"))
        self.assertEqual(c.channel, 0)
        self.assertFalse(c.client_internet)

    def test_optional_advanced_options_keep_defaults_and_configured_values(self):
        c = cfg()
        self.assertEqual((c.upstream_interface, c.device_trackers, c.log_level), ("", False, "info"))
        self.assertEqual(c.lan_dns_rewrites, [])
        self.assertEqual((c.hostapd_options, c.dnsmasq_options), ([], []))
        c = cfg(upstream_interface="eth0", device_trackers=True, log_level="debug",
                hostapd_options=["wmm_enabled=0"], dnsmasq_options=["log-queries"])
        self.assertEqual((c.upstream_interface, c.device_trackers, c.log_level), ("eth0", True, "debug"))
        self.assertEqual((c.hostapd_options, c.dnsmasq_options), (["wmm_enabled=0"], ["log-queries"]))

    def test_lan_dns_rewrites_are_validated_and_normalized(self):
        rules = [{"domain": " API-R.HA-KP.DE. ", "ip": "192.168.50.1"}]
        self.assertEqual(cfg(lan_dns_rewrites=rules).lan_dns_rewrites, [
            {"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"},
        ])
        for rules in (
                "api-r.ha-kp.de",
                [{"domain": "bad_domain", "ip": "192.168.50.1"}],
                [{"domain": "api-r.ha-kp.de", "ip": "invalid"}],
                [{"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"},
                 {"domain": "API-R.HA-KP.DE", "ip": "192.168.50.2"}],
                [{"domain": "api-r.ha-kp.de", "ip": "192.168.50.1", "extra": True}],
        ):
            with self.subTest(rules=rules), self.assertRaises(ConfigError):
                cfg(lan_dns_rewrites=rules)

    def test_channel_options(self):
        self.assertEqual(cfg(channel_24="auto", channel_5="36").channel, 0)
        self.assertEqual(cfg(channel_24="11", channel_5="40").channel, 11)
        self.assertEqual(cfg(band="5", channel_24="11", channel_5="40").channel, 40)
        self.assertEqual(cfg(channel_24="11", zigbee_channel=25).zigbee_channel, 25)
        self.assertEqual(cfg(zigbee_channel="11").zigbee_channel, 11)
        self.assertEqual(cfg(zigbee_channel="26").zigbee_channel, 26)
        for value in (None, "", "none"):
            self.assertIsNone(cfg(zigbee_channel=value).zigbee_channel)
        self.assertEqual(cfg(channel=6).channel, 0)
        for options in ({"channel_24": "bad"}, {"channel_24": "0"},
                        {"band": "5", "channel_5": "0"}, {"zigbee_channel": 10},
                        {"zigbee_channel": 27}, {"zigbee_channel": "bad"}):
            with self.subTest(options=options), self.assertRaises(ConfigError):
                cfg(**options)

    def test_country_selection(self):
        for value in ("none", None):
            self.assertEqual(cfg(country_select=value).country, "")
        self.assertEqual(cfg(country_select="DE (Deutschland)").country, "DE")
        self.assertEqual(cfg(country_select="AT (Österreich)").country, "AT")
        self.assertEqual(cfg(country="DE").country, "")
        for value in ("de (Deutschland)", "DE (Deutschland)\nUS"):
            with self.subTest(value=value), self.assertRaises(ConfigError):
                cfg(country_select=value)
        self.assertEqual(cfg(country_select="DE").country, "DE")

    def test_dhcp_range_follows_address(self):
        c = cfg(address="11.0.0.1")
        self.assertEqual((str(c.dhcp_start), str(c.dhcp_end)), ("11.0.0.100", "11.0.0.200"))
        c = cfg(address="10.1.1.150")
        self.assertEqual(str(c.dhcp_start), "10.1.1.151")
        c = cfg(address="10.1.1.1", netmask="255.255.255.240")
        self.assertEqual((str(c.dhcp_start), str(c.dhcp_end)), ("10.1.1.8", "10.1.1.14"))

    def test_quoted_address(self):
        # Issue #29: an address that came quoted
        self.assertEqual(str(cfg(address="'192.168.2.1'").gateway), "192.168.2.1")

    def test_invalid(self):
        for options, message in [
            ({"passphrase": "short"}, "passphrase"),
            ({"ssid": ""}, "ssid"),
            ({"address": "192.168.1.300"}, "address"),
            ({"address": "192.168.50.0"}, "network's own address"),
            ({"netmask": "255.0.255.0"}, "netmask"),
            ({"channel_24": 40}, "channel_24"),
            ({"band": "5", "channel_5": 6}, "channel_5"),
            ({"country_select": "NLD"}, "country_select"),
            ({"dhcp_start": "192.168.50.1"}, "includes the address"),
            ({"dhcp_start": "192.168.51.10"}, "dhcp_start"),
            ({"hostapd_options": ["a=1\nb=2"]}, "one line"),
            ({"interface": "wlan0; reboot"}, "interface"),
        ]:
            with self.subTest(options=options), self.assertRaisesRegex(ConfigError, message):
                cfg(**options)

    def test_hex_psk(self):
        self.assertEqual(len(cfg(passphrase="a" * 64).passphrase), 64)


class TestHostapd(unittest.TestCase):
    def test_conf(self):
        text = hostapd.hostapd_conf(cfg(channel_24=6, country_select="NL (Niederlande)", hide_ssid=True,
                                       hostapd_options=["wmm_enabled=0"]),
                                    "/run/hostapd", "/data/blocked.txt")
        lines = text.splitlines()
        for line in ("interface=wlan0", "ssid=IoT", "wpa_passphrase=secret123", "channel=6",
                     "hw_mode=g", "country_code=NL", "ignore_broadcast_ssid=1",
                     "deny_mac_file=/data/blocked.txt", "ctrl_interface=/run/hostapd"):
            self.assertIn(line, lines)
        # The user's options come last, so they win
        self.assertEqual(lines[-1], "wmm_enabled=0")

    def test_5ghz(self):
        text = hostapd.hostapd_conf(cfg(band="5", channel_5=36), "/c", "/d")
        self.assertIn("hw_mode=a", text)
        self.assertIn("channel=36", text)

    def test_parse_sta(self):
        reply = ("aa:BB:cc:00:11:22\nflags=[AUTH][ASSOC][AUTHORIZED]\nrx_bytes=1000\ntx_bytes=2000\n"
                 "signal=-61\nconnected_time=42\n")
        mac, info = hostapd.parse_sta(reply)
        self.assertEqual(mac, "aa:bb:cc:00:11:22")
        sta = hostapd.station(info)
        self.assertEqual((sta["signal"], sta["rx_bytes"], sta["connected_time"], sta["authorized"]),
                         (-61, 1000, 42, True))
        self.assertIsNone(hostapd.station({})["signal"])
        self.assertIsNone(hostapd.station({"signal": "0"})["signal"])
        self.assertEqual(hostapd.parse_sta(""), (None, {}))
        self.assertEqual(hostapd.parse_sta("FAIL\n"), (None, {}))


class TestChannelScan(unittest.TestCase):
    PHY = """
        Frequencies:
            * 2412 MHz [1] (20.0 dBm)
            * 2437 MHz [6] (20.0 dBm)
            * 2462 MHz [11] (disabled)
            * 5180 MHz [36] (20.0 dBm)
            * 5200 MHz [40] (no IR)
            * 5260 MHz [52] (radar detection)
    """
    SCAN = """BSS 00:11:22:33:44:55(on wlan0)
        freq: 2412
        signal: -40.00 dBm
        SSID: private-name
BSS 00:11:22:33:44:66(on wlan0)
        freq: 2437
        signal: -70.00 dBm
"""

    def test_available_channels_respect_band_and_restrictions(self):
        self.assertEqual(channel_scan.available_channels(self.PHY, "2.4"),
                         {1: 2412, 6: 2437})
        self.assertEqual(channel_scan.available_channels(self.PHY, "5"), {36: 5180})

    def test_channel_inspection_requires_matching_regulatory_domain(self):
        phy = ("Supported interface modes:\n * managed\n * AP\n" + self.PHY
               + "\n * 2417 MHz [2] (20 dBm)\n * 5220 MHz [44] (no-IR)\n")
        reg = "global\ncountry DE: DFS-ETSI\n\nphy#0 (self-managed)\ncountry DE: DFS-ETSI\n"
        with unittest.mock.patch.object(channel_scan, "_iw",
                                        side_effect=["wiphy 0", reg, phy]) as iw:
            self.assertEqual(channel_scan.inspect_channels("wlan0", "DE"),
                             {"2.4": [1, 2, 6], "5": [36]})
        self.assertEqual(iw.call_args_list, [
            unittest.mock.call("dev", "wlan0", "info"),
            unittest.mock.call("reg", "get"),
            unittest.mock.call("phy", "phy0", "info"),
        ])
        for bad_reg in ("global\ncountry US: DFS-FCC\n",
                        "global\ncountry DE: DFS-ETSI\nphy#0 (self-managed)\ncountry US: DFS-FCC\n",
                        "global\ncountry DE: DFS-ETSI\nphy#0 (self-managed)\n"):
            with self.subTest(reg=bad_reg), \
                    unittest.mock.patch.object(channel_scan, "_iw",
                                               side_effect=["wiphy 0", bad_reg]), \
                    self.assertRaises(RuntimeError):
                channel_scan.inspect_channels("wlan0", "DE")
        with unittest.mock.patch.object(channel_scan, "_iw",
                                        side_effect=["wiphy 0", reg, self.PHY]), \
                self.assertRaisesRegex(RuntimeError, "AP-mode"):
            channel_scan.inspect_channels("wlan0", "DE")

    def test_available_channels_with_decimal_iw_frequencies(self):
        phy = """
            * 2412.0 MHz [1] (20.0 dBm)
            * 2437.00 MHz [6] (20.0 dBm) (no IR)
            * 2462.0 MHz [11] (disabled)
            * 5180.0 MHz [36] (20.0 dBm)
            * 5200.0 MHz [40] (no IR)
        """
        self.assertEqual(channel_scan.available_channels(phy, "2.4"), {1: 2412})
        self.assertEqual(channel_scan.available_channels(phy, "5"), {36: 5180})
        decimal_scan = self.SCAN.replace("freq: 2412", "freq: 2412.0")
        self.assertEqual(channel_scan.scan_networks(decimal_scan)[0][0], 2412)
        with unittest.mock.patch.object(channel_scan, "_iw",
                                        side_effect=["wiphy 0", phy, decimal_scan]):
            self.assertEqual(channel_scan.choose("wlan0", "2.4", "", None), 1)

    def test_scan_prefers_less_occupied_channel_and_avoids_zigbee(self):
        channels = {1: 2412, 6: 2437, 11: 2462}
        networks = channel_scan.scan_networks(self.SCAN)
        self.assertEqual(channel_scan.select_channel(channels, networks, "2.4"), 11)
        self.assertEqual(channel_scan.select_channel(channels, networks, "2.4", 22), 6)
        self.assertEqual(channel_scan.select_channel({36: 5180, 40: 5200},
                                                     [(5180, 5180, 20, -40)], "5", 22), 40)

    def test_wide_networks_are_scored_by_center_and_width(self):
        scan = """BSS 00:11:22:33:44:55(on wlan0)
        freq: 5180
        signal: -40.00 dBm
        VHT operation:
                * channel width: 1 (80 MHz)
                * center freq segment 1: 42
"""
        networks = channel_scan.scan_networks(scan)
        self.assertEqual(networks, [(5180, 5210, 80, -40.0)])
        self.assertEqual(channel_scan.select_channel({40: 5200, 149: 5745},
                                                     networks, "5"), 149)
        ht_scan = """BSS 00:11:22:33:44:55(on wlan0)
        freq: 2412
        signal: -40.00 dBm
        HT operation:
                * secondary channel offset: above
"""
        self.assertEqual(channel_scan.scan_networks(ht_scan), [(2412, 2422, 40, -40.0)])

    def test_choose_logs_channels_not_network_names(self):
        outputs = ["", "\twiphy 0\n", self.PHY, self.SCAN]
        with unittest.mock.patch.object(channel_scan, "_iw", side_effect=outputs) as iw:
            with self.assertLogs("channel_scan", level="INFO") as logs:
                self.assertEqual(channel_scan.choose("wlan0", "2.4", "DE", 15), 6)
        self.assertEqual(iw.call_args_list, [
            unittest.mock.call("reg", "set", "DE"),
            unittest.mock.call("dev", "wlan0", "info"),
            unittest.mock.call("phy", "phy0", "info"),
            unittest.mock.call("dev", "wlan0", "scan"),
        ])
        self.assertIn("channel 1", " ".join(logs.output))
        self.assertIn("channel 6", " ".join(logs.output))
        self.assertIn("Zigbee channel 15", " ".join(logs.output))
        self.assertNotIn("private-name", " ".join(logs.output))

    def test_failures_are_not_treated_as_an_empty_scan(self):
        with self.assertRaisesRegex(RuntimeError, "no frequency"):
            channel_scan.scan_networks("BSS 00:11:22:33:44:55(on wlan0)\n")
        with unittest.mock.patch.object(channel_scan, "_iw", side_effect=["wiphy 0", ""]):
            with self.assertLogs("channel_scan", level="WARNING") as logs:
                with self.assertRaisesRegex(RuntimeError, "no usable"):
                    channel_scan.choose("wlan0", "2.4", "", None)
            self.assertIn("none reported", " ".join(logs.output))
        with unittest.mock.patch.object(channel_scan.subprocess, "run",
                                        side_effect=OSError("adapter unavailable")):
            with self.assertRaisesRegex(RuntimeError, "adapter unavailable"):
                channel_scan.choose("wlan0", "2.4", "", None)
        failed = unittest.mock.Mock(returncode=1, stderr="Operation not supported", stdout="")
        with unittest.mock.patch.object(channel_scan.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(RuntimeError, "Operation not supported"):
                channel_scan._iw("dev", "wlan0", "scan")

    def test_router_scans_only_in_auto_mode_before_writing_hostapd_config(self):
        for configured, expected in (("auto", 11), ("6", 6)):
            with self.subTest(channel=configured), tempfile.TemporaryDirectory() as directory:
                options = cfg(channel_24=configured, zigbee_channel=15)
                with unittest.mock.patch("router.netsetup") as network, \
                     unittest.mock.patch("router.channel_scan.choose", return_value=11) as choose, \
                     unittest.mock.patch("router.Process"), \
                     unittest.mock.patch("router.firewall.Firewall"), \
                     unittest.mock.patch("router.firewall.detect_iptables"), \
                     unittest.mock.patch("router.dns_proxy.DnsProxy"), \
                     unittest.mock.patch.object(Router, "_wait_for_hostapd"), \
                     unittest.mock.patch("router.threading.Thread"):
                    network.addresses.return_value = []
                    network.default_route_interface.return_value = None
                    router = Router(options, data_dir=directory, run_dir=directory)
                    router.start()
                    with open(router.paths["hostapd_conf"]) as conf:
                        self.assertIn(f"channel={expected}\n", conf.read())
                    if configured == "6":
                        choose.assert_not_called()
                    else:
                        choose.assert_called_once_with("wlan0", "2.4", "", 15)

    def test_router_uses_fallback_when_automatic_selection_fails(self):
        for band, expected in (("2.4", 6), ("5", 36)):
            with self.subTest(band=band), tempfile.TemporaryDirectory() as directory:
                options = cfg(band=band, zigbee_channel=15)
                with unittest.mock.patch("router.netsetup") as network, \
                     unittest.mock.patch("router.channel_scan.choose",
                                         side_effect=RuntimeError("scan unsupported")) as choose, \
                     unittest.mock.patch("router.Process"), \
                     unittest.mock.patch("router.firewall.Firewall"), \
                     unittest.mock.patch("router.firewall.detect_iptables"), \
                     unittest.mock.patch("router.dns_proxy.DnsProxy"), \
                     unittest.mock.patch.object(Router, "_wait_for_hostapd"), \
                     unittest.mock.patch("router.threading.Thread"), \
                     self.assertLogs("router", level="WARNING") as logs:
                    network.addresses.return_value = []
                    network.default_route_interface.return_value = None
                    router = Router(options, data_dir=directory, run_dir=directory)
                    router.start()
                    choose.assert_called_once_with("wlan0", band, "", 15)
                    with open(router.paths["hostapd_conf"]) as conf:
                        self.assertIn(f"channel={expected}\n", conf.read())
                    self.assertEqual(options.channel, expected)
                    self.assertIn("scan unsupported", " ".join(logs.output))
                    self.assertIn(f"fallback channel {expected}", " ".join(logs.output))
                    self.assertIn("Zigbee interference were not assessed", " ".join(logs.output))

    def test_lan_dns_listener_uses_upstream_ip_without_changing_iot_listener(self):
        with tempfile.TemporaryDirectory() as directory:
            options = cfg(channel_24="6", lan_dns_rewrites=[
                {"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"},
            ])
            with unittest.mock.patch("router.netsetup") as network, \
                 unittest.mock.patch("router.Process"), \
                 unittest.mock.patch("router.firewall.Firewall"), \
                 unittest.mock.patch("router.firewall.detect_iptables", return_value="iptables-nft"), \
                 unittest.mock.patch("router.dns_proxy.DnsProxy") as proxy, \
                 unittest.mock.patch.object(Router, "_wait_for_hostapd"), \
                 unittest.mock.patch("router.threading.Thread"):
                network.addresses.return_value = [
                    ("eth0", ipaddress.IPv4Interface("192.168.1.10/24")),
                ]
                network.interface_address.return_value = ipaddress.IPv4Interface(
                    "192.168.1.10/24")
                network.default_route_interface.return_value = "eth0"
                router = Router(options, data_dir=directory, run_dir=directory)
                router.start()
                router.stop()

            self.assertEqual(proxy.call_count, 3)
            self.assertEqual(proxy.call_args_list[0].args[0], "192.168.50.1")
            # The one for devices without internet
            self.assertEqual(proxy.call_args_list[1].kwargs["port"], firewall.RESTRICTED_DNS_PORT)
            lan_proxy = proxy.call_args_list[2]
            self.assertEqual(lan_proxy.args[0], "192.168.1.10")
            self.assertEqual(lan_proxy.kwargs, {"port": 53, "forward_unmatched": False})
            self.assertEqual(lan_proxy.args[1]("192.168.1.20"), options.lan_dns_rewrites)


class TestDnsmasq(unittest.TestCase):
    def test_conf(self):
        text = dnsmasq.dnsmasq_conf(cfg(address="11.0.0.1"), "/data/leases", "/data/hosts")
        self.assertIn("dhcp-range=11.0.0.100,11.0.0.200,255.255.255.0,24h", text)
        self.assertIn("dhcp-option=option:router,11.0.0.1", text)
        self.assertIn("dhcp-option=option:dns-server,11.0.0.1", text)
        self.assertIn("listen-address=11.0.0.1", text)
        text = dnsmasq.dnsmasq_conf(cfg(dns_servers=["1.1.1.1", "9.9.9.9"]), "/l", "/h")
        self.assertIn("dhcp-option=option:dns-server,1.1.1.1,9.9.9.9", text)

    def test_hosts_file(self):
        text = dnsmasq.hosts_file({
            "aa:00:00:00:00:01": {"name": "Kitchen Lamp!", "reserved_ip": "11.0.0.10"},
            "aa:00:00:00:00:02": {"name": "", "reserved_ip": "11.0.0.11"},
            "aa:00:00:00:00:03": {"name": "Only a name"},
            "aa:00:00:00:00:04": {"blocked": True},
        })
        self.assertEqual(text.splitlines(), [
            "aa:00:00:00:00:01,11.0.0.10,kitchen-lamp",
            "aa:00:00:00:00:02,11.0.0.11",
            "aa:00:00:00:00:03,only-a-name",
        ])

    def test_parse_leases(self):
        leases = dnsmasq.parse_leases(
            "1796610000 AA:bb:cc:dd:ee:01 11.0.0.101 lamp 01:aa:bb\n"
            "0 aa:bb:cc:dd:ee:02 11.0.0.102 * *\n"
            "duid 00:01:00:01\n")
        self.assertEqual(leases["aa:bb:cc:dd:ee:01"], {"ip": "11.0.0.101", "hostname": "lamp", "expiry": 1796610000})
        self.assertEqual(leases["aa:bb:cc:dd:ee:02"]["hostname"], "")
        self.assertEqual(len(leases), 2)


class TestAdapterInspection(unittest.TestCase):
    def test_adapter_inspection_distinguishes_capability_and_host_route_without_changes(self):
        commands = []

        def run(args, check=False):
            commands.append(args)
            if args[0] == "ip" and args[3] == "route" and args[1:3] == ["-j", "-4"]:
                return unittest.mock.Mock(returncode=0, stdout='[{"dev":"eth0"}]', stderr="")
            if args[0] == "ip" and args[3] == "addr" and args[1:3] == ["-j", "-4"]:
                return unittest.mock.Mock(returncode=0, stdout='[{"ifname":"eth0","addr_info":[]}]',
                                          stderr="")
            if args[0] == "ip":
                return unittest.mock.Mock(returncode=0, stdout="[]", stderr="")
            if args[:3] == ["iw", "dev", "wlan1"]:
                return unittest.mock.Mock(returncode=0, stdout="wiphy 0\n", stderr="")
            return unittest.mock.Mock(
                returncode=0,
                stdout="Supported interface modes:\n\t\t * managed\n\t\t * AP\n",
                stderr="")

        with unittest.mock.patch.object(netsetup, "wifi_interfaces", return_value=["wlan1"]), \
                unittest.mock.patch.object(netsetup, "_rfkill_blocked", return_value=False), \
                unittest.mock.patch.object(netsetup, "run", side_effect=run):
            result = netsetup.wifi_adapter_statuses("wlan0")

        self.assertEqual(result["error"], None)
        self.assertEqual(result["interfaces"], [{
            "name": "wlan0", "recognized": False, "ap_mode_supported": None,
            "support_error": None, "tested": False, "usable": False, "available": False,
            "availability_status": "unavailable",
            "availability_reason": "interface_not_detected",
            "host_connection_risk": False, "host_connection_reasons": [],
            "kind": None, "chip": None, "unreliable": False,
        }, {
            "name": "wlan1", "recognized": True, "ap_mode_supported": True,
            "support_error": None, "tested": False, "usable": False, "available": True,
            "availability_status": "available",
            "availability_reason": None,
            "host_connection_risk": False, "host_connection_reasons": [],
            "kind": None, "chip": None, "unreliable": False,
        }])
        self.assertTrue(all(command[:2] != ["ip", "link"] for command in commands))

    def test_adapter_inspection_warns_for_default_route_and_keeps_ap_unknown_on_iw_error(self):
        def run(args, check=False):
            if args[0] == "ip" and args[3] == "route" and args[1:3] == ["-j", "-4"]:
                output = '[{"dev":"wlan1"}]'
            elif args[0] == "ip" and args[3] == "addr" and args[1:3] == ["-j", "-4"]:
                output = "[]"
            elif args[0] == "ip":
                output = "[]"
            else:
                raise RuntimeError("iw is unavailable")
            return unittest.mock.Mock(returncode=0, stdout=output, stderr="")

        with unittest.mock.patch.object(netsetup, "wifi_interfaces", return_value=["wlan1"]), \
                unittest.mock.patch.object(netsetup, "_rfkill_blocked", return_value=None), \
                unittest.mock.patch.object(netsetup, "run", side_effect=run):
            adapter = netsetup.wifi_adapter_statuses()["interfaces"][0]
        self.assertIsNone(adapter["ap_mode_supported"])
        self.assertFalse(adapter["tested"])
        self.assertTrue(adapter["host_connection_risk"])
        self.assertEqual(adapter["host_connection_reasons"], ["default_route"])

    def test_ipv6_link_local_address_alone_is_not_a_host_network_warning(self):
        def run(args, check=False):
            if args[:2] == ["iw", "dev"]:
                output = "wiphy 0\n"
            elif args[:2] == ["iw", "phy"]:
                output = "Supported interface modes:\n\t\t * managed\n"
            elif args[0] == "ip" and args[3] == "route":
                output = "[]"
            elif args[0] == "ip" and args[2] == "-6":
                output = '[{"ifname":"wlan1","addr_info":[{"local":"fe80::1"}]}]'
            else:
                output = "[]"
            return unittest.mock.Mock(returncode=0, stdout=output, stderr="")

        with unittest.mock.patch.object(netsetup, "wifi_interfaces", return_value=["wlan1"]), \
                unittest.mock.patch.object(netsetup, "_rfkill_blocked", return_value=False), \
                unittest.mock.patch.object(netsetup, "run", side_effect=run):
            adapter = netsetup.wifi_adapter_statuses()["interfaces"][0]
        self.assertFalse(adapter["host_connection_risk"])
        self.assertFalse(adapter["ap_mode_supported"])

    def test_remove_bridge_routes_only_targets_the_access_point_device(self):
        calls = []

        def run(args, check=False):
            calls.append(args)
            return unittest.mock.Mock(returncode=0, stdout="", stderr="")

        bridge = cfg(mode="bridge", dhcp_start="10.0.0.230", dhcp_end="10.0.0.250")
        bridge.address = ipaddress.IPv4Interface("10.0.0.5/24")
        with unittest.mock.patch.object(netsetup, "run", side_effect=run):
            netsetup.remove_pool_routes(bridge)
        self.assertTrue(calls)
        self.assertTrue(all(call[:3] == ["ip", "route", "del"] for call in calls))
        self.assertTrue(all(call[-2:] == ["dev", "wlan0"] for call in calls))


class TestRouterSettingsStore(unittest.TestCase):
    def legacy_options(self, **changes):
        return {
            **BASE,
            "band": "2.4",
            "channel_24": "auto",
            "channel_5": "auto",
            "zigbee_channel": "none",
            "country_select": "DE (Deutschland)",
            "hide_ssid": False,
            "mode": "router",
            "address": "192.168.50.1",
            "netmask": "255.255.255.0",
            "client_internet": False,
            "client_lan": False,
            "client_isolation": False,
            "hostapd_options": ["wmm_enabled=0", "ieee80211n=0"],
            "dnsmasq_options": ["log-queries"],
            **changes,
        }

    def test_migration_preserves_secrets_and_expert_option_order(self):
        with tempfile.TemporaryDirectory() as directory:
            legacy = self.legacy_options()
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"), legacy)
            self.assertEqual(store.get()["passphrase"], "secret123")
            self.assertEqual(store.get()["country_select"], "DE (Deutschland)")
            self.assertEqual(store.get()["hostapd_options"], ["wmm_enabled=0", "ieee80211n=0"])
            self.assertEqual(store.get()["dnsmasq_options"], ["log-queries"])
            with open(store.path) as file:
                self.assertEqual(os.stat(store.path).st_mode & 0o777, 0o600)
                self.assertEqual(json.load(file)["version"], 1)
            updated = store.get()
            updated["ssid"] = "From web"
            store.save(updated)
            restarted = router_settings.RouterSettingsStore(
                store.path, self.legacy_options(ssid="Changed in add-on options"))
            self.assertEqual(restarted.get()["ssid"], "From web")

    def test_new_install_generates_password_once_and_legacy_empty_ssid_gets_default(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "router-settings.json")
            legacy = self.legacy_options(passphrase="", ssid="", interface="")
            first = router_settings.RouterSettingsStore(path, legacy).get()
            second = router_settings.RouterSettingsStore(path, self.legacy_options()).get()
            self.assertEqual(first["ssid"], "Wi-Fi Router")
            self.assertEqual(first["interface"], "")
            self.assertEqual(config.parse(first).interface, "")
            self.assertGreaterEqual(len(first["passphrase"]), 8)
            self.assertEqual(second["passphrase"], first["passphrase"])

    def test_invalid_or_corrupt_settings_are_not_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "router-settings.json")
            store = router_settings.RouterSettingsStore(path, self.legacy_options())
            invalid = store.get()
            invalid["interface"] = "bad;name"
            with self.assertRaises(config.ConfigError):
                store.save(invalid)
            with open(path) as file:
                self.assertEqual(json.load(file)["settings"]["interface"], "wlan0")
            with open(path, "w") as file:
                file.write("{broken")
            with self.assertRaisesRegex(config.ConfigError, "Could not read router settings"):
                router_settings.RouterSettingsStore(path, self.legacy_options())
            with open(path) as file:
                self.assertEqual(file.read(), "{broken")


class TestUpgradeMigration(unittest.TestCase):
    def test_web_managed_router_dns_and_clients_survive_empty_options(self):
        legacy = TestRouterSettingsStore().legacy_options(
            interface="wlan2", ssid="Existing IoT", passphrase="existing-password",
            band="5", channel_24="11", channel_5="44", country_select="DE (Deutschland)",
            mode="bridge", dhcp_start="192.168.2.230", dhcp_end="192.168.2.250",
            lease_hours=12, client_internet=True, client_lan=True, client_isolation=True,
            upstream_interface="eth0", device_trackers=True,
            hostapd_options=["wmm_enabled=0", "ignore_broadcast_ssid=1"],
            dnsmasq_options=["log-queries", "dhcp-authoritative"],
            dns_servers=["1.1.1.1"],
            lan_dns_rewrites=[{"domain": "api.example.com", "ip": "192.168.2.48"}],
        )
        client = {
            "name": "Sensor", "reserved_ip": "192.168.2.231", "blocked": True,
            "internet": "deny", "dns": "rewrite",
            "dns_rules": [{"domain": "device.example.com", "ip": "192.168.2.48"}],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "router-settings.json")
            clients_path = os.path.join(directory, "clients.json")
            with open(clients_path, "w") as file:
                json.dump({"clients": {"aa:bb:cc:dd:ee:ff": client}}, file)
            with open(clients_path, "rb") as file:
                clients_before = file.read()
            store = router_settings.RouterSettingsStore(path, legacy)
            for key in router_settings.SETTINGS_KEYS:
                if key in legacy:
                    self.assertEqual(store.get()[key], legacy[key], key)
            router = Router(config.parse({**legacy, **store.get()}),
                            data_dir=directory, run_dir=directory)
            self.assertEqual(router.dns_settings_store.get(), dns_values(
                dns_servers=legacy["dns_servers"],
                lan_dns_rewrites=legacy["lan_dns_rewrites"]))
            self.assertEqual(router.store.get("aa:bb:cc:dd:ee:ff"), client)
            with open(clients_path, "rb") as file:
                self.assertEqual(file.read(), clients_before)

            restarted = router_settings.RouterSettingsStore(path, {})
            router = Router(config.parse(restarted.get()),
                            data_dir=directory, run_dir=directory)
            self.assertEqual(restarted.get(), store.get())
            self.assertEqual(router.dns_settings_store.get()["dns_servers"], ["1.1.1.1"])
            self.assertEqual(router.dns_settings_store.get()["lan_dns_rewrites"],
                             legacy["lan_dns_rewrites"])
            self.assertEqual(router.store.get("aa:bb:cc:dd:ee:ff"), client)

    def test_new_install_with_no_addon_options_can_be_configured(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "router-settings.json")
            store = router_settings.RouterSettingsStore(path, {})
            settings = store.get()
            self.assertEqual(settings["interface"], "")
            self.assertEqual(settings["country_select"], "none")
            self.assertGreaterEqual(len(settings["passphrase"]), 8)
            settings.update({"interface": "wlan0", "country_select": "DE"})
            store.save(settings)
            restarted = router_settings.RouterSettingsStore(path, {})
            self.assertEqual(restarted.get(), settings)
            router = Router(config.parse(restarted.get()),
                            data_dir=directory, run_dir=directory)
            self.assertEqual(router.dns_settings_store.get(),
                             dns_values())

    def test_existing_dns_store_wins_over_stale_addon_options(self):
        with tempfile.TemporaryDirectory() as directory:
            dns_path = os.path.join(directory, "dns-settings.json")
            dns_store = dns_settings.DnsSettingsStore(dns_path, cfg())
            dns_store.save({
                "dns_servers": ["9.9.9.9"],
                "lan_dns_rewrites": [{"domain": "current.example.com", "ip": "192.168.2.12"}],
            })
            legacy = TestRouterSettingsStore().legacy_options(
                dns_servers=["1.1.1.1"],
                lan_dns_rewrites=[{"domain": "old.example.com", "ip": "192.168.2.11"}])
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"), legacy)
            router = Router(config.parse({**legacy, **store.get()}),
                            data_dir=directory, run_dir=directory)
            self.assertEqual(router.dns_settings_store.get(), dns_store.get())


class TestRouterManager(unittest.TestCase):
    class FakeRouter:
        def __init__(self, cfg, **kwargs):
            self.cfg = cfg
            self.started_at = None
            self.hostapd = unittest.mock.Mock()
            self.hostapd.running.side_effect = lambda: self.started_at is not None
            self.error = None
            self.stopped = False

        def start(self):
            self.started_at = time.time()

        def stop(self):
            self.stopped = True

        def supervise(self):
            pass

        def expected(self):
            return set()

        def missing(self, macs):
            return sorted(macs)

    def test_valid_country_required_before_applying(self):
        with tempfile.TemporaryDirectory() as directory:
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options(country_select="none"))
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            with unittest.mock.patch.object(manager.router, "start") as start:
                with self.assertRaisesRegex(ConfigError, "country_select"):
                    manager.start()
                start.assert_not_called()
            for value in ("none", None, "ZZ", "AN (Niederländische Antillen - ehemals)"):
                candidate = store.get()
                candidate["country_select"] = value
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "country_select"):
                    manager.apply_settings({"settings": candidate, "confirmed_start": True,
                                            "confirm_host_risk": False})
            self.assertEqual(store.get()["country_select"], "none")

    def test_fixed_channel_must_be_verified_before_stopping_router(self):
        with tempfile.TemporaryDirectory() as directory:
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options())
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            candidate = store.get()
            candidate["channel_24"] = "11"
            request = {"settings": candidate, "confirmed_start": True, "confirm_host_risk": False}
            with unittest.mock.patch("router_manager.netsetup.wifi_interfaces", return_value=["wlan0"]), \
                    unittest.mock.patch("router_manager.channel_scan.inspect_channels",
                                        return_value={"2.4": [1, 6], "5": []}), \
                    unittest.mock.patch.object(manager.router, "stop") as stop:
                with self.assertRaisesRegex(ValueError, "not available"):
                    manager.apply_settings(request)
                stop.assert_not_called()
                self.assertEqual(store.get()["channel_24"], "auto")

    def test_settings_apply_requires_explicit_risk_confirmation_and_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options())
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            candidate = store.get()
            candidate["ssid"] = "New IoT"
            with unittest.mock.patch("router_manager.Router", self.FakeRouter), \
                    unittest.mock.patch("router_manager.netsetup.wifi_interfaces",
                                         return_value=["wlan0"]), \
                    unittest.mock.patch("router_manager.netsetup.wifi_adapter_statuses",
                                         return_value={"interfaces": [{
                                             "name": "wlan0", "host_connection_risk": True,
                                             "host_connection_reasons": ["default_route"],
                                         }]}):
                with self.assertRaises(router_manager.HostConnectionConfirmationRequired):
                    manager.apply_settings({
                        "settings": candidate, "confirmed_start": True,
                        "confirm_host_risk": False,
                    })
                result = manager.apply_settings({
                    "settings": candidate, "confirmed_start": True,
                    "confirm_host_risk": True,
                })
                transaction_id = result["transaction"]["id"]
                self.assertEqual(store.get()["ssid"], "IoT")
                result = manager.confirm_settings(transaction_id)
            self.assertIsNone(result["transaction"])
            self.assertEqual(store.get()["ssid"], "New IoT")

    def test_unconfirmed_settings_roll_back_and_are_not_persisted(self):
        with tempfile.TemporaryDirectory() as directory:
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options())
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            manager.router.started_at = 1
            candidate = store.get()
            candidate["ssid"] = "Temporary"
            with unittest.mock.patch("router_manager.Router", self.FakeRouter), \
                    unittest.mock.patch("router_manager.netsetup.wifi_interfaces",
                                         return_value=["wlan0"]), \
                    unittest.mock.patch("router_manager.netsetup.wifi_adapter_statuses",
                                         return_value={"interfaces": []}):
                manager.apply_settings({
                    "settings": candidate, "confirmed_start": True,
                    "confirm_host_risk": False,
                })
                after_restart = router_settings.RouterSettingsStore(
                    store.path, TestRouterSettingsStore().legacy_options())
                self.assertEqual(after_restart.get()["ssid"], "IoT")
                with self.assertRaisesRegex(ValueError, "awaiting"):
                    manager.restart()
                manager.pending["connected"] = {"aa", "bb"}
                self.assertEqual(manager.settings_state()["transaction"]["devices"],
                                 {"before": 2, "back": 0, "missing": ["aa", "bb"]})
                manager.pending["deadline"] = time.monotonic() - 1
                manager.supervise()
            self.assertIsNone(manager.pending)
            self.assertEqual(store.get()["ssid"], "IoT")
            self.assertEqual(manager.router.cfg.ssid, "IoT")
            self.assertIsNotNone(manager.router.started_at)

    # Backup and restore

    MAC = "aa:00:00:00:00:01"

    @contextlib.contextmanager
    def running_manager(self, interfaces=("wlan0",), channels=(1, 6)):
        """With the real Router, without its services."""
        def start(router):
            router.started_at = 1
            router.hostapd = unittest.mock.Mock()

        def stop(router):
            router.started_at = router.hostapd = None
        with tempfile.TemporaryDirectory() as directory, \
                unittest.mock.patch.multiple(Router, start=start, stop=stop,
                                             _configure_lan_dns=lambda _self: None), \
                unittest.mock.patch("router.dns_probe.resolve_a", side_effect=OSError), \
                unittest.mock.patch("router_manager.netsetup.wifi_interfaces",
                                    return_value=list(interfaces)), \
                unittest.mock.patch("router_manager.channel_scan.inspect_channels",
                                    return_value={"2.4": list(channels), "5": []}), \
                unittest.mock.patch("router_manager.netsetup.wifi_adapter_statuses",
                                    return_value={"interfaces": []}):
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options())
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            manager.start()
            yield manager

    def test_follows_a_reconnected_adapter(self):
        adapters = {"wlan0": (3, "aa"), "wlan1": (4, "bb")}
        with self.running_manager() as manager, \
                unittest.mock.patch.object(Router, "poll", lambda _self: None), \
                unittest.mock.patch("netsetup.interface_index",
                                    lambda name: adapters.get(name, (None,))[0]), \
                unittest.mock.patch("netsetup.adapter_id", lambda name: adapters[name][1]), \
                unittest.mock.patch("netsetup.wifi_interfaces", lambda: sorted(adapters)):
            first = manager.router
            first.adapter_index = 3
            manager.poll()
            self.assertIs(manager.router, first)

            # Unplugged, and back in the same port
            del adapters["wlan0"]
            manager.poll()
            self.assertTrue(manager.state()["ap"]["adapter_missing"])
            self.assertFalse(manager.state()["ap"]["running"])
            adapters["wlan0"] = (5, "aa")
            with unittest.mock.patch.object(Router, "start", side_effect=RuntimeError("busy")):
                manager.poll()
            self.assertIsNone(manager.router.hostapd)
            manager.poll()
            self.assertIsNone(manager.router.hostapd)
            manager._reconnect_at = 0
            manager.poll()
            self.assertIsNotNone(manager.router.hostapd)
            self.assertFalse(manager.state()["ap"]["adapter_missing"])

            # Reconnected between two looks
            second = manager.router
            second.adapter_index = 5
            adapters["wlan0"] = (6, "aa")
            manager.poll()
            self.assertIsNot(manager.router, second)
            manager.router.adapter_index = 6
            manager.poll()

            # In another port, where it has another name; after a restart of the app
            del adapters["wlan0"]
            manager._adapter = manager._load_adapter()
            adapters["wlx"] = (7, "aa")
            manager.poll()
            self.assertEqual(manager.router.cfg.interface, "wlx")
            self.assertEqual(manager.settings_store.get()["interface"], "wlx")
            self.assertIsNotNone(manager.router.hostapd)

            # During the test of new settings, the previous ones come back
            manager.pending = {"previous": manager.settings_store.get(), "was_running": True}
            del adapters["wlx"]
            manager.poll()
            self.assertIsNone(manager.pending)
            self.assertIn("was disconnected", manager.router.error)

    def test_restart(self):
        with self.running_manager() as manager:
            manager.router.silent = True
            before = manager.router
            self.assertEqual(manager.restart(), {"ok": True})
            self.assertIsNot(manager.router, before)
            self.assertFalse(manager.router.silent)
            with unittest.mock.patch.object(Router, "start", side_effect=RuntimeError("gone")):
                with self.assertRaisesRegex(RuntimeError, "Could not restart the Wi-Fi: gone"):
                    manager.restart()
            self.assertEqual(manager.router.error, "gone")

    @staticmethod
    def contents(manager):
        return {key: value for key, value in manager.create_backup(True).items()
                if key != "created"}

    def moved(self, manager):
        """A backup from a host with another network."""
        saved = manager.create_backup(True)
        saved["devices"] = {self.MAC: {"name": "Lamp", "reserved_ip": "10.9.0.50"}}
        saved["dns"].update(dns_servers=["9.9.9.9"],
                            lan_dns_rewrites=[{"domain": "nas.example", "ip": "10.0.0.2"}])
        saved["router"].update(ssid="Moved", address="10.9.0.1", passphrase="other-password")
        return saved

    def test_backup_leaves_out_the_password_unless_asked(self):
        with self.running_manager() as manager:
            self.assertNotIn("passphrase", manager.create_backup()["router"])
            self.assertEqual(manager.create_backup(True)["router"], manager.settings_store.get())

    def test_restore_replaces_only_the_chosen_areas(self):
        with self.running_manager() as manager:
            saved = self.moved(manager)
            saved["devices"][self.MAC]["reserved_ip"] = ""
            before = self.contents(manager)
            result = manager.restore_backup(saved, ["rewrites", "devices"])
            self.assertEqual((result["restored"], result["transaction"]),
                             (["devices", "rewrites"], None))
            after = self.contents(manager)
            self.assertEqual(after["router"], before["router"])
            self.assertEqual(after["dns"], dns_values(
                lan_dns_rewrites=saved["dns"]["lan_dns_rewrites"]))
            self.assertEqual(after["devices"][self.MAC]["name"], "Lamp")

    def test_restore_changes_nothing_when_an_area_is_invalid(self):
        with self.running_manager() as manager:
            before = self.contents(manager)
            for part, change in (
                    ("devices", {self.MAC: {"internet": "sometimes"}}),
                    ("dns", {"dns_servers": ["nowhere"]}),
                    ("dns", {"lan_dns_rewrites": [{"domain": "x"}]}),
                    ("router", {"netmask": "wrong"}), ("router", {"unknown": 1})):
                saved = self.moved(manager)
                saved[part].update(change)
                with self.subTest(change=change), self.assertRaises(ValueError):
                    manager.restore_backup(saved, list(backup.AREAS))
                self.assertIsNone(manager.pending)
                self.assertEqual(self.contents(manager), before)
            # Its addresses belong to the network that isn't restored
            with self.assertRaisesRegex(ValueError, "10.9.0.50"):
                manager.restore_backup(self.moved(manager), ["devices", "dns"])
            self.assertEqual(self.contents(manager), before)
            for areas in ([], ["other"], "devices", [["devices"]]):
                with self.subTest(areas=areas), self.assertRaises(ValueError):
                    manager.restore_backup(self.moved(manager), areas)

    def test_restored_router_settings_await_confirmation_before_the_rest(self):
        with self.running_manager() as manager:
            before = self.contents(manager)
            saved = self.moved(manager)
            for end in ("rollback", "timeout"):
                transaction = manager.restore_backup(saved, list(backup.AREAS))["transaction"]
                self.assertEqual((transaction["restore"], transaction["restores"]),
                                 (True, ["devices", "rewrites", "dns"]))
                self.assertEqual(self.contents(manager), before)
                with self.assertRaisesRegex(ValueError, "awaits"):
                    manager.restore_backup(saved, ["dns"])
                if end == "rollback":
                    self.assertIsNone(manager.rollback_settings(transaction["id"])["error"])
                else:
                    manager.pending["deadline"] = time.monotonic() - 1
                    manager.supervise()
                self.assertEqual(self.contents(manager), before)
            transaction = manager.restore_backup(saved, list(backup.AREAS))["transaction"]
            result = manager.confirm_settings(transaction["id"])
            self.assertEqual(result["restored"], list(backup.AREAS))
            after = self.contents(manager)
            self.assertEqual((after["router"], after["dns"]), (saved["router"], saved["dns"]))
            self.assertEqual(after["devices"][self.MAC]["reserved_ip"], "10.9.0.50")

    def test_a_failure_after_the_confirmation_is_reported(self):
        with self.running_manager() as manager:
            transaction = manager.restore_backup(self.moved(manager), ["router", "devices"])
            with unittest.mock.patch.object(Router, "restore_clients",
                                            side_effect=OSError("disk full")), \
                    self.assertLogs("router_manager", "ERROR"):
                result = manager.confirm_settings(transaction["transaction"]["id"])
            self.assertEqual(result["restore_error"], "disk full")
            self.assertEqual(manager.settings_store.get()["ssid"], "Moved")

    def test_restored_router_settings_are_made_to_fit_the_host(self):
        with self.running_manager() as manager:
            password = manager.settings_store.get()["passphrase"]
            saved = manager.create_backup()
            saved["router"].update(interface="wlan7", channel_24="11", ssid="Fits")
            transaction = manager.restore_backup(saved, ["router"])["transaction"]
            self.assertEqual(transaction["adjusted"], ["interface", "channel"])
            result = manager.confirm_settings(transaction["id"])
            self.assertEqual(result["restored"], ["router"])
            settings = manager.settings_store.get()
            self.assertEqual((settings["interface"], settings["channel_24"], settings["ssid"],
                              settings["passphrase"]), ("wlan0", "auto", "Fits", password))

    def test_separate_backups_from_before_are_read(self):
        with self.running_manager() as manager:
            manager.update_dns_settings({"diagnostic_host": "192.168.1.2", "diagnostic_port": 80})
            devices = {"version": 1, "clients": {self.MAC: {"name": "Old", "blocked": True}}}
            dns = {"version": 1, "dns_servers": ["1.1.1.1"], "lan_dns_rewrites": [],
                   "restrict_dns": False}
            self.assertEqual(set(backup.describe(devices)["areas"]), {"devices"})
            self.assertEqual(set(backup.describe(dns)["areas"]), {"rewrites", "dns"})
            manager.router.ctrl = unittest.mock.Mock()
            manager.restore_backup(devices, ["devices"])
            manager.router.ctrl.deny.assert_called_once_with(self.MAC)
            manager.restore_backup(dns, ["rewrites", "dns"])
            after = self.contents(manager)
            self.assertEqual(after["devices"][self.MAC]["name"], "Old")
            self.assertEqual(after["dns"], dns_values(
                dns_servers=["1.1.1.1"], diagnostic_host="192.168.1.2", diagnostic_port=80))

    def test_devices_can_be_restored_while_the_access_point_is_off(self):
        with self.running_manager() as manager:
            manager.stop()
            blocked = {"version": 1, "clients": {self.MAC: {"blocked": True}}}
            self.assertEqual(manager.restore_backup(blocked, ["devices"])["restored"], ["devices"])
            with open(manager.router.paths["deny"]) as file:
                self.assertEqual(file.read(), f"{self.MAC}\n")

    def test_other_files_are_not_taken_for_backups(self):
        for data in ([], {}, {"version": 1}, {"version": 2}, {"version": 3, "devices": {}},
                     {"version": 2, "devices": []}, {"version": 2, "router": {}},
                     {"version": 1, "clients": {}, "other": 1}, {"version": 2, "dns": {}},
                     {"version": 2, "dns": {"dns_servers": [], "lan_dns_rewrites": 1}}):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "^backup:"):
                backup.read(data)

    def test_apply_retries_saved_settings_when_access_point_is_not_running(self):
        with tempfile.TemporaryDirectory() as directory:
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options())
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            with unittest.mock.patch("router_manager.Router", self.FakeRouter), \
                    unittest.mock.patch("router_manager.netsetup.wifi_interfaces",
                                         return_value=["wlan0"]), \
                    unittest.mock.patch("router_manager.netsetup.wifi_adapter_statuses",
                                         return_value={"interfaces": []}):
                result = manager.apply_settings({
                    "settings": store.get(), "confirmed_start": True,
                    "confirm_host_risk": False,
                })
            self.assertIsNotNone(result["transaction"])
            self.assertTrue(result["ap_running"])

    def test_switch_warns_if_the_interface_being_released_has_a_host_route(self):
        with tempfile.TemporaryDirectory() as directory:
            store = router_settings.RouterSettingsStore(
                os.path.join(directory, "router-settings.json"),
                TestRouterSettingsStore().legacy_options())
            manager = router_manager.RouterManager(
                config.parse(store.get()), store, data_dir=directory, run_dir=directory)
            candidate = store.get()
            candidate["interface"] = "wlan1"
            adapters = [
                {"name": "wlan0", "host_connection_risk": True,
                 "host_connection_reasons": ["default_route", "host_address"]},
                {"name": "wlan1", "host_connection_risk": False,
                 "host_connection_reasons": []},
            ]
            with unittest.mock.patch("router_manager.netsetup.wifi_interfaces",
                                     return_value=["wlan0", "wlan1"]), \
                    unittest.mock.patch("router_manager.netsetup.wifi_adapter_statuses",
                                         return_value={"interfaces": adapters}):
                with self.assertRaises(router_manager.HostConnectionConfirmationRequired):
                    manager.apply_settings({
                        "settings": candidate, "confirmed_start": True,
                        "confirm_host_risk": False,
                    })
            self.assertIsNone(manager.pending)


class TestMainStartup(unittest.TestCase):
    def test_ingress_starts_before_router_initialization_and_survives_start_failure(self):
        events = []
        cfg_value = cfg()

        class StopEvent:
            stopped = False

            def is_set(self):
                return self.stopped

            def wait(self, _timeout):
                self.stopped = True
                return True

        class WebServer:
            def shutdown(self):
                events.append("web-stop")

        class Entities:
            def __init__(self, cfg, _version):
                self.cfg = cfg

            def publish(self, _state):
                events.append("publish")

            def close(self):
                events.append("entities-stop")

        class FailedManager:
            def __init__(self, cfg, *_args, **_kwargs):
                self.cfg = cfg
                self.error = None

            def start(self):
                events.append("router-start")
                raise RuntimeError("no adapter")

            def stop(self):
                events.append("router-stop")

            def poll(self):
                pass

            def supervise(self):
                pass

            def state(self):
                return {}

        changed = threading.Event()
        stopped = StopEvent()
        with tempfile.TemporaryDirectory() as directory, \
                unittest.mock.patch.dict(os.environ, {"DATA_DIR": directory}), \
                unittest.mock.patch("main.threading.Event", side_effect=[stopped, changed]), \
                unittest.mock.patch("main.signal.signal"), \
                unittest.mock.patch("main.web.serve",
                                    side_effect=lambda *args: events.append("web-start")
                                    or WebServer()), \
                unittest.mock.patch("main.web.set_router"), \
                unittest.mock.patch("main.web.set_configured_interface"), \
                unittest.mock.patch("main.config.load_options",
                                    side_effect=AssertionError("app options must not be read")), \
                unittest.mock.patch("main.config.parse", return_value=cfg_value), \
                unittest.mock.patch("main.RouterManager", FailedManager), \
                unittest.mock.patch("main.mqtt_ha.HAEntities", Entities), \
                unittest.mock.patch("main.mqtt_ha.supervisor_mqtt", return_value=None):
            self.assertEqual(main.main(), 0)
        self.assertLess(events.index("web-start"), events.index("router-start"))
        self.assertIn("publish", events)
        self.assertIn("web-stop", events)


class TestDnsSettings(unittest.TestCase):
    def test_migrate_legacy_values_once_and_keep_explicit_empty_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            legacy = cfg(dns_servers=["1.1.1.1"], lan_dns_rewrites=[
                {"domain": "api.example.com", "ip": "192.168.2.48"},
            ])
            store = dns_settings.DnsSettingsStore(os.path.join(directory, "dns-settings.json"),
                                                  legacy)
            self.assertEqual(store.get(), dns_values(
                dns_servers=["1.1.1.1"],
                lan_dns_rewrites=[{"domain": "api.example.com", "ip": "192.168.2.48"}]))
            store.save({"dns_servers": [], "lan_dns_rewrites": []})
            restarted = dns_settings.DnsSettingsStore(
                os.path.join(directory, "dns-settings.json"),
                cfg(dns_servers=["9.9.9.9"], lan_dns_rewrites=[
                    {"domain": "old.example.com", "ip": "192.168.2.10"},
                ]))
            self.assertEqual(restarted.get(), dns_values())

    def test_invalid_settings_do_not_replace_saved_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "dns-settings.json")
            store = dns_settings.DnsSettingsStore(path, cfg())
            with self.assertRaisesRegex(ValueError, "valid IPv4"):
                store.save({"dns_servers": ["bad"], "lan_dns_rewrites": []})
            self.assertEqual(dns_settings.DnsSettingsStore(path, cfg()).get(),
                             dns_values())

    def test_older_files_and_diagnostic_service_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "dns-settings.json")
            with open(path, "w") as file:
                json.dump({"version": 1, "dns_servers": ["1.1.1.1"], "lan_dns_rewrites": []}, file)
            store = dns_settings.DnsSettingsStore(path, cfg())
            self.assertEqual(store.get(), dns_values(dns_servers=["1.1.1.1"]))
            for values in ({"diagnostic_host": "192.168.1.2"}, {"diagnostic_port": 80},
                           {"diagnostic_host": "nas", "diagnostic_port": 80},
                           {"diagnostic_host": "192.168.1.2", "diagnostic_port": 65536},
                           {"diagnostic_host": "192.168.1.2", "diagnostic_port": "80"},
                           {"unknown": 1}):
                with self.subTest(values=values), self.assertRaises(ValueError):
                    store.save(dns_values(**values))
            saved = dns_values(diagnostic_host="192.168.1.2", diagnostic_port=80)
            store.save(saved)
            self.assertEqual(dns_settings.DnsSettingsStore(path, cfg()).get(), saved)
            router = Router(cfg(), data_dir=directory, run_dir=directory)
            # A backup from before these settings keeps them
            router.update_dns_settings({"dns_servers": [], "lan_dns_rewrites": []})
            self.assertEqual(router.dns_settings_store.get(), saved)
            router.update_dns_settings(dns_values())
            self.assertEqual(router.dns_settings_store.get(), dns_values())

    def test_corrupt_persistent_settings_are_not_replaced_by_legacy_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "dns-settings.json")
            with open(path, "w") as f:
                f.write("{broken")
            with self.assertRaisesRegex(ValueError, "Could not read DNS settings"):
                dns_settings.DnsSettingsStore(path, cfg(dns_servers=["1.1.1.1"]))
            with open(path) as f:
                self.assertEqual(f.read(), "{broken")

    def test_resolve_a_parses_a_dns_response(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server.bind(("127.0.0.1", 0))
        port = server.getsockname()[1]
        thread = threading.Thread(target=lambda: self._answer_dns(server), daemon=True)
        thread.start()
        try:
            self.assertEqual(dns_probe.resolve_a("127.0.0.1", "api.example.com", port=port),
                             ["192.168.2.48"])
        finally:
            server.close()
            thread.join(timeout=1)

    @staticmethod
    def _answer_dns(server):
        query, address = server.recvfrom(4096)
        offset = 12
        while query[offset]:
            offset += query[offset] + 1
        question_end = offset + 5
        response = (query[:2] + struct.pack("!HHHHH", 0x8180, 1, 1, 0, 0)
                    + query[12:question_end] + b"\xc0\x0c"
                    + struct.pack("!HHIH", 1, 1, 60, 4)
                    + ipaddress.IPv4Address("192.168.2.48").packed)
        server.sendto(response, address)


class TestDnsProxy(unittest.TestCase):
    @staticmethod
    def query(domain, qtype=1, qclass=1):
        labels = b"".join(bytes([len(label)]) + label.encode() for label in domain.split("."))
        return (b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" + labels + b"\x00"
                + struct.pack("!HH", qtype, qclass))

    def test_rewrites_matching_domain_only(self):
        rules = [{"domain": "api.example.com", "ip": "192.168.50.10"}]
        response = dns_proxy.rewrite_response(self.query("api.example.com"), rules)
        self.assertIsNotNone(response)
        self.assertEqual(response[-4:], b"\xc0\xa8\x32\x0a")
        self.assertIsNone(dns_proxy.rewrite_response(self.query("other.example.com"), rules))

    def test_rewrites_subdomains_and_forwards_other_queries(self):
        rules = [{"domain": "example.com", "ip": "192.168.50.10"}]
        self.assertIsNotNone(dns_proxy.rewrite_response(self.query("api.example.com"), rules))
        self.assertIsNone(dns_proxy.rewrite_response(self.query("example.net"), rules))

    def test_refused_response_preserves_query_and_sets_refused_code(self):
        packet = self.query("other.example.com")
        response = dns_proxy.refused_response(packet)
        self.assertEqual(response[:2], packet[:2])
        self.assertEqual(struct.unpack("!H", response[2:4])[0] & 0xF, 5)
        self.assertEqual(response[12:], packet[12:])

    def handler(self, protocol, packet, rules, forward_unmatched=True):
        client = ("192.168.50.187", 49152)
        server = unittest.mock.Mock()
        server.rules.return_value = rules
        server.forward_unmatched = forward_unmatched
        sock = unittest.mock.Mock()
        if protocol == "UDP":
            handler = dns_proxy._UDPHandler.__new__(dns_proxy._UDPHandler)
            handler.request = (packet, sock)
        else:
            handler = dns_proxy._TCPHandler.__new__(dns_proxy._TCPHandler)
            frame = len(packet).to_bytes(2, "big") + packet
            sock.recv.side_effect = [frame[:1], frame[1:2], frame[2:8], frame[8:]]
            handler.request = sock
        handler.client_address = client
        handler.server = server
        return handler, server, sock

    def test_rewrite_logs_client_and_answer_for_udp_and_fragmented_tcp(self):
        packet = self.query("api-r.ha-kp.de")
        rules = [{"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"}]
        for protocol in ("UDP", "TCP"):
            with self.subTest(protocol=protocol):
                handler, server, sock = self.handler(protocol, packet, rules)
                with self.assertLogs("dns_proxy", level="INFO") as logs:
                    handler.handle()
                server.rules.assert_called_once_with("192.168.50.187")
                server.forward.assert_not_called()
                server.forward_tcp.assert_not_called()
                sent = (sock.sendto.call_args.args[0] if protocol == "UDP"
                        else sock.sendall.call_args.args[0][2:])
                self.assertEqual(sent[-4:], ipaddress.IPv4Address("192.168.50.1").packed)
                self.assertEqual(len(logs.output), 1)
                for value in ("192.168.50.187", "api-r.ha-kp.de", "type=A",
                              f"protocol={protocol}", "original=not determined",
                              "answer=192.168.50.1", "status=success"):
                    self.assertIn(value, logs.output[0])

    def test_unmatched_and_non_a_queries_are_forwarded_without_rewrite_logs(self):
        rules = [{"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"}]
        aaaa = self.query("api-r.ha-kp.de")[:-4] + b"\x00\x1c\x00\x01"
        for protocol in ("UDP", "TCP"):
            for packet in (self.query("other.example.com"), aaaa):
                with self.subTest(protocol=protocol, packet=packet):
                    handler, server, sock = self.handler(protocol, packet, rules)
                    server.forward.return_value = b"forwarded"
                    server.forward_tcp.return_value = b"forwarded"
                    with self.assertNoLogs("dns_proxy", level="INFO"):
                        handler.handle()
                    forward = server.forward if protocol == "UDP" else server.forward_tcp
                    forward.assert_called_once_with(packet)
                    if protocol == "UDP":
                        sock.sendto.assert_called_once_with(b"forwarded", handler.client_address)
                    else:
                        sock.sendall.assert_called_once_with(b"\x00\x09forwarded")

    def test_lan_listener_refuses_unconfigured_names_without_forwarding(self):
        packet = self.query("other.example.com")
        for protocol in ("UDP", "TCP"):
            with self.subTest(protocol=protocol):
                handler, server, sock = self.handler(protocol, packet, [], forward_unmatched=False)
                handler.handle()
                server.forward.assert_not_called()
                server.forward_tcp.assert_not_called()
                response = (sock.sendto.call_args.args[0] if protocol == "UDP"
                            else sock.sendall.call_args.args[0][2:])
                self.assertEqual(struct.unpack("!H", response[2:4])[0] & 0xF, 5)

    def test_lan_aaaa_nodata_is_scoped_to_matching_in_names(self):
        rules = [{"domain": "api-r.ha-kp.de", "ip": "192.168.2.48"}]
        cases = (
            ("API-R.HA-KP.DE", 28, 1, 0),
            ("device.api-r.ha-kp.de", 28, 1, 0),
            ("notapi-r.ha-kp.de", 28, 1, 5),
            ("other.example.com", 28, 1, 5),
            ("api-r.ha-kp.de", 15, 1, 5),
            ("api-r.ha-kp.de", 28, 3, 5),
        )
        for protocol in ("UDP", "TCP"):
            for domain, qtype, qclass, rcode in cases:
                with self.subTest(protocol=protocol, domain=domain, qtype=qtype, qclass=qclass):
                    packet = self.query(domain, qtype, qclass)
                    handler, server, sock = self.handler(
                        protocol, packet, rules, forward_unmatched=False)
                    handler.handle()
                    response = (sock.sendto.call_args.args[0] if protocol == "UDP"
                                else sock.sendall.call_args.args[0][2:])
                    txid, flags, questions, answers, authority, additional = struct.unpack(
                        "!HHHHHH", response[:12])
                    self.assertEqual(txid, 0x1234)
                    self.assertEqual(flags & 0x8000, 0x8000)
                    self.assertEqual(flags & 0x0100, 0x0100)
                    self.assertEqual(flags & 0xF, rcode)
                    self.assertEqual((questions, answers, authority, additional), (1, 0, 0, 0))
                    self.assertEqual(response[12:], packet[12:])
                    server.forward.assert_not_called()
                    server.forward_tcp.assert_not_called()

    def test_failed_rewrites_log_warning_without_success(self):
        packet = self.query("api-r.ha-kp.de")
        for protocol in ("UDP", "TCP"):
            with self.subTest(protocol=protocol, failure="invalid target"):
                handler, server, sock = self.handler(
                    protocol, packet, [{"domain": "api-r.ha-kp.de", "ip": "invalid"}])
                with self.assertLogs("dns_proxy", level="INFO") as logs:
                    handler.handle()
                self.assertEqual(len(logs.records), 1)
                self.assertEqual(logs.records[0].levelname, "WARNING")
                self.assertIn("192.168.50.187", logs.output[0])
                self.assertIn("api-r.ha-kp.de", logs.output[0])
                self.assertIn("status=failed", logs.output[0])
                server.forward.assert_not_called()
                server.forward_tcp.assert_not_called()
                sock.sendto.assert_not_called()
                sock.sendall.assert_not_called()

            with self.subTest(protocol=protocol, failure="send"):
                handler, server, sock = self.handler(
                    protocol, packet, [{"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"}])
                (sock.sendto if protocol == "UDP" else sock.sendall).side_effect = OSError()
                with self.assertLogs("dns_proxy", level="INFO") as logs:
                    handler.handle()
                self.assertEqual(len(logs.records), 1)
                self.assertEqual(logs.records[0].levelname, "WARNING")
                self.assertIn("answer=192.168.50.1", logs.output[0])
                self.assertIn("status=failed to send", logs.output[0])

    def test_real_udp_and_tcp_proxy_sockets_log_peer_address(self):
        packet = self.query("api-r.ha-kp.de")
        rules = unittest.mock.Mock(return_value=[
            {"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"}])
        for protocol, server_type, handler_type, sock_type in (
                ("UDP", dns_proxy._UDPServer, dns_proxy._UDPHandler, socket.SOCK_DGRAM),
                ("TCP", dns_proxy._TCPServer, dns_proxy._TCPHandler, socket.SOCK_STREAM)):
            with self.subTest(protocol=protocol):
                server = server_type(("127.0.0.1", 0), handler_type, rules, ("127.0.0.1", 53))
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                logged = threading.Event()
                original_log = dns_proxy._log_rewrite

                def log_and_signal(*args):
                    original_log(*args)
                    logged.set()

                try:
                    with unittest.mock.patch.object(dns_proxy, "_log_rewrite", log_and_signal), \
                            self.assertLogs("dns_proxy", level="INFO") as logs, \
                            socket.socket(socket.AF_INET, sock_type) as client:
                        client.settimeout(3)
                        client.connect(server.server_address)
                        if protocol == "UDP":
                            client.sendall(packet)
                            response = client.recv(4096)
                        else:
                            client.sendall(len(packet).to_bytes(2, "big") + packet)
                            length = int.from_bytes(dns_proxy._recv_exact(client, 2), "big")
                            response = dns_proxy._recv_exact(client, length)
                        self.assertTrue(logged.wait(3))
                    self.assertEqual(response[-4:], ipaddress.IPv4Address("192.168.50.1").packed)
                    self.assertIn("client=127.0.0.1", logs.output[0])
                    self.assertIn(f"protocol={protocol}", logs.output[0])
                finally:
                    server.shutdown()
                    server.server_close()
                    thread.join()
        self.assertEqual(rules.call_args_list,
                         [unittest.mock.call("127.0.0.1"), unittest.mock.call("127.0.0.1")])

    def test_isolated_dns_proxy_answers_rules_and_refuses_other_names_over_udp_and_tcp(self):
        rules = [{"domain": "api-r.ha-kp.de", "ip": "192.168.50.1"}]
        proxy = dns_proxy.DnsProxy("127.0.0.1", lambda _address: rules, port=0,
                                   forward_unmatched=False)
        proxy.start()
        try:
            for protocol, server in zip(("UDP", "TCP"), proxy._servers):
                with self.subTest(protocol=protocol):
                    for domain, qtype, expected_rcode in (
                            ("api-r.ha-kp.de", 1, 0),
                            ("api-r.ha-kp.de", 28, 0),
                            ("other.example.com", 28, 5)):
                        with socket.socket(socket.AF_INET,
                                           socket.SOCK_DGRAM if protocol == "UDP"
                                           else socket.SOCK_STREAM) as client:
                            client.settimeout(3)
                            client.connect(server.server_address)
                            query = self.query(domain, qtype)
                            if protocol == "UDP":
                                client.sendall(query)
                                response = client.recv(4096)
                            else:
                                client.sendall(len(query).to_bytes(2, "big") + query)
                                length = int.from_bytes(dns_proxy._recv_exact(client, 2), "big")
                                response = dns_proxy._recv_exact(client, length)
                        self.assertEqual(struct.unpack("!H", response[2:4])[0] & 0xF,
                                         expected_rcode)
                        if qtype == 1:
                            self.assertEqual(response[-4:],
                                             ipaddress.IPv4Address("192.168.50.1").packed)
                        elif expected_rcode == 0:
                            self.assertEqual(struct.unpack("!H", response[6:8])[0], 0)
                            self.assertEqual(response[12:], query[12:])
        finally:
            proxy.stop()


    def test_upstream_answers_from_others_or_with_another_id_are_ignored(self):
        packet = self.query("example.com")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as upstream, \
                socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as attacker:
            upstream.bind(("127.0.0.1", 0))
            upstream.settimeout(3)
            server = unittest.mock.Mock(_upstream=upstream.getsockname())
            result = []
            thread = threading.Thread(
                target=lambda: result.append(dns_proxy._Server.forward(server, packet)))
            thread.start()
            _, address = upstream.recvfrom(4096)
            attacker.sendto(packet[:2] + b"forged", address)
            upstream.sendto(b"\x00\x00other id", address)
            upstream.sendto(packet[:2] + b"real", address)
            thread.join(5)
        self.assertEqual(result, [packet[:2] + b"real"])

    def test_local_queries(self):
        network = ipaddress.IPv4Network("192.168.50.0/24")
        for name, qtype, local in (
                ("lamp.lan", 1, True), ("LAMP.lan", 28, True), ("lamp", 1, True),
                ("lamp", 16, False), ("example.com", 1, False), ("lan.example.com", 1, False),
                ("evillan", 16, False), ("x.evillan", 1, False),
                ("7.50.168.192.in-addr.arpa", 12, True), ("8.8.8.8.in-addr.arpa", 12, False),
                ("data.7.50.168.192.in-addr.arpa", 12, False)):
            with self.subTest(name=name, qtype=qtype):
                self.assertEqual(dns_proxy.is_local_query(self.query(name, qtype), network), local)
        header = self.query("a")[:12]
        for labels in (b"\x05x.lan\x00", b"\x01x\x04lan\xff\x00"):
            with self.subTest(labels=labels):
                self.assertFalse(dns_proxy.is_local_query(
                    header + labels + b"\0\1\0\1", network))
        self.assertFalse(dns_proxy.is_local_query(b"junk", network))

    def test_restricted_proxy_forwards_only_local_queries(self):
        for name, forwarded in (("lamp.lan", True), ("nas.fritz.box", True), ("ha.home.arpa", True),
                                ("example.com", False), ("notfritz.box", False), ("x.box", False)):
            packet = self.query(name)
            handler, server, sock = self.handler(
                "UDP", packet, [], lambda p: dns_proxy.is_local_query(
                    p, ipaddress.IPv4Network("192.168.50.0/24")))
            server.forward.return_value = b"answer"
            handler.handle()
            self.assertEqual(server.forward.called, forwarded)
            if not forwarded:
                self.assertEqual(sock.sendto.call_args.args[0][3] & 0xF, 5)

    def test_requests_are_limited_per_client_and_in_total(self):
        server = dns_proxy._UDPServer(("127.0.0.1", 0), dns_proxy._UDPHandler, None, None)
        try:
            with unittest.mock.patch.object(dns_proxy, "MAX_REQUESTS", 3), \
                    unittest.mock.patch.object(dns_proxy, "MAX_CLIENT_REQUESTS", 2):
                self.assertEqual([server._acquire("a") for _ in range(3)], [True, True, False])
                self.assertEqual([server._acquire("b") for _ in range(2)], [True, False])
                server._release("a")
                self.assertTrue(server._acquire("b"))
                for client in ("a", "b", "b"):
                    server._release(client)
                self.assertEqual(server._active, {})
        finally:
            server.server_close()

    def test_slow_tcp_client_is_dropped_and_releases_its_slot(self):
        proxy = dns_proxy.DnsProxy("127.0.0.1", lambda _address: [], port=0,
                                   forward_unmatched=False)
        with unittest.mock.patch.object(dns_proxy, "TIMEOUT", 0.3):
            proxy.start()
            try:
                server = proxy._servers[1]
                with socket.create_connection(server.server_address, timeout=3) as client, \
                        self.assertLogs("dns_proxy", "WARNING"):
                    started = time.monotonic()
                    try:
                        for _ in range(20):
                            client.sendall(b"\x01")
                            time.sleep(0.1)
                    except OSError:
                        pass
                    self.assertLess(time.monotonic() - started, 1.5)
                self.assertEqual(server._active, {})
            finally:
                proxy.stop()


class TestFirewall(unittest.TestCase):
    def test_no_internet_no_lan(self):
        rules = firewall.forward_rules(cfg(), "end0", {})
        self.assertEqual(rules[0][:4], ["-i", "end0", "-o", "wlan0"])
        self.assertIn("RELATED,ESTABLISHED", rules[0])
        # Their replies to the LAN, which they can't reach on their own
        self.assertEqual(rules[1][:4], ["-i", "wlan0", "-o", "end0"])
        self.assertIn("RELATED,ESTABLISHED", rules[1])
        # The LAN can reach the clients, but not the internet
        inbound = [r for r in rules[2:] if r[:4] == ["-i", "end0", "-o", "wlan0"]]
        self.assertEqual([r[5] for r in inbound[:-1]], list(firewall.PRIVATE_NETWORKS))
        self.assertTrue(all(r[-1] == "ACCEPT" for r in inbound[:-1]))
        self.assertEqual(inbound[-1], ["-i", "end0", "-o", "wlan0", "-j", "DROP"])
        # The clients can't reach the LAN or the internet
        outbound = rules[2 + len(inbound):]
        self.assertTrue(outbound and all(r[:4] == ["-i", "wlan0", "-o", "end0"] and "REJECT" in r
                                         for r in outbound))
        self.assertEqual(rules[-1][:4], ["-i", "wlan0", "-o", "end0"])
        # Only traffic to the upstream is filtered: the host and Docker's networks are left alone
        self.assertTrue(all("end0" in r for r in rules))

    def test_internet_and_overrides(self):
        rules = firewall.forward_rules(cfg(client_internet=True), "end0",
                                       {"aa:00:00:00:00:01": False})
        lan = [r for r in rules if "-d" in r]
        self.assertTrue(lan and all("REJECT" in r for r in lan))
        per_client = [r for r in rules if "--mac-source" in r]
        self.assertEqual(per_client, [["-i", "wlan0", "-o", "end0", "-m", "mac", "--mac-source",
                                       "aa:00:00:00:00:01", "-j", "REJECT", "--reject-with",
                                       "icmp-port-unreachable"]])
        self.assertEqual(rules[-1][-1], "ACCEPT")
        # The LAN rules come before the per-client ones, which come before the default
        self.assertLess(rules.index(lan[-1]), rules.index(per_client[0]))

    def test_lan(self):
        rules = firewall.forward_rules(cfg(client_lan=True), "end0", {})
        self.assertIn(["-i", "end0", "-o", "wlan0", "-s", "10.0.0.0/8", "-j", "ACCEPT"], rules)
        self.assertTrue(all(r[-1] == "ACCEPT" for r in rules if "-d" in r))

    def test_dns_rewrite_rules(self):
        rules = firewall.dns_rules(cfg(client_internet=True), ["aa:00:00:00:00:01"])
        self.assertEqual(len(rules), 2)
        self.assertEqual(rules[0][0:5], ["-i", "wlan0", "-d", "192.168.50.1", "-p"])
        self.assertIn(["-i", "wlan0", "-d", "192.168.50.1", "-p", "udp", "--dport", "53",
                       "-m", "mac", "--mac-source", "aa:00:00:00:00:01",
                       "-j", "DNAT", "--to-destination", "192.168.50.1:5353"], rules)
        bridge = cfg(mode="bridge", dhcp_start="192.168.1.230", dhcp_end="192.168.1.250")
        self.assertEqual(firewall.dns_rules(bridge, ["aa:00:00:00:00:01"]), [])

    def test_clients_own_connections_always_go_through_the_rules(self):
        rules = firewall.forward_rules(cfg(client_internet=True), "end0",
                                       {"aa:00:00:00:00:01": False})
        established = [r for r in rules if r[:2] == ["-i", "wlan0"] and "--ctstate" in r]
        self.assertEqual(len(established), 1)
        self.assertEqual(established[0][established[0].index("--ctdir") + 1], "REPLY")

    def test_client_isolation_covers_the_way_through_the_host(self):
        rule = ["-i", "wlan0", "-o", "wlan0", "-j", "DROP"]
        isolated = cfg(client_isolation=True)
        self.assertEqual(firewall.forward_rules(isolated, "end0", {})[0], rule)
        self.assertEqual(firewall.forward_rules(isolated, None, {}), [rule])
        self.assertNotIn(rule, firewall.forward_rules(cfg(), "end0", {}))
        self.assertEqual(firewall.nat_rules(isolated, None), [])

    def test_restricted_dns_rules(self):
        denied, allowed, other = (f"aa:00:00:00:00:0{i}" for i in (1, 2, 3))

        def summary(rules):
            return [(rule[rule.index("--mac-source") + 1] if "--mac-source" in rule else "*",
                     rule[-1].rpartition(":")[2]) for rule in rules]
        config_ = cfg(client_internet=True)
        rules = firewall.dns_rules(config_, [denied, other], {denied: False})
        self.assertEqual(summary(rules), [(denied, "5354")] * 4 + [(other, "5353")] * 2)
        # Whatever DNS server the client asks, but not mDNS
        self.assertNotIn("-d", rules[0])
        self.assertEqual(rules[2][2:4], ["-d", "192.168.50.1"])
        config_.client_internet = False
        rules = firewall.dns_rules(config_, [allowed, other], {allowed: True})
        self.assertEqual(summary(rules), [(allowed, "5353")] * 2 + [(allowed, "RETURN")]
                         + [("*", "5354")] * 4)

    def test_ipv6_is_blocked(self):
        self.assertEqual(firewall.ipv6_rules(cfg(client_isolation=True), "end0"), [
            ["-i", "wlan0", "-o", "wlan0", "-j", "DROP"],
            ["-i", "wlan0", "-o", "end0", "-j", "DROP"],
            ["-i", "end0", "-o", "wlan0", "-j", "DROP"]])
        self.assertEqual(firewall.ipv6_rules(cfg(), None), [])
        calls = []

        def run(args):
            calls.append(args)
            return not args[0].startswith("ip6tables") and args[4] != "-C"
        fw = firewall.Firewall("iptables-legacy", run)
        with unittest.mock.patch("firewall.ipv6_forwarded", return_value=None):
            fw.apply(cfg(), "end0", {})
        self.assertEqual({args[0] for args in calls}, {"iptables-legacy"})
        with unittest.mock.patch("firewall.ipv6_forwarded", return_value=False), \
                self.assertLogs("firewall", "WARNING"):
            fw.apply(cfg(), "end0", {})
        self.assertIn("ip6tables-legacy", {args[0] for args in calls})
        with unittest.mock.patch("firewall.ipv6_forwarded", return_value=True), \
                self.assertRaises(firewall.FirewallError):
            fw.apply(cfg(), "end0", {})

    def test_ipv6_forwarded(self):
        with tempfile.TemporaryDirectory() as proc:
            for name, value in (("all", "0"), ("wlan0", "1")):
                os.mkdir(os.path.join(proc, name))
                with open(os.path.join(proc, name, "forwarding"), "w") as file:
                    file.write(value + "\n")
            self.assertTrue(firewall.ipv6_forwarded(["all", "wlan0"], proc))
            self.assertFalse(firewall.ipv6_forwarded(["all", "gone"], proc))
        self.assertIsNone(firewall.ipv6_forwarded(["all"], proc))

    def test_apply_raises_when_a_rule_fails(self):
        for failing in ("-A", "-I", "-F"):
            with self.subTest(failing=failing):
                fw = firewall.Firewall(run=lambda args: args[4] not in (failing, "-N", "-C"))
                with self.assertRaises(firewall.FirewallError):
                    fw.apply(cfg(), "end0", {})
        with self.assertLogs("firewall", "WARNING"), self.assertRaises(firewall.FirewallError):
            firewall.Firewall("no-such-iptables").apply(cfg(), "end0", {})

    def test_apply_and_remove(self):
        calls = []
        existing = set()

        def run(args):
            calls.append(args[2:])
            op = args[4] if args[2] == "-t" else args[2]
            if op == "-N":
                return args[5] not in existing
            if op == "-C":
                return False
            return True
        fw = firewall.Firewall("iptables-nft", run)
        fw.apply(cfg(), "end0", {})
        self.assertIn(["-t", "filter", "-I", "FORWARD", "1", "-j", firewall.FORWARD_CHAIN], calls)
        self.assertIn(["-t", "nat", "-A", firewall.NAT_CHAIN, "-s", "192.168.50.0/24", "-o", "end0",
                       "-j", "MASQUERADE"], calls)
        self.assertIn(["-t", "nat", "-I", "PREROUTING", "1", "-j", firewall.DNS_CHAIN], calls)
        calls.clear()
        deleted = []

        def run_remove(args):
            calls.append(args[2:])
            if args[4] == "-D":
                deleted.append(args)
                return len(deleted) <= 1  # one jump to delete per chain
            return True
        firewall.Firewall("iptables-nft", run_remove).remove()
        self.assertIn(["-t", "filter", "-X", firewall.FORWARD_CHAIN], calls)

    def test_detect(self):
        class R:
            def __init__(self, code, out):
                self.returncode, self.stdout = code, out
        self.assertEqual(firewall.detect_iptables(
            lambda a: R(0, "-A FORWARD -j DOCKER-USER") if a[0] == "iptables-legacy" else R(0, "")),
            "iptables-legacy")
        self.assertEqual(firewall.detect_iptables(lambda a: R(0, "-A FORWARD -j DOCKER-USER")), "iptables-nft")


class TestNetsetup(unittest.TestCase):
    def test_adapter_id_is_the_permanent_address(self):
        for output, expected in (('[{"address":"aa"}]', "aa"), ("", None), ("[]", None),
                                 ('[{"address":"aa","permaddr":"bb"}]', "bb")):
            with unittest.mock.patch("netsetup.run", return_value=unittest.mock.Mock(
                    stdout=output)):
                self.assertEqual(netsetup.adapter_id("wlan1"), expected)
        self.assertIsNone(netsetup.interface_index("does-not-exist"))

    def test_adapter_details(self):
        def details(driver, bus, kernel):
            links = {"driver": driver, "subsystem": bus}
            with unittest.mock.patch("os.readlink", lambda path: links[path.split("/")[-1]]), \
                    unittest.mock.patch("os.uname", return_value=unittest.mock.Mock(
                        release=kernel)):
                return netsetup.adapter_details("wlan1")

        stick = {"kind": "usb", "chip": "RTL8812BU"}
        for kernel, unreliable in (("6.18.59-haos-raspi", True), ("6.12.90", True),
                                   ("6.18.64-haos", False), ("6.19.0", False), ("7.0", False)):
            self.assertEqual(details("rtw88_8822bu", "usb", kernel),
                             {**stick, "unreliable": unreliable})
        self.assertEqual(details("brcmfmac", "sdio", "6.18.59"),
                         {"kind": "builtin", "chip": None, "unreliable": False})
        self.assertFalse(details("rtw88_8822be", "pci", "6.18.59")["unreliable"])

    def test_client_limit(self):
        def limit(phy_info="", driver=None, chip=None):
            outputs = {"dev": "Interface wlan0\n\twiphy 0\n", "phy": phy_info}
            link = {"return_value": f"../../../bus/usb/drivers/{driver}"} if driver \
                else {"side_effect": OSError}
            file = {"read_data": chip} if chip else {}
            opened = unittest.mock.mock_open(**file)
            if not chip:
                opened.side_effect = OSError
            with unittest.mock.patch.object(
                    netsetup, "run", lambda args, check=False: unittest.mock.Mock(
                        stdout=outputs[args[1]])), \
                    unittest.mock.patch("os.readlink", **link), \
                    unittest.mock.patch("builtins.open", opened):
                return netsetup.client_limit("wlan0")

        self.assertEqual(limit("\tMaximum associated stations in AP mode: 32\n", "mt7921u"),
                         {"count": 32, "exact": True})
        self.assertEqual(limit("", "brcmfmac", "0xa9bf\n"), {"count": 7, "exact": False})
        self.assertEqual(limit("", "ath9k_htc"), {"count": 7, "exact": False})
        self.assertIsNone(limit("", "brcmfmac", "0xa9a6\n"))
        self.assertIsNone(limit("", "mt76x2u"))
        self.assertIsNone(limit())

    def test_uplinks_leave_out_the_own_and_container_interfaces(self):
        found = [(name, ipaddress.IPv4Interface(address)) for name, address in (
            ("lo", "127.0.0.1/8"), ("end0", "192.168.1.20/24"), ("end0", "192.168.1.21/24"),
            ("wlan0", "192.168.50.1/24"), ("hassio", "172.30.32.1/23"),
            ("docker0", "172.30.232.1/23"), ("br-0123456789ab", "172.18.0.1/16"),
            ("vethab12", "169.254.1.1/16"), ("br0", "10.1.0.2/24"), ("wg0", "10.8.0.2/24"))]
        with unittest.mock.patch("netsetup.addresses", return_value=found), \
                unittest.mock.patch("netsetup.default_route_interface", return_value="end0"):
            self.assertEqual(netsetup.uplinks("wlan0"), {"automatic": "end0", "interfaces": [
                {"name": "end0", "address": "192.168.1.20"},
                {"name": "br0", "address": "10.1.0.2"}, {"name": "wg0", "address": "10.8.0.2"}]})

    def test_overlap(self):
        host = [("end0", ipaddress.IPv4Interface("192.168.2.10/24")),
                ("wlan0", ipaddress.IPv4Interface("192.168.50.1/24"))]
        netsetup.check_overlap(cfg(), host)  # its own interface doesn't count
        # Issue #22: the AP's network was the LAN's
        with self.assertRaisesRegex(ConfigError, "overlaps 192.168.2.0/24 of end0"):
            netsetup.check_overlap(cfg(address="192.168.2.1"), host)


class TestBridge(unittest.TestCase):
    LAN = ipaddress.IPv4Interface("10.0.0.5/24")
    GW = ipaddress.IPv4Address("10.0.0.1")

    def bridged(self, **options):
        c = cfg(mode="bridge", dhcp_start="10.0.0.230", dhcp_end="10.0.0.250", **options)
        config.bridge_to(c, self.LAN, self.GW)
        return c

    def test_config(self):
        c = self.bridged()
        self.assertEqual((c.address, c.gateway, str(c.network)), (self.LAN, self.GW, "10.0.0.0/24"))
        self.assertEqual([str(n) for n in c.pool],
                         ["10.0.0.230/31", "10.0.0.232/29", "10.0.0.240/29", "10.0.0.248/31",
                          "10.0.0.250/32"])

    def test_invalid(self):
        with self.assertRaisesRegex(ConfigError, "needs dhcp_start"):
            cfg(mode="bridge")
        for start, end, message in (("192.168.1.230", "192.168.1.250", "not a host address"),
                                    ("10.0.0.2", "10.0.0.9", "Home Assistant's address"),
                                    ("10.0.0.1", "10.0.0.4", "router")):
            c = cfg(mode="bridge", dhcp_start=start, dhcp_end=end)
            with self.assertRaisesRegex(ConfigError, message):
                config.bridge_to(c, self.LAN, self.GW)
        with self.assertRaisesRegex(ConfigError, "no default gateway"):
            config.bridge_to(cfg(mode="bridge", dhcp_start="10.0.0.230", dhcp_end="10.0.0.250"),
                             self.LAN, None)

    def test_dnsmasq(self):
        conf = dnsmasq.dnsmasq_conf(self.bridged(), "/data/l", "/data/h", "end0").splitlines()
        for line in ("port=0", "except-interface=end0",
                     "dhcp-range=10.0.0.230,10.0.0.250,255.255.255.0,24h",
                     "dhcp-option=option:router,10.0.0.1", "dhcp-option=option:dns-server,10.0.0.1"):
            self.assertIn(line, conf)
        self.assertFalse([line for line in conf if line.startswith(("listen-address", "domain="))])

    def test_firewall(self):
        c = self.bridged(client_internet=True, client_lan=True)
        self.assertEqual(firewall.nat_rules(c, "end0"), [])
        self.assertIn(["-i", "wlan0", "-o", "end0", "-j", "ACCEPT"],
                      firewall.forward_rules(c, "end0", {}))

    def test_reserved_ip_in_range(self):
        with tempfile.TemporaryDirectory() as d:
            store = ClientStore(os.path.join(d, "clients.json"))
            c = self.bridged()
            store.update("aa:bb:cc:dd:ee:ff", {"reserved_ip": "10.0.0.240"}, c)
            with self.assertRaisesRegex(ValueError, "not in the DHCP range"):
                store.update("aa:bb:cc:dd:ee:ff", {"reserved_ip": "10.0.0.20"}, c)

    def test_gateway_and_address(self):
        routes = [{"dst": "default", "gateway": "10.0.0.1", "dev": "end0", "metric": 100}]
        with unittest.mock.patch.object(netsetup, "_default_routes", return_value=routes):
            self.assertEqual(netsetup.default_gateway("end0"), self.GW)
            self.assertIsNone(netsetup.default_gateway("wlan0"))
        self.assertEqual(netsetup.interface_address("end0", [("wlan0", None), ("end0", self.LAN)]),
                         self.LAN)


class TestClients(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "clients.json")
        self.now = 1000.0
        self.store = ClientStore(self.path, clock=lambda: self.now)
        self.cfg = cfg(address="11.0.0.1")

    def tearDown(self):
        self.tmp.cleanup()

    def test_update_and_persist(self):
        changed = self.store.update("AA-00-00-00-00-01", {"name": " Lamp ", "reserved_ip": "11.0.0.10",
                                                          "internet": "allow", "dns": "rewrite",
                                                          "dns_rules": [{"domain": "api.example.com",
                                                                         "ip": "11.0.0.10"}]},
                                    self.cfg)
        self.assertEqual(sorted(changed), ["dns", "dns_rules", "internet", "name", "reserved_ip"])
        again = ClientStore(self.path)
        self.assertEqual(again.get("aa:00:00:00:00:01")["name"], "Lamp")
        self.assertEqual(again.internet_overrides(False), {"aa:00:00:00:00:01": True})
        self.assertEqual(again.internet_overrides(True), {})
        self.assertEqual(again.dns_rewrite_macs(), ["aa:00:00:00:00:01"])
        self.assertEqual(again.dns_rewrite_rules("aa:00:00:00:00:01"),
                         [{"domain": "api.example.com", "ip": "11.0.0.10"}])

    def test_validation(self):
        mac = "aa:00:00:00:00:01"
        for changes in ({"reserved_ip": "11.0.1.10"}, {"reserved_ip": "11.0.0.1"},
                        {"reserved_ip": "nope"}, {"internet": "maybe"}, {"dns": "maybe"},
                        {"dns_rules": [{"domain": "bad_domain", "ip": "11.0.0.10"}]},
                        {"dns_rules": [{"domain": "api.example.com", "ip": "bad"}]},
                        {"color": "red"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.store.update(mac, changes, self.cfg)
        self.store.update(mac, {"reserved_ip": "11.0.0.10"}, self.cfg)
        with self.assertRaisesRegex(ValueError, "already reserved"):
            self.store.update("aa:00:00:00:00:02", {"reserved_ip": "11.0.0.10"}, self.cfg)
        with self.assertRaises(ValueError):
            self.store.update("not-a-mac", {}, self.cfg)

    def test_dns_rules_are_selected_by_ip(self):
        mac = "aa:00:00:00:00:01"
        self.store.update(mac, {"dns": "rewrite", "dns_rules": [
            {"domain": "api.example.com", "ip": "11.0.0.10"},
        ]}, self.cfg)
        leases = {mac: {"ip": "11.0.0.101"}}
        self.assertEqual(self.store.dns_rewrite_rules_for_ip("11.0.0.101", leases),
                         [{"domain": "api.example.com", "ip": "11.0.0.10"}])
        self.assertEqual(self.store.dns_rewrite_rules_for_ip("11.0.0.102", leases), [])

    def test_rules_of_a_turned_off_rewrite_do_not_apply(self):
        mac = "aa:00:00:00:00:01"
        self.store.update(mac, {"dns": "default", "dns_rules": [
            {"domain": "api.example.com", "ip": "11.0.0.10"}]}, self.cfg)
        self.assertEqual(
            self.store.dns_rewrite_rules_for_ip("11.0.0.101", {mac: {"ip": "11.0.0.101"}}), [])

    def test_update_changes_all_or_nothing(self):
        mac = "aa:00:00:00:00:01"
        for changes in ({"blocked": True, "internet": "maybe"}, {"blocked": "false"},
                        {"name": "x", "unknown": 1}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.store.update(mac, changes, self.cfg)
            self.assertEqual(self.store.clients, {})
        with unittest.mock.patch("clients.os.replace", side_effect=OSError("disk full")), \
                self.assertRaises(OSError):
            self.store.update(mac, {"blocked": True}, self.cfg)
        self.assertEqual(self.store.clients, {})
        self.assertEqual(self.store.update(mac, {"blocked": True}, self.cfg), ["blocked"])

    def test_backup_and_restore(self):
        self.store.update("AA-00-00-00-00-01", {
            "name": "Lamp", "reserved_ip": "11.0.0.10", "internet": "allow",
            "dns": "rewrite", "dns_rules": [{"domain": "api.example.com", "ip": "11.0.0.10"}],
        }, self.cfg)
        backup = self.store.backup()
        self.assertEqual(backup["aa:00:00:00:00:01"]["name"], "Lamp")

        self.store.update("aa:00:00:00:00:01", {"name": "Changed"}, self.cfg)
        self.store.restore(backup, self.cfg)
        self.assertEqual(self.store.get("aa:00:00:00:00:01")["name"], "Lamp")
        self.assertEqual(ClientStore(self.path).backup(), backup)

    def test_restore_is_atomic_and_validates(self):
        self.store.update("aa:00:00:00:00:01", {"name": "Original"}, self.cfg)
        invalid = {
            "aa:00:00:00:00:02": {"dns": "invalid"},
            "aa:00:00:00:00:03": {"name": "Would be imported"},
        }
        with self.assertRaisesRegex(ValueError, "dns"):
            self.store.restore(invalid, self.cfg)
        self.assertEqual(self.store.get("aa:00:00:00:00:01")["name"], "Original")
        self.assertNotIn("aa:00:00:00:00:03", self.store.clients)

    def test_merged(self):
        self.store.update("aa:00:00:00:00:01", {"name": "Lamp"}, self.cfg)
        stations = {"aa:00:00:00:00:02": {"signal": -50, "connected_time": 10}}
        leases = {"aa:00:00:00:00:02": {"ip": "11.0.0.102", "hostname": "esp-plug", "expiry": 0},
                  "aa:00:00:00:00:01": {"ip": "11.0.0.101", "hostname": "lamp-123", "expiry": 0}}
        self.store.seen(stations, leases)
        merged = self.store.merged(stations, leases)
        self.assertEqual([c["name"] for c in merged], ["esp-plug", "Lamp"])  # connected first
        plug, lamp = merged
        self.assertTrue(plug["online"])
        self.assertEqual((plug["ip"], plug["signal"], plug["last_seen"]), ("11.0.0.102", -50, 1000.0))
        self.assertEqual((lamp["custom_name"], lamp["hostname"], lamp["online"]), ("Lamp", "lamp-123", False))

    def test_seen_saves_only_news(self):
        self.store.seen({"aa:00:00:00:00:01": {}}, {})
        mtime = os.stat(self.path).st_mtime_ns
        os.utime(self.path, ns=(0, 0))
        self.now += 30
        self.store.seen({"aa:00:00:00:00:01": {}}, {})
        self.assertEqual(os.stat(self.path).st_mtime_ns, 0)
        self.assertNotEqual(mtime, 0)

    def test_forget_hides_lease_until_reconnection_even_after_restart(self):
        mac = "aa:00:00:00:00:01"
        other = "aa:00:00:00:00:02"
        leases = {
            mac: {"ip": "11.0.0.101", "hostname": "lamp", "expiry": 0},
            other: {"ip": "11.0.0.102", "hostname": "plug", "expiry": 0},
        }
        self.store.update(mac, {"name": "Custom name", "dns": "rewrite"}, self.cfg)
        self.store.forget(mac)
        self.assertEqual([c["mac"] for c in self.store.merged({}, leases)], [other])
        self.assertNotIn(mac, self.store.backup())

        restarted = ClientStore(self.path, clock=lambda: self.now)
        restarted.seen({}, leases)
        self.assertEqual([c["mac"] for c in restarted.merged({}, leases)], [other])
        restarted.seen({mac: {}}, leases)
        client = next(c for c in restarted.merged({mac: {}}, leases) if c["mac"] == mac)
        self.assertTrue(client["online"])
        self.assertEqual((client["custom_name"], client["dns"]), ("", "default"))
        self.assertNotIn(mac, ClientStore(self.path).forgotten)

    def test_restore_and_update_unhide_forgotten_devices(self):
        mac = "aa:00:00:00:00:01"
        leases = {mac: {"ip": "11.0.0.101", "hostname": "lamp", "expiry": 0}}
        self.store.forget(mac)
        self.store.restore({mac: {"name": "Restored"}}, self.cfg)
        self.assertEqual(self.store.merged({}, leases)[0]["name"], "Restored")
        self.store.forget(mac)
        self.store.update(mac, {"name": "Updated"}, self.cfg)
        self.assertEqual(ClientStore(self.path).merged({}, leases)[0]["name"], "Updated")


class TestRouterDnsSettings(unittest.TestCase):
    def test_stop_does_not_touch_interface_if_start_never_prepared_it(self):
        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(), data_dir=directory, run_dir=directory)
            with unittest.mock.patch("router.netsetup.teardown_address") as teardown:
                router.stop()
            teardown.assert_not_called()
    def test_runtime_settings_persist_without_replacing_device_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(), data_dir=directory, run_dir=directory)
            mac = "aa:00:00:00:00:01"
            router.store.update(mac, {
                "dns": "rewrite",
                "dns_rules": [{"domain": "device.example.com", "ip": "192.168.50.10"}],
            }, router.cfg)
            with unittest.mock.patch.object(router, "_configure_lan_dns") as configure:
                result = router.update_dns_settings({
                    "dns_servers": ["1.1.1.1", "9.9.9.9"],
                    "lan_dns_rewrites": [
                        {"domain": "api.example.com", "ip": "192.168.2.48"},
                    ],
                })
            self.assertEqual(router.cfg.dns_servers, ["1.1.1.1", "9.9.9.9"])
            configure.assert_called_once_with()
            self.assertEqual(result["settings"]["lan_dns_rewrites"], [
                {"domain": "api.example.com", "ip": "192.168.2.48"},
            ])
            restarted = Router(cfg(), data_dir=directory, run_dir=directory)
            client = restarted.store.get(mac)
            self.assertEqual(client["dns"], "rewrite")
            self.assertEqual(client["dns_rules"], [
                {"domain": "device.example.com", "ip": "192.168.50.10"},
            ])
            self.assertEqual(restarted.cfg.dns_servers, ["1.1.1.1", "9.9.9.9"])

    def test_partial_settings_update_preserves_the_other_dns_section(self):
        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(dns_servers=["9.9.9.9"], lan_dns_rewrites=[
                {"domain": "api.example.com", "ip": "192.168.2.48"},
            ]), data_dir=directory, run_dir=directory)
            router.update_dns_settings({"dns_servers": ["1.1.1.1"]})
            self.assertEqual(router.dns_settings_store.get(), dns_values(
                dns_servers=["1.1.1.1"],
                lan_dns_rewrites=[{"domain": "api.example.com", "ip": "192.168.2.48"}]))

    def test_iot_dns_update_restarts_only_dnsmasq_with_new_dhcp_option(self):
        class FakeProcess:
            def __init__(self):
                self.active = True
                self.started = False

            def running(self):
                return self.active

            def stop(self):
                self.active = False

            def start(self):
                self.active = True
                self.started = True

        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(), data_dir=directory, run_dir=directory)
            old_process = FakeProcess()
            router.dnsmasq = old_process
            replacement = FakeProcess()
            with unittest.mock.patch("router.Process", return_value=replacement):
                router.update_dns_settings({
                    "dns_servers": ["1.1.1.1"],
                    "lan_dns_rewrites": [],
                })
            self.assertFalse(old_process.active)
            self.assertTrue(replacement.started)
            with open(router.paths["dnsmasq_conf"]) as conf:
                self.assertIn("dhcp-option=option:dns-server,1.1.1.1", conf.read())

    def test_failed_iot_dns_restart_restores_previous_settings(self):
        class FakeProcess:
            def __init__(self):
                self.active = True

            def running(self):
                return self.active

            def stop(self):
                self.active = False

            def start(self):
                self.active = True

        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(dns_servers=["9.9.9.9"]), data_dir=directory,
                            run_dir=directory)
            process = FakeProcess()
            router.dnsmasq = process
            replacement = unittest.mock.Mock()
            replacement.start.side_effect = OSError("dnsmasq failed")
            with unittest.mock.patch("router.Process", return_value=replacement):
                with self.assertRaisesRegex(RuntimeError, "Could not apply Wi-Fi DNS"):
                    router.update_dns_settings({
                        "dns_servers": ["1.1.1.1"],
                        "lan_dns_rewrites": [],
                    })
            self.assertEqual(router.cfg.dns_servers, ["9.9.9.9"])
            self.assertTrue(process.active)
            self.assertEqual(router.dns_settings_store.get()["dns_servers"], ["9.9.9.9"])

    def test_diagnostic_checks_listener_resolver_and_server_independently(self):
        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(lan_dns_rewrites=[
                {"domain": "api-r.ha-kp.de", "ip": "192.168.2.48"},
            ]), data_dir=directory, run_dir=directory)
            router.lan_dns_address = "192.168.2.48"
            router.lan_dns_proxy = unittest.mock.Mock()
            router.lan_dns_proxy.running.return_value = True

            def resolve(server, domain):
                if server == "172.30.32.3":
                    raise socket.timeout("resolver timed out")
                return ["192.168.2.48"]

            with unittest.mock.patch("router.dns_probe.resolve_a", side_effect=resolve), \
                 unittest.mock.patch("router.dns_probe.check_tcp", return_value=True) as check:
                self.assertEqual(router.diagnose_dns()["service"], {"status": "not_configured"})
                check.assert_not_called()
                router.update_dns_settings({"diagnostic_host": "192.168.1.20",
                                            "diagnostic_port": 8080})
                result = router.diagnose_dns()
                check.assert_called_once_with("192.168.1.20", 8080)
            self.assertEqual(result["lan_listener"]["status"], "working")
            self.assertEqual(result["home_assistant_resolver"]["status"], "error")
            self.assertEqual(result["home_assistant_resolver"]["checks"][0]["status"], "error")
            self.assertEqual(result["service"]["status"], "reachable")

    def test_dns_state_reports_listener_bind_error(self):
        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(lan_dns_rewrites=[
                {"domain": "api.example.com", "ip": "192.168.2.48"},
            ]), data_dir=directory, run_dir=directory)
            router.lan_dns_error = "Address already in use"
            self.assertEqual(router.dns_state()["lan"]["status"], "error")
            self.assertIn("Address already in use", router.dns_state()["lan"]["message"])

    def test_lan_dns_bind_error_is_reported_without_losing_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            router = Router(cfg(lan_dns_rewrites=[
                {"domain": "api.example.com", "ip": "192.168.2.48"},
            ]), data_dir=directory, run_dir=directory)
            router.upstream = "eth0"
            with unittest.mock.patch("router.netsetup.addresses", return_value=[]), \
                 unittest.mock.patch("router.netsetup.interface_address",
                                     return_value=ipaddress.IPv4Interface("192.168.2.48/24")), \
                 unittest.mock.patch("router.dns_proxy.DnsProxy") as proxy, \
                 self.assertLogs("router", level="WARNING") as logs:
                proxy.return_value.start.side_effect = OSError("Address already in use")
                router._configure_lan_dns()
            self.assertIn("Address already in use", " ".join(logs.output))
            self.assertIsNone(router.lan_dns_proxy)
            self.assertEqual(router.lan_dns_error, "Address already in use")
            self.assertEqual(router.dns_settings_store.get()["lan_dns_rewrites"], [
                {"domain": "api.example.com", "ip": "192.168.2.48"},
            ])
            self.assertEqual(router.dns_state()["lan"]["status"], "error")


class TestPrivateFiles(unittest.TestCase):
    def test_password_files_are_private_even_when_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "hostapd.conf")
            with open(f"{path}.tmp", "w"):
                os.chmod(f"{path}.tmp", 0o644)
            Router._write(path, "secret", private=True)
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            settings = os.path.join(directory, "router-settings.json")
            router_settings.RouterSettingsStore(settings, {})
            self.assertEqual(os.stat(settings).st_mode & 0o777, 0o600)


class TestRouterFirewall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.router = Router(cfg(), data_dir=tmp.name, run_dir=tmp.name)
        self.router.started_at = 1.0
        self.router.upstream = "end0"
        self.router.firewall = unittest.mock.Mock()
        self.router.hostapd = unittest.mock.Mock(failures=0, started=0.0)
        self.route = unittest.mock.patch("router.netsetup.default_route_interface",
                                         return_value="end0").start()
        self.addCleanup(unittest.mock.patch.stopall)

    def test_failure_turns_wifi_off_until_the_rules_are_set(self):
        router = self.router
        router.firewall.apply.side_effect = firewall.FirewallError("failed")
        with self.assertLogs("router", "ERROR"), self.assertRaises(firewall.FirewallError):
            router.update_client("aa:00:00:00:00:01", {"internet": "allow"})
        router.hostapd.stop.assert_called_once_with()
        router.hostapd.running.return_value = False
        with self.assertLogs("router", "ERROR"):
            router.supervise()
        router.hostapd.start.assert_not_called()
        self.assertIn("Wi-Fi is off", router.error)
        router.firewall.apply.side_effect = None
        with unittest.mock.patch("router.time.sleep"):
            router.supervise()
        router.hostapd.start.assert_called_once_with()
        self.assertIsNone(router.error)

    def test_rules_follow_the_default_route(self):
        router = self.router
        router.supervise()
        self.route.return_value = None
        router.supervise()
        router.firewall.apply.assert_not_called()
        self.route.return_value = "end1"
        router.supervise()
        self.assertEqual(router.firewall.apply.call_args.args[1], "end1")

    def test_rules_are_set_when_a_route_appears(self):
        self.router.upstream = None
        self.router.supervise()
        self.assertEqual(self.router.firewall.apply.call_args.args[1], "end0")

    def test_restricted_dns_is_restarted(self):
        router = self.router
        router.dns_proxy = unittest.mock.Mock()
        with unittest.mock.patch("router.dns_proxy.DnsProxy") as proxy:
            proxy.return_value.start.side_effect = OSError("Address in use")
            with self.assertLogs("router", "WARNING"):
                router.supervise()
            self.assertEqual(router.dns_state()["restricted"]["error"], "Address in use")
            proxy.return_value.start.side_effect = None
            router.supervise()
            self.assertEqual(proxy.call_args.kwargs["port"], firewall.RESTRICTED_DNS_PORT)
            self.assertIsNone(router.dns_state()["restricted"]["error"])

    def test_the_former_restrict_dns_switch_is_ignored(self):
        old = {**self.router.dns_settings_store.get(), "restrict_dns": False}
        self.router.update_dns_settings(old)
        self.assertNotIn("restrict_dns", self.router.dns_settings_store.get())
        with open(self.router.dns_settings_store.path, "w") as file:
            json.dump({"version": 1, **old}, file)
        store = dns_settings.DnsSettingsStore(self.router.dns_settings_store.path, None)
        self.assertNotIn("restrict_dns", store.get())

    def test_unreachable_hostapd_does_not_keep_the_rest_from_being_applied(self):
        router = self.router
        router.ctrl = unittest.mock.Mock()
        router.ctrl.deny.side_effect = OSError("no socket")
        mac = "aa:00:00:00:00:01"
        with self.assertRaises(OSError):
            router.update_client(mac, {"blocked": True, "internet": "allow"})
        router.firewall.apply.assert_called_once()
        with open(router.paths["deny"]) as file:
            self.assertEqual(file.read(), f"{mac}\n")

    def test_state_uses_the_last_poll_and_never_waits(self):
        router = self.router
        router.ctrl = unittest.mock.Mock()
        router.ctrl.stations.return_value = {"aa:00:00:00:00:01": {"authorized": True}}
        router.poll()
        router.ctrl.reset_mock()
        manager = router_manager.RouterManager.__new__(router_manager.RouterManager)
        manager.router, manager.lock = router, threading.RLock()
        self.assertEqual(manager.state()["counts"]["online"], 1)
        locked, release = threading.Event(), threading.Event()

        def hold():
            with manager.lock, router.lock:
                locked.set()
                release.wait(5)
        thread = threading.Thread(target=hold)
        thread.start()
        try:
            locked.wait(5)
            started = time.monotonic()
            self.assertEqual(manager.state()["counts"]["online"], 1)
            self.assertLess(time.monotonic() - started, 1)
        finally:
            release.set()
            thread.join()
        self.assertEqual(router.ctrl.mock_calls, [])

    def test_stations_without_the_password_are_not_recorded(self):
        self.router.ctrl = unittest.mock.Mock()
        self.router.ctrl.stations.return_value = {
            "aa:00:00:00:00:01": {"authorized": True}, "aa:00:00:00:00:02": {"authorized": False}}
        self.router.poll()
        self.assertEqual(list(self.router.store.clients), ["aa:00:00:00:00:01"])
        self.assertEqual([c["mac"] for c in self.router.clients()], ["aa:00:00:00:00:01"])


class TestRouterClientConfig(unittest.TestCase):
    def test_notices_when_nothing_is_received(self):
        macs = ["aa:00:00:00:00:01", "aa:00:00:00:00:02"]
        with tempfile.TemporaryDirectory() as tmp, \
                unittest.mock.patch("router.probe") as probe:
            router = Router(cfg(), data_dir=tmp, run_dir=tmp)
            router.ctrl = unittest.mock.Mock()
            with open(router.paths["leases"], "w") as file:
                file.write(f"0 {macs[0]} 192.168.50.101 lamp *\n")

            def poll(*seconds):
                router.ctrl.stations.return_value = {
                    mac: {"inactive_msec": idle if idle is None else idle * 1000}
                    for mac, idle in zip(macs, seconds)}
                router.poll()
                return router.silent, router.state()["counts"]["online"]

            self.assertEqual(poll(0, 5), (False, 2))
            probe.assert_not_called()
            self.assertEqual(poll(25, 30), (False, 2))
            probe.assert_called_once_with(["192.168.50.101"])
            self.assertEqual(poll(3, 300), (False, 2))
            self.assertEqual(poll(65, 90), (True, 0))
            self.assertEqual(router.missing(router.expected()), ["lamp", macs[1]])
            # hostapd removes them after a while
            self.assertEqual(poll(), (True, 0))
            self.assertEqual(poll(0), (False, 1))
            # A single device that was turned off, all signed off, or not reported
            self.assertEqual(poll(200), (False, 1))
            self.assertEqual(poll(0, 0), (False, 2))
            self.assertEqual(poll(), (False, 0))
            self.assertEqual(poll(None, None), (False, 2))

    def test_forget_removes_dns_firewall_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            router = Router(cfg(), data_dir=tmp, run_dir=tmp)
            mac = "aa:00:00:00:00:01"
            router.store.update(mac, {"dns": "rewrite"}, router.cfg)
            router.firewall = unittest.mock.Mock()
            router.forget(mac)
            router.firewall.apply.assert_called_once_with(router.cfg, None, {}, [])

    def test_restore_applies_client_services(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = os.path.join(tmp, "run")
            os.makedirs(run_dir)
            router = Router(cfg(), data_dir=tmp, run_dir=run_dir)
            router.store.update("aa:00:00:00:00:01", {"blocked": True}, router.cfg)

            class FakeControl:
                def __init__(self):
                    self.denied = []
                    self.allowed = []

                def deny(self, mac):
                    self.denied.append(mac)

                def allow(self, mac):
                    self.allowed.append(mac)

            class FakeDnsmasq:
                def __init__(self):
                    self.signals = []

                def signal(self, sig):
                    self.signals.append(sig)

            class FakeFirewall:
                def __init__(self):
                    self.calls = []

                def apply(self, cfg, upstream, overrides, dns_macs):
                    self.calls.append((cfg, upstream, overrides, dns_macs))

            router.ctrl = FakeControl()
            router.dnsmasq = FakeDnsmasq()
            router.firewall = FakeFirewall()
            router.restore_clients({
                "aa:00:00:00:00:02": {"blocked": True, "internet": "allow"},
            })

            self.assertEqual(router.ctrl.allowed, ["aa:00:00:00:00:01"])
            self.assertEqual(router.ctrl.denied, ["aa:00:00:00:00:02"])
            self.assertEqual(router.dnsmasq.signals, [signal.SIGHUP])
            self.assertEqual(len(router.firewall.calls), 1)


class FakeRouter:
    def __init__(self):
        self.updates = []
        self.dns = {"dns_servers": [], "lan_dns_rewrites": []}

    def state(self):
        return {
            "clients": [],
            "counts": {"online": 0},
        }

    def settings_state(self):
        return {"settings": {"interface": "wlan0"}, "transaction": None,
                "ap_running": True, "error": None}

    def apply_settings(self, request):
        return {"settings": request["settings"], "transaction": {"id": "tx"},
                "ap_running": True, "error": None}

    def confirm_settings(self, transaction_id):
        if transaction_id != "tx":
            raise ValueError("invalid transaction")
        return {"settings": {"interface": "wlan0"}, "transaction": None,
                "ap_running": True, "error": None}

    def rollback_settings(self, transaction_id):
        return self.confirm_settings(transaction_id)

    def dns_state(self):
        return {
            "settings": self.dns,
            "iot": {"status": "working", "message": "ok", "rewrite_bypass_warning": False},
            "lan": {"status": "not_configured", "message": "none"},
        }

    def update_dns_settings(self, changes):
        if not changes or set(changes) - {"dns_servers", "lan_dns_rewrites"}:
            raise ValueError("invalid DNS settings")
        self.dns = {**self.dns, **changes}
        return self.dns_state()

    def diagnose_dns(self):
        return {
            "lan_listener": {"status": "working", "checks": []},
            "home_assistant_resolver": {"status": "error", "checks": []},
            "service": {"status": "reachable"},
        }

    def update_client(self, mac, changes):
        if "bad" in changes:
            raise ValueError("bad setting")
        self.updates.append((mac, changes))
        return list(changes)

    def kick(self, mac):
        return True

    def forget(self, mac):
        self.updates.append((mac, None))

    def create_backup(self, include_passphrase=False):
        return backup.create({}, dns_values(), {"ssid": "IoT", "passphrase": "secret123"},
                             include_passphrase)

    def restore_backup(self, data, areas, confirm_host_risk=False):
        if not confirm_host_risk:
            raise router_manager.HostConnectionConfirmationRequired("risk")
        self.updates.append((areas, data))
        return {"restored": areas}


class TestWeb(unittest.TestCase):
    def setUp(self):
        self.router = FakeRouter()
        self.access = {"admin": True, "verified": True}
        self.server = web.serve(self.router, "127.0.0.1", 0, allowed_clients=("127.0.0.1",),
                                check_access=lambda _headers: self.access)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as err:
            with err:
                return err.code, err.read()

    def test_pages_and_api(self):
        status, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"<title>Wi-Fi Router</title>", body)
        self.assertEqual(self.request("GET", "/app.js")[0], 200)
        self.assertEqual(self.request("GET", "/../config.py")[0], 404)
        status, body = self.request("GET", "/api/state")
        self.assertEqual(json.loads(body)["counts"], {"online": 0})
        status, body = self.request("GET", "/api/dns")
        self.assertEqual(json.loads(body)["settings"], self.router.dns)

    def test_countries_and_read_only_channel_inspection(self):
        status, body = self.request("GET", "/api/countries")
        self.assertEqual(status, 200)
        codes = json.loads(body)["countries"]
        self.assertEqual(set(codes), countries.COUNTRY_CODES)
        self.assertIn("DE", codes)
        self.assertNotIn("AN", codes)
        with unittest.mock.patch("web.netsetup.wifi_interfaces", return_value=["wlan0"]), \
                unittest.mock.patch("web.channel_scan.inspect_channels",
                                     return_value={"2.4": [1, 6], "5": [36]}) as inspect:
            status, body = self.request("GET", "/api/channels?interface=wlan0&country=DE")
            self.assertEqual((status, json.loads(body)["channels"]),
                             (200, {"2.4": [1, 6], "5": [36]}))
            inspect.assert_called_once_with("wlan0", "DE")
            self.assertEqual(self.request("GET", "/api/channels?interface=wlan0&country=ZZ")[0], 400)
            self.assertEqual(self.request("GET", "/api/channels?interface=wlan9&country=DE")[0], 404)

    def test_server_can_serve_ui_before_router_is_attached(self):
        self.server.router = None
        self.assertEqual(self.request("GET", "/")[0], 200)
        status, body = self.request("GET", "/api/state")
        self.assertEqual(status, 503)
        self.assertEqual(json.loads(body), {"error": "router configuration is not available"})
        self.server.startup_error = "invalid settings"
        status, body = self.request("GET", "/api/settings")
        self.assertEqual((status, json.loads(body)), (503, {"error": "invalid settings"}))
        web.set_router(self.server, self.router)
        self.assertEqual(self.request("GET", "/api/state")[0], 200)

    def test_adapter_list_is_available_before_router_start_and_refreshed_per_request(self):
        self.server.router = None
        with unittest.mock.patch("web.netsetup.wifi_adapter_statuses",
                                 side_effect=[{"interfaces": [], "error": None},
                                              {"interfaces": [{"name": "wlan2"}],
                                               "error": None}]) as inspect:
            first = json.loads(self.request("GET", "/api/adapters")[1])
            second = json.loads(self.request("GET", "/api/adapters")[1])
        self.assertEqual(first["interfaces"], [])
        self.assertEqual(second["interfaces"], [{"name": "wlan2"}])
        self.assertEqual(inspect.call_count, 2)

    def test_uplinks_are_listed_without_the_own_adapter(self):
        result = {"interfaces": [{"name": "end0", "address": "192.168.1.20"}], "automatic": "end0"}
        self.router.cfg = unittest.mock.Mock(interface="wlan0")
        with unittest.mock.patch("web.netsetup.uplinks", return_value=result) as uplinks:
            status, body = self.request("GET", "/api/uplinks")
        self.assertEqual((status, json.loads(body)), (200, result))
        uplinks.assert_called_once_with("wlan0")

    def test_router_settings_transaction_endpoints(self):
        status, body = self.request("GET", "/api/settings")
        self.assertEqual((status, json.loads(body)["settings"]), (200, {"interface": "wlan0"}))
        status, body = self.request("POST", "/api/settings/apply", {
            "settings": {"interface": "wlan1"}, "confirmed_start": True,
            "confirm_host_risk": False,
        })
        self.assertEqual((status, json.loads(body)["transaction"]["id"]), (200, "tx"))
        self.assertEqual(self.request("POST", "/api/settings/confirm",
                                      {"transaction_id": "tx"})[0], 200)
        self.assertEqual(self.request("POST", "/api/settings/rollback",
                                      {"transaction_id": "tx"})[0], 200)

    def test_web_interface_translations(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "source", "static", "app.js")) as f:
            app = f.read()
        with open(os.path.join(os.path.dirname(__file__), "..", "source", "static", "index.html")) as f:
            page = f.read()
        self.assertIn('en: {', app)
        self.assertIn('de: {', app)
        self.assertIn('data-i18n="editDevice"', page)
        self.assertNotIn('id="language"', page)
        self.assertIn('data-i18n="general"', page)
        self.assertIn('data-i18n="network"', page)
        self.assertIn('data-i18n="connection"', page)
        self.assertIn('id="disconnect-device"', page)
        self.assertIn('data-i18n="internet">Internet</th>', page)
        self.assertIn('dnsRewriteRules', app)
        self.assertIn('c.dns === "rewrite" && c.dns_rules?.length', app)
        self.assertIn('class: "internet-status"', app)
        self.assertIn('class: "internet-cell"', app)
        self.assertIn('class: `tag ${internetState.className}`', app)
        self.assertNotIn('class: "internet-label"', app)
        self.assertEqual(re.findall('data-page="(.*?)"', page),
                         ["devices", "wifi", "network", "system"])
        for name in ("devices", "wifi", "network", "system"):
            self.assertIn(f'id="{name}-page"', page)
        self.assertIn('id="open-backup"', page)
        self.assertIn('id="open-restore"', page)
        self.assertIn('id="site-measure"', page)
        self.assertIn('id="diagnostic-direct"', page)
        self.assertIn('id="diagnostic-ha"', page)
        self.assertIn('id="diagnostic-service"', page)
        self.assertIn('DNS-Rewrite für dieses Gerät aktivieren', app)
        self.assertIn('deviceRewriteBridgeWarning', app)
        self.assertIn('id="refresh-adapters"', page)
        self.assertIn('id="adapter-status"', page)
        # The setup assistant has some of the settings, the pages have each once
        start, end = page.index('<dialog id="wizard"'), page.index('<dialog id="edit"')
        wizard, pages = page[start:end], page[:start] + page[end:]
        self.assertLessEqual(set(re.findall(r'name="(.*?)"', wizard)),
                             set(router_settings.SETTINGS_KEYS))
        for key in router_settings.SETTINGS_KEYS:
            self.assertEqual(pages.count(f'name="{key}"'), 1 + (key == "passphrase"), key)

    def test_the_page_only_uses_existing_addresses(self):
        source = os.path.join(os.path.dirname(__file__), "..", "source")
        with open(os.path.join(source, "static", "app.js")) as f:
            used = set(re.findall(r'["`](api/[a-z/]+[a-z])', f.read()))
        with open(os.path.join(source, "web.py")) as f:
            server = f.read()
        self.assertIn("api/backup", used)
        for path in used:
            self.assertIn(f"/{path}", server)

    def test_client_actions(self):
        mac = "aa:00:00:00:00:01"
        status, body = self.request("POST", f"/api/clients/{mac}", {"name": "Lamp"})
        self.assertEqual((status, json.loads(body)), (200, {"changed": ["name"]}))
        self.assertEqual(self.request("POST", f"/api/clients/{mac}", {"bad": 1})[0], 400)
        self.assertEqual(self.request("POST", f"/api/clients/{mac}", ["list"])[0], 400)
        self.assertEqual(self.request("POST", f"/api/clients/{mac}/kick")[0], 200)
        self.assertEqual(self.request("DELETE", f"/api/clients/{mac}")[0], 200)
        self.assertEqual(self.request("POST", "/api/clients/nope")[0], 404)

    def test_client_dns_settings(self):
        mac = "aa:00:00:00:00:01"
        changes = {"dns": "rewrite", "dns_rules": [
            {"domain": "api.example.com", "ip": "192.168.50.10"},
        ]}
        status, body = self.request("POST", f"/api/clients/{mac}", changes)
        self.assertEqual((status, json.loads(body)), (200, {"changed": ["dns", "dns_rules"]}))
        self.assertEqual(self.router.updates[-1], (mac, changes))

    def test_global_dns_settings_and_three_diagnostics(self):
        settings = {
            "dns_servers": ["1.1.1.1"],
            "lan_dns_rewrites": [{"domain": "api.example.com", "ip": "192.168.2.48"}],
        }
        status, body = self.request("POST", "/api/dns/settings", settings)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["settings"], settings)
        status, body = self.request("POST", "/api/dns/settings", {"unexpected": []})
        self.assertEqual(status, 400)
        status, body = self.request("POST", "/api/dns/diagnose", {})
        self.assertEqual(status, 200)
        self.assertEqual(set(json.loads(body)), {
            "lan_listener", "home_assistant_resolver", "service",
        })

    def test_backup_endpoints(self):
        status, body = self.request("GET", "/api/backup")
        saved = json.loads(body)
        self.assertEqual((status, saved["router"]), (200, {"ssid": "IoT"}))
        body = self.request("GET", "/api/backup?passphrase=1")[1]
        self.assertEqual(json.loads(body)["router"]["passphrase"], "secret123")
        status, body = self.request("POST", "/api/backup/inspect", saved)
        self.assertEqual((status, set(json.loads(body)["areas"])), (200, set(backup.AREAS)))
        self.assertEqual(self.request("POST", "/api/backup/inspect", {"version": 9})[0], 400)
        request = {"backup": saved, "areas": ["dns"], "confirm_host_risk": False}
        status, body = self.request("POST", "/api/backup/restore", request)
        self.assertEqual((status, json.loads(body)["confirmation_required"]),
                         (409, "host_connection_risk"))
        self.assertEqual(self.request("POST", "/api/backup/restore",
                                      {**request, "confirm_host_risk": True})[0], 200)
        self.assertEqual(self.router.updates[-1], (["dns"], saved))
        self.assertEqual(self.request("POST", "/api/backup/restore", {"backup": saved})[0], 400)
        # Many devices don't fit in the usual limit
        saved["devices"] = {f"aa:00:00:00:{i // 256:02x}:{i % 256:02x}": {"name": "x" * 60}
                            for i in range(1500)}
        status, body = self.request("POST", "/api/backup/inspect", saved)
        self.assertEqual(json.loads(body)["areas"]["devices"], {"count": 1500})

    def test_static_files_are_cacheable_and_api_answers_are_not(self):
        def get(path, **headers):
            request = urllib.request.Request(self.base + path, headers=headers)
            try:
                with urllib.request.urlopen(request) as response:
                    return response.status, response.headers, response.read()
            except urllib.error.HTTPError as err:
                with err:
                    return err.code, err.headers, err.read()
        status, headers, page = get("/")
        self.assertEqual((status, headers["Cache-Control"]), (200, "no-cache"))
        self.assertEqual(get("/", **{"If-None-Match": headers["ETag"]})[::2], (304, b""))
        self.assertEqual(get("/", **{"If-None-Match": f'"x", W/{headers["ETag"]}'})[0], 304)
        self.assertEqual(get("/", **{"If-None-Match": '"old"'})[0], 200)
        for name in ("app.js", "style.css"):
            address = page.decode().split(f'"{name}?v=')[1].split('"')[0]
            status, headers, _ = get(f"/{name}?v={address}")
            self.assertEqual(status, 200)
            self.assertIn("immutable", headers["Cache-Control"])
            for path in (f"/{name}", f"/{name}?v=other"):
                self.assertEqual(get(path)[1]["Cache-Control"], "no-cache")
        for path in ("/api/state", "/api/access", "/api/settings", "/missing"):
            headers = get(path)[1]
            self.assertEqual((headers["Cache-Control"], headers["ETag"]), ("no-store", None))

    def test_other_users_only_see_the_devices(self):
        self.access = {"admin": False, "verified": True}
        self.router.state = lambda: {
            "ap": {"ssid": "IoT", "running": True, "interface": "wlan0", "address": "x"},
            "counts": {"online": 1}, "now": 1,
            "clients": [{"mac": "aa:00:00:00:00:01", "name": "Lamp", "dns": "rewrite",
                         "dns_rules": [{"domain": "a.example", "ip": "1.2.3.4"}]}]}
        status, body = self.request("GET", "/api/state")
        self.assertEqual((status, json.loads(body)), (200, {
            "ap": {"ssid": "IoT", "running": True}, "counts": {"online": 1}, "now": 1,
            "clients": [{"mac": "aa:00:00:00:00:01", "name": "Lamp"}]}))
        self.assertEqual(json.loads(self.request("GET", "/api/access")[1]), self.access)
        self.assertEqual(self.request("GET", "/app.js")[0], 200)
        mac = "aa:00:00:00:00:01"
        for method, path in (
                ("GET", "/api/settings"), ("GET", "/api/settings/"), ("GET", "/api/dns"),
                ("GET", "/api/backup"), ("GET", "/api/backup?passphrase=1"),
                ("GET", "/api/adapters"), ("GET", "/api/channels"), ("GET", "/api/countries"),
                ("GET", "/api/uplinks"),
                ("POST", "/api/settings/apply"), ("POST", "/api/settings/confirm"),
                ("POST", "/api/dns/settings"), ("POST", "/api/dns/diagnose"),
                ("POST", "/api/backup/inspect"), ("POST", "/api/backup/restore"),
                ("POST", f"/api/clients/{mac}"),
                ("POST", f"/api/clients/{mac}/kick"), ("DELETE", f"/api/clients/{mac}")):
            with self.subTest(method=method, path=path):
                self.assertEqual(self.request(method, path, {} if method == "POST" else None)[0],
                                 403)
        self.assertEqual(self.router.updates, [])

    def test_firewall_failure_is_reported(self):
        self.router.update_client = unittest.mock.Mock(
            side_effect=firewall.FirewallError("firewall: failed"))
        self.assertEqual(self.request("POST", "/api/clients/aa:00:00:00:00:01", {})[0], 503)

    def test_only_ingress(self):
        self.server.RequestHandlerClass.allowed_clients = ("172.30.32.2",)
        # Closed without an answer, and before it takes a thread
        with unittest.mock.patch.object(self.server, "process_request") as process, \
                self.assertRaises((OSError, http.client.HTTPException)):
            self.request("GET", "/api/state")
        process.assert_not_called()

    def test_idle_connections_are_closed(self):
        self.server.RequestHandlerClass.timeout = 0.2
        with socket.create_connection(self.server.server_address, timeout=3) as client:
            self.assertEqual(client.recv(10), b"")

    def test_invalid_content_length(self):
        with socket.create_connection(self.server.server_address, timeout=3) as client:
            client.sendall(b"POST /api/backup/inspect HTTP/1.0\r\nContent-Length: -1\r\n\r\n")
            self.assertIn(b" 400 ", client.recv(4096))


class TestIngressAccess(unittest.TestCase):
    @staticmethod
    def headers(*values, name="X-Remote-User-Groups"):
        message = Message()
        for value in values:
            message[name] = value
        return message

    @staticmethod
    def supervisor(version):
        return access.IngressAccess(lambda _path: {"data": {"supervisor": version}})

    def test_administrators_are_recognized_by_their_group(self):
        check = self.supervisor("2026.11.0")
        for values, admin in ((("system-admin",), True), (("system-users, system-admin",), True),
                              (("system-users",), False), (("not-system-admin",), False),
                              ((), False),
                              # A second header didn't come from the Supervisor
                              (("system-users", "system-admin"), False),
                              (("system-admin", "system-users"), False)):
            with self.subTest(values=values):
                self.assertEqual(check(self.headers(*values)), {"admin": admin, "verified": True})

    def test_nobody_is_administrator_with_an_old_or_unknown_supervisor(self):
        for version in ("2026.10.9", "2025.12.1", "dev", "", None):
            with self.subTest(version=version), self.assertLogs("access", "WARNING"):
                self.assertEqual(self.supervisor(version)(self.headers("system-admin")),
                                 {"admin": False, "verified": False})

    def test_supervisor_failure_is_retried_later(self):
        now = [0.0]
        get = unittest.mock.Mock(side_effect=[OSError("down"),
                                              {"data": {"supervisor": "2026.12.0"}}])
        check = access.IngressAccess(get, clock=lambda: now[0])
        with self.assertLogs("access", "WARNING"):
            self.assertFalse(check(self.headers("system-admin"))["admin"])
        self.assertFalse(check(self.headers("system-admin"))["admin"])
        self.assertEqual(get.call_count, 1)
        now[0] = access.RETRY_SECONDS
        self.assertTrue(check(self.headers("system-admin"))["admin"])
        self.assertTrue(check(self.headers("system-admin"))["admin"])
        self.assertEqual(get.call_count, 2)


class TestSupervisorApi(unittest.TestCase):
    def test_socket_without_token(self):
        import http.server
        import socketserver
        import threading
        seen = {}

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                seen["path"], seen["auth"] = self.path, self.headers.get("Authorization")
                body = json.dumps({"data": {"host": "core-mosquitto", "port": 1883}}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        class Server(socketserver.UnixStreamServer):
            def get_request(self):
                request, _ = super().get_request()
                return request, ("supervisor", 0)

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "supervisor.sock")
            server = Server(path, Handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                env = {"SUPERVISOR_SOCKET": path, "SUPERVISOR_TOKEN": "secret"}
                with unittest.mock.patch.dict(os.environ, env):
                    broker = mqtt_ha.supervisor_mqtt()
            finally:
                server.shutdown()
                server.server_close()
        self.assertEqual(broker["host"], "core-mosquitto")
        # The socket identifies the app: no token, and no TCP
        self.assertEqual(seen, {"path": "/services/mqtt", "auth": None})

    def test_no_api(self):
        with unittest.mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(mqtt_ha.supervisor_mqtt())


if __name__ == "__main__":
    unittest.main()
