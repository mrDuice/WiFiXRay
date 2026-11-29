import ipaddress
import unittest

from wifixray import analysis, discovery, health, latency
from wifixray.platforms import linux, macos, windows

NETSH_IF = """
There is 1 interface on the system:

    Name                   : Wi-Fi
    Description            : Intel(R) Wi-Fi 6 AX201 160MHz
    State                  : connected
    SSID                   : HomeNet
    BSSID                  : 50:c7:bf:10:20:31
    Network type           : Infrastructure
    Radio type             : 802.11ac
    Authentication         : WPA2-Personal
    Cipher                 : CCMP
    Band                   : 5 GHz
    Channel                : 36
    Receive rate (Mbps)    : 585
    Transmit rate (Mbps)   : 433
    Signal                 : 82%
    Profile                : HomeNet
"""
NETSH_NETS = """
SSID 1 : HomeNet
    Network type            : Infrastructure
    Authentication          : WPA2-Personal
    Encryption              : CCMP
    BSSID 1                 : 50:c7:bf:10:20:31
         Signal             : 82%
         Radio type         : 802.11ac
         Band               : 5 GHz
         Channel            : 36
         Bss Load:
            Connected Stations:         3
            Channel Utilization:        78 (30 %)
    BSSID 2                 : 50:c7:bf:10:20:30
         Signal             : 90%
         Radio type         : 802.11n
         Band               : 2.4 GHz
         Channel            : 6

SSID 2 : <script>alert(1)</script>
    Network type            : Infrastructure
    Authentication          : Open
    Encryption              : None
    BSSID 1                 : a4:00:00:00:00:01
         Signal             : 60%
         Radio type         : 802.11n
         Channel            : 6
"""
ROUTE = """
IPv4 Route Table
===========================================================================
Active Routes:
Network Destination        Netmask          Gateway       Interface  Metric
          0.0.0.0          0.0.0.0      192.168.1.1    192.168.1.50     45
          0.0.0.0          0.0.0.0       10.0.0.1       10.0.0.9        5
        127.0.0.0        255.0.0.0         On-link         127.0.0.1    331
      192.168.1.0    255.255.255.0         On-link     192.168.1.50    301
     192.168.1.50  255.255.255.255         On-link     192.168.1.50    301
    192.168.1.255  255.255.255.255         On-link     192.168.1.50    301
"""
NMCLI = (r"*:50\:C7\:BF\:10\:20\:31:HomeNet:36:5180 MHz:82:WPA2" "\n"
         r" :A4\:00\:00\:00\:00\:01:Neighbour:6:2437 MHz:60:WPA2 WPA3" "\n"
         r" :A4\:00\:00\:00\:00\:02::1:2412 MHz:40:--" "\n")
IW = """Connected to 50:c7:bf:10:20:31 (on wlan0)
\tSSID: HomeNet
\tfreq: 5180
\tsignal: -52 dBm
\trx bitrate: 866.7 MBit/s VHT-MCS 9 80MHz short GI VHT-NSS 2
\ttx bitrate: 780.0 MBit/s VHT-MCS 8 80MHz short GI VHT-NSS 2
"""


class Windows(unittest.TestCase):
    def test_interfaces(self):
        l = windows.parse_interfaces(NETSH_IF)
        self.assertEqual((l["ssid"], l["band"], l["channel"], l["signal"], l["rate"]), ("HomeNet", "5g", 36, -59, 433))
        self.assertEqual(l["bssid"], "50:C7:BF:10:20:31")

    def test_disconnected(self):
        self.assertIsNone(windows.parse_interfaces("    State : disconnected\n    SSID : \n"))

    def test_networks(self):
        n = windows.parse_networks(NETSH_NETS)
        self.assertEqual(len(n), 3)
        self.assertEqual(n[0]["busy"], 30)
        self.assertEqual((n[1]["band"], n[1]["channel"]), ("2g", 6))
        self.assertEqual(n[2]["band"], "2g")            # no Band line: guessed from the channel
        self.assertEqual(n[2]["security"], "Open")

    def test_route(self):
        gw, mask = windows.parse_route_print(ROUTE, "192.168.1.50")
        self.assertEqual((gw, mask), ("192.168.1.1", "255.255.255.0"))


