"""Made-up sample data so the UI can be previewed without scanning anything (--demo)."""
import time

from .core import Session

LINK = {"ssid": "HomeNet", "bssid": "50:C7:BF:10:20:31", "iface": "Wi-Fi", "band": "5g", "channel": 36, "width": 80,
        "width_guess": True, "signal": -68, "noise": None, "rate": 433, "phy": "802.11ac", "security": "WPA2-Personal"}


def _ap(ssid, bssid, band, ch, w, sig, sec="WPA2-Personal", busy=None):
    return {"ssid": ssid, "bssid": bssid, "band": band, "channel": ch, "width": w, "signal": sig, "phy": "802.11n",
            "security": sec, "busy": busy}


NETS = [
    _ap("HomeNet", "50:C7:BF:10:20:31", "5g", 36, 80, -68, busy=22),
    _ap("HomeNet", "50:C7:BF:10:20:30", "2g", 6, 20, -52, busy=41),
    _ap("JioFiber-4G7k", "A4:00:00:00:00:01", "2g", 6, 20, -64), _ap("Flat-302", "A4:00:00:00:00:02", "2g", 6, 20, -71),
    _ap("Excitel_Home", "A4:00:00:00:00:03", "2g", 1, 20, -74), _ap("ACT-ai_1029", "A4:00:00:00:00:04", "2g", 11, 20, -79),
    _ap("Airtel_7731", "A4:00:00:00:00:05", "5g", 44, 80, -78), _ap("Tenda_55A0", "A4:00:00:00:00:06", "5g", 149, 80, -84),
    _ap("DIRECT-HP-Print", "A4:00:00:00:00:07", "2g", 6, 20, -83, "WPA2-Personal"),
]


def _dev(ip, name, vendor, mac, **kw):
    return {"ip": ip, "mac": mac, "name": name, "vendor": vendor, "random_mac": kw.get("rnd", False),
            "gateway": kw.get("gw", False), "me": kw.get("me", False)}


DEVICES = [
    _dev("192.168.1.1", None, "TP-Link", "50:C7:BF:10:20:30", gw=True),
    _dev("192.168.1.12", "DESKTOP-DEV", None, None, me=True),
    _dev("192.168.1.21", "Galaxy-S23", None, "A2:11:22:33:44:21", rnd=True),
    _dev("192.168.1.23", "iPhone", None, "6E:11:22:33:44:23", rnd=True),
    _dev("192.168.1.30", "LivingRoom-TV", "LG Electronics", "10:20:30:40:50:60"),
    _dev("192.168.1.41", "HP-LaserJet", "HP", "3C:22:FB:00:11:22"),
    _dev("192.168.1.52", None, "Espressif", "24:6F:28:AA:BB:CC"),
]


class DemoSession(Session):
    """Same flow and timing shape as the real thing, but with canned results."""

    def _pause(self, s=0.5):
        time.sleep(s)

    def _do_wifi(self, i, n):
        from . import analysis
        self._pause()
        with self.lock:
            self.data["ip"] = {"ip": "192.168.1.12", "mask": "255.255.255.0", "gateway": "192.168.1.1", "iface": "Wi-Fi"}
            self.data["channels"] = analysis.analyze_channels(LINK, NETS)
        self._store("wifi", {"link": LINK, "networks": NETS, "connected": True},
                    ["Windows does not report channel width, so it is assumed from the Wi-Fi standard.", "Demo data: nothing was scanned."])

    def _do_devices(self, i, n):
        self._pause()
        self._store("devices", {"devices": DEVICES, "subnet": "192.168.1.0/24"},
                    ["Sleeping phones and devices that ignore network probes may not appear, so the count can be low."])

    def _do_latency(self, i, n):
        self._pause()
        self._store("latency", {"gateway": {"sent": 12, "received": 12, "loss": 0.0, "min": 2.0, "avg": 3.4, "max": 9.0, "jitter": 1.6},
                                "internet": {"sent": 12, "received": 12, "loss": 0.0, "min": 14.0, "avg": 18.2, "max": 31.0, "jitter": 3.1}})

    def _do_speed(self, i, n):
        base, span = 100 * i / n, 100 / n
        for k in range(1, 6):
            self._set(step="Testing download speed" if k < 4 else "Testing upload speed", pct=round(base + span * k / 6), live=60 + k * 7.5)
            self._pause(0.25)
        self._store("speed", {"down": 31.4, "up": 8.2, "idle": 17, "loaded": 52, "gap": 35, "mb_used": 55, "server": "speed.cloudflare.com"},
                    ["Speed is measured with an HTTPS test against speed.cloudflare.com and uses roughly 55 MB of data."])
