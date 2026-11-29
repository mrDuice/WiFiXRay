"""Linux backend: `iw` (link details) + `nmcli` (nearby networks). No root needed."""
import glob
import ipaddress
import os
import re
import shutil

from ..util import freq_to_band_channel, norm_mac, pct_to_dbm, run
from . import guess_ip, width_guess

_SPLIT = re.compile(r"(?<!\\):")


def wifi_iface():
    for p in glob.glob("/sys/class/net/*/wireless"):
        return p.split("/")[4]
    return None


def parse_iw_link(text, iface=None):
    if not text.strip() or "Not connected" in text:
        return None
    ssid = re.search(r"^\s*SSID:\s*(.*)$", text, re.M)
    bssid = re.search(r"Connected to\s+(\S+)", text)
    freq = re.search(r"freq:\s*(\d+)", text)
    sig = re.search(r"signal:\s*(-?\d+)", text)
    if not (freq and sig):
        return None
    band, ch = freq_to_band_channel(int(freq.group(1)))
    tx = re.search(r"tx bitrate:\s*([\d.]+)\s*MBit/s([^\n]*)", text)
    rx = re.search(r"rx bitrate:\s*([\d.]+)\s*MBit/s([^\n]*)", text)
    detail = (tx or rx).group(2) if (tx or rx) else ""
    w = re.search(r"(\d+)MHz", detail)
    phy = "802.11be" if "EHT" in detail else "802.11ax" if "HE-" in detail else \
          "802.11ac" if "VHT" in detail else "802.11n" if "MCS" in detail else None
    rates = [float(m.group(1)) for m in (tx, rx) if m]
    return {"ssid": ssid.group(1).strip() if ssid else None, "bssid": norm_mac(bssid.group(1)) if bssid else None,
            "iface": iface, "band": band, "channel": ch, "width": int(w.group(1)) if w else width_guess(band, phy),
            "width_guess": not w, "signal": int(sig.group(1)), "noise": None,
            "rate": round(min(rates)) if rates else None, "phy": phy, "security": None}


def parse_nmcli(text):
    """Terse `nmcli -t -f IN-USE,BSSID,SSID,CHAN,FREQ,SIGNAL,SECURITY dev wifi list` output."""
    nets = []
    for line in text.splitlines():
        p = [x.replace("\\:", ":") for x in _SPLIT.split(line)]
        if len(p) < 7:
            continue
        inuse, bssid, ssid, chan, freq, sig, sec = p[:7]
        f = re.search(r"\d+", freq or "")
        band, ch = freq_to_band_channel(int(f.group())) if f else (None, None)
        if band is None or not sig.strip().isdigit():
            continue
        sec = (sec or "").strip()
        nets.append({"ssid": ssid or None, "bssid": norm_mac(bssid), "band": band, "channel": ch,
                     "width": width_guess(band, None), "signal": pct_to_dbm(int(sig)), "phy": None,
                     "security": "Open" if sec in ("", "--") else sec, "busy": None, "_inuse": inuse.strip() == "*"})
    return nets


def wifi():
    notes = []
    iface = wifi_iface()
    if not iface:
        return {"link": None, "networks": [], "connected": False, "notes": ["No Wi-Fi adapter was found."]}
    link = parse_iw_link(run(["iw", "dev", iface, "link"]), iface) if shutil.which("iw") else None
    nets = []
    if shutil.which("nmcli"):
        fields = "IN-USE,BSSID,SSID,CHAN,FREQ,SIGNAL,SECURITY"
        txt = run(["nmcli", "-t", "-f", fields, "dev", "wifi", "list", "--rescan", "yes"], 25)
        if not txt.strip():
            txt = run(["nmcli", "-t", "-f", fields, "dev", "wifi", "list"], 15)
        nets = parse_nmcli(txt)
    else:
        notes.append("Install NetworkManager's `nmcli` to list nearby networks.")
    if link is None:                       # no `iw`: fall back to the in-use row from nmcli
        cur = next((n for n in nets if n.get("_inuse")), None)
        if cur:
            link = {**{k: cur.get(k) for k in ("ssid", "bssid", "band", "channel", "width", "signal", "phy", "security")},
                    "iface": iface, "noise": None, "rate": None, "width_guess": True}
            notes.append("Install `iw` for link speed and exact channel width.")
    if link and not link.get("security"):
        cur = next((n for n in nets if n.get("bssid") == link.get("bssid")), None)
        link["security"] = cur["security"] if cur else None
    for n in nets:
        n.pop("_inuse", None)
    if link and link.get("width_guess"):
        notes.append("Channel widths are assumed from the Wi-Fi standard.")
    if link is None:
        notes.append("This computer is not connected to Wi-Fi.")
    return {"link": link, "networks": nets, "notes": notes, "connected": link is not None}


def ipconfig():
    out = run(["ip", "-4", "route", "show", "default"])
    m = re.search(r"default via (\S+) dev (\S+)", out)
    gw, iface = (m.group(1), m.group(2)) if m else (None, None)
    ip = guess_ip()
    mask = None
    if iface:
        a = re.search(r"inet (\d+\.\d+\.\d+\.\d+)/(\d+)", run(["ip", "-4", "-o", "addr", "show", "dev", iface]))
        if a:
            ip = a.group(1)
            mask = str(ipaddress.ip_network(f"0.0.0.0/{a.group(2)}").netmask)
    return {"ip": ip, "mask": mask or "255.255.255.0", "gateway": gw, "iface": iface}