class Linux(unittest.TestCase):
    def test_iw(self):
        l = linux.parse_iw_link(IW, "wlan0")
        self.assertEqual((l["band"], l["channel"], l["width"], l["signal"], l["rate"], l["phy"]), ("5g", 36, 80, -52, 780, "802.11ac"))
        self.assertIsNone(linux.parse_iw_link("Not connected.\n"))

    def test_nmcli(self):
        n = linux.parse_nmcli(NMCLI)
        self.assertEqual(len(n), 3)
        self.assertEqual(n[0]["bssid"], "50:C7:BF:10:20:31")
        self.assertEqual((n[1]["band"], n[1]["channel"]), ("2g", 6))
        self.assertEqual(n[2]["security"], "Open")


class Mac(unittest.TestCase):
    def test_profiler(self):
        import json
        data = {"SPAirPortDataType": [{"spairport_airport_interfaces": [{"_name": "en0",
                "spairport_current_network_information": {"_name": "<redacted>", "spairport_network_channel": "36 (5GHz, 80MHz)",
                    "spairport_signal_noise": "-60 dBm / -92 dBm", "spairport_network_rate": 600, "spairport_security_mode": "spairport_security_mode_wpa2_personal"},
                "spairport_airport_other_local_wireless_networks": [{"_name": "<redacted>", "spairport_network_channel": "6 (2GHz, 20MHz)", "spairport_signal_noise": "-70 dBm / -92 dBm"}]}]}]}
        l, n, _ = macos.parse_profiler(json.dumps(data))
        self.assertEqual((l["band"], l["channel"], l["width"], l["signal"], l["noise"], l["ssid"]), ("5g", 36, 80, -60, -92, None))
        self.assertEqual(len(n), 1)


class Analysis(unittest.TestCase):
    def test_overlap(self):
        self.assertTrue(analysis.overlaps("2g", 1, 20, 3, 20))
        self.assertFalse(analysis.overlaps("2g", 1, 20, 6, 20))
        self.assertTrue(analysis.overlaps("5g", 36, 80, 48, 20))
        self.assertFalse(analysis.overlaps("5g", 36, 80, 149, 80))

    def test_channels(self):
        link = {"ssid": "Me", "bssid": "AA:AA:AA:AA:AA:01", "band": "2g", "channel": 6, "width": 20, "signal": -50}
        nets = [dict(ssid="Me", bssid="AA:AA:AA:AA:AA:01", band="2g", channel=6, width=20, signal=-50),
                dict(ssid="Me", bssid="AA:AA:AA:AA:AA:02", band="5g", channel=36, width=80, signal=-55),
                dict(ssid="N1", bssid="BB:00:00:00:00:01", band="2g", channel=6, width=20, signal=-60),
                dict(ssid="N2", bssid="BB:00:00:00:00:02", band="2g", channel=7, width=20, signal=-65),
                dict(ssid="N3", bssid="BB:00:00:00:00:03", band="2g", channel=11, width=20, signal=-85)]
        r = analysis.analyze_channels(link, nets)
        self.assertEqual((r["overlap"], r["total"], r["loud"], r["level"]), (2, 3, 2, "high"))
        self.assertTrue(r["best"]["change"])
        self.assertEqual(r["best"]["channel"], 1)      # ch 11 still touches the ch 7 neighbour; ch 1 touches nobody
        mine = [n for n in r["neighbors"] if n["mine"]]
        self.assertEqual(len(mine), 2)           # own AP + own 5 GHz radio


class Latency(unittest.TestCase):
    def test_windows_ping_english_and_localised(self):
        en = "Reply from 1.1.1.1: bytes=32 time=12ms TTL=57\nReply from 1.1.1.1: bytes=32 time<1ms TTL=57\nRequest timed out.\n"
        r = latency.parse_ping(en, 3)
        self.assertEqual((r["received"], r["loss"]), (2, 33.3))
        de = "Antwort von 1.1.1.1: Bytes=32 Zeit=14ms TTL=57\nAntwort von 1.1.1.1: Bytes=32 Zeit=16ms TTL=57\n"
        self.assertEqual(latency.parse_ping(de, 2)["avg"], 15.0)

    def test_linux_ping(self):
        r = latency.parse_ping("64 bytes from 1.1.1.1: icmp_seq=1 ttl=57 time=11.2 ms\n64 bytes from x: icmp_seq=2 ttl=57 time=12.8 ms\n", 2)
        self.assertEqual((r["avg"], r["jitter"], r["loss"]), (12.0, 1.6, 0.0))


