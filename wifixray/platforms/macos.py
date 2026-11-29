"""macOS backend: system_profiler (Wi-Fi) + route/ifconfig (addresses).

macOS hides network names (SSIDs) from command-line tools unless Location access is granted,
so nearby networks may be anonymous. Own-network detection then falls back to signal strength.
"""
import json
import re

from ..util import norm_mac, run
from . import guess_ip

_SEC = [("wpa3_transition", "WPA2/WPA3"), ("wpa3", "WPA3"), ("wpa2_personal_mixed", "WPA/WPA2"),
        ("wpa2_enterprise", "WPA2-Enterprise"), ("wpa2", "WPA2-Personal"), ("wpa", "WPA"),
        ("wep", "WEP"), ("owe", "Open (encrypted)"), ("none", "Open")]


def _sec(s):
    s = (s or "").replace("spairport_security_mode_", "").lower()
    for k, v in _SEC:
        if k in s:
            return v
    return s or None


def _chan(s):
    s = str(s or "")
    m = re.match(r"\s*(\d+)", s)
    if not m:
        return None
    ch = int(m.group(1))
    b = re.search(r"(\d)\s*GHz", s)
    w = re.search(r"(\d+)\s*MHz", s)
    band = {"2": "2g", "5": "5g", "6": "6g"}.get(b.group(1)) if b else ("2g" if ch <= 14 else "5g")
    return ch, band, int(w.group(1)) if w else 20


def _sig(s):
    v = [int(x) for x in re.findall(r"-\d+", str(s or ""))]
    return (v[0] if v else None), (v[1] if len(v) > 1 else None)


def _name(n):
    return None if (not n or "redacted" in n.lower()) else n


def parse_profiler(text):
    try:
        data = json.loads(text)
    except ValueError:
        return None, [], ["Could not read Wi-Fi details from system_profiler."]
    for item in data.get("SPAirPortDataType", []):
        for itf in item.get("spairport_airport_interfaces", []):
            cur = itf.get("spairport_current_network_information")
            c = _chan(cur.get("spairport_network_channel")) if cur else None
            if not c:
                continue
            sig, noise = _sig(cur.get("spairport_signal_noise"))
            link = {"ssid": _name(cur.get("_name")), "bssid": None, "iface": itf.get("_name"), "band": c[1],
                    "channel": c[0], "width": c[2], "signal": sig, "noise": noise,
                    "rate": cur.get("spairport_network_rate"), "phy": cur.get("spairport_network_phymode"),
                    "security": _sec(cur.get("spairport_security_mode"))}
            nets = []
            for o in itf.get("spairport_airport_other_local_wireless_networks", []):
                oc, (os_, _) = _chan(o.get("spairport_network_channel")), _sig(o.get("spairport_signal_noise"))
                if oc and os_ is not None:
                    nets.append({"ssid": _name(o.get("_name")), "bssid": None, "band": oc[1], "channel": oc[0],
                                 "width": oc[2], "signal": os_, "phy": o.get("spairport_network_phymode"),
                                 "security": _sec(o.get("spairport_security_mode")), "busy": None})
            return link, nets, []
    return None, [], ["This computer is not connected to Wi-Fi."]


def wifi():
    link, nets, notes = parse_profiler(run(["system_profiler", "SPAirPortDataType", "-json"], 60))
    if nets and not any(n.get("ssid") for n in nets):
        notes.append("macOS hides Wi-Fi network names from command-line tools, so nearby networks are "
                     "shown by channel and signal only.")
    return {"link": link, "networks": nets, "notes": notes, "connected": link is not None}


def ipconfig():
    out = run(["route", "-n", "get", "default"])
    gw = re.search(r"gateway:\s*(\S+)", out)
    itf = re.search(r"interface:\s*(\S+)", out)
    iface = itf.group(1) if itf else "en0"
    ip = run(["ipconfig", "getifaddr", iface]).strip() or guess_ip()
    m = re.search(r"netmask\s+0x([0-9a-fA-F]{8})", run(["ifconfig", iface]))
    mask = ".".join(str(int(m.group(1)[i:i + 2], 16)) for i in (0, 2, 4, 6)) if m else "255.255.255.0"
    return {"ip": ip, "mask": mask, "gateway": gw.group(1) if gw else None, "iface": iface}