class Discovery(unittest.TestCase):
    def test_arp_filters(self):
        net = ipaddress.ip_network("192.168.1.0/24")
        win = "  192.168.1.1  aa-bb-cc-dd-ee-ff  dynamic\n  192.168.1.255  ff-ff-ff-ff-ff-ff  static\n  224.0.0.22  01-00-5e-00-00-16  static\n  10.0.0.5 aa-bb-cc-dd-ee-01 dynamic\n"
        self.assertEqual(list(discovery.parse_arp(win, net)), ["192.168.1.1"])


class NetBios(unittest.TestCase):
    def test_host_name_not_group_name(self):
        host = b"OFFICE-PC".ljust(15) + b"\x00" + (0x0400).to_bytes(2, "big")
        group = b"WORKGROUP".ljust(15) + b"\x00" + (0x8400).to_bytes(2, "big")
        pkt = (b"\x80\x01\x84\x00" + b"\0" * 8 + b"\x20" + b"CK" + b"A" * 30 + b"\x00" + b"\x00\x21\x00\x01" + b"\0" * 6)[:56]
        self.assertEqual(discovery.parse_nbstat(pkt + bytes([2]) + group + host), "OFFICE-PC")
        self.assertIsNone(discovery.parse_nbstat(b"short"))


class Health(unittest.TestCase):
    def data(self, **kw):
        link = {"ssid": "x", "band": "5g", "channel": 36, "width": 80, "signal": -55, "security": "WPA2-Personal"}
        d = {"wifi": {"link": link}, "channels": {"level": "none", "band": "5g", "channel": 36, "overlap": 0, "total": 0, "loud": 0,
                                                      "strongest": None, "own_busy": None, "best": None, "neighbors": [], "map": [], "width": 80},
             "speed": {"down": 200, "up": 50, "idle": 15, "loaded": 25, "gap": 10},
             "latency": {"gateway": {"avg": 2, "jitter": 1, "loss": 0.0}, "internet": {"avg": 15, "jitter": 2, "loss": 0.0}}}
        d.update(kw)
        return d

    def test_great_network(self):
        s, _ = health.score(self.data())
        self.assertGreaterEqual(s, 95)

    def test_partial_score(self):
        d = self.data()
        for k in ("speed", "latency"):
            d.pop(k)
        s, c = health.score(d)
        self.assertEqual(set(c), {"signal", "channel", "security"})
        self.assertGreaterEqual(s, 90)

    def test_nothing_run(self):
        self.assertEqual(health.score({})[0], None)
        self.assertEqual(health.build({})["score"], None)

    def test_open_network_is_capped(self):
        d = self.data()
        d["wifi"]["link"]["security"] = "Open"
        s, _ = health.score(d)
        self.assertLessEqual(s, 59)
        self.assertEqual(health.advise(d)[0]["sev"], "high")

    def test_bad_conditions_flagged(self):
        d = self.data()
        d["wifi"]["link"]["signal"] = -78
        d["latency"]["gateway"]["loss"] = 6.0
        d["speed"].update(down=4, gap=250, loaded=265)
        v = health.build(d)
        titles = " | ".join(a["title"] for a in v["advice"])
        self.assertIn("very weak", titles)
        self.assertIn("dropping data", titles)
        self.assertIn("Lag rises", titles)
        self.assertLess(v["score"], 60)

    def test_isp_vs_wifi_blame(self):
        d = self.data()
        d["latency"]["internet"]["loss"] = 8.0          # router fine, internet lossy => provider problem
        adv = health.advise(d)
        self.assertTrue(any("internet connection is dropping" in a["title"] for a in adv))

    def test_plan_speed(self):
        d = self.data()
        d["speed"].update(down=30)
        self.assertTrue(any("of your plan" in a["title"] for a in health.advise(d, plan=100)))

    def test_not_on_wifi_gives_no_score(self):
        v = health.build({"wifi": {"link": None, "connected": False}})
        self.assertIsNone(v["score"])
        self.assertIn("not connected", v["headline"])

    def test_total_outage_message(self):
        lost = {"sent": 5, "received": 0, "loss": 100.0, "avg": None, "jitter": None}
        adv = health.advise({"latency": {"gateway": None, "internet": lost}})
        self.assertEqual(adv[0]["title"], "No connection to the internet")

    def test_failed_speed_does_not_crash(self):
        d = self.data(speed={"error": "Could not reach"})
        v = health.build(d)
        self.assertEqual(v["cards"]["speed"]["value"], "Failed")


if __name__ == "__main__":
    unittest.main()
