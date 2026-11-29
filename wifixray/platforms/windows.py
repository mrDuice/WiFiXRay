"""Windows backend: netsh + route (no admin rights needed).

Notes
* netsh labels are matched in English. On other Windows display languages the Wi-Fi
  details cannot be parsed and the tool says so instead of guessing.
* `route print` is purely numeric, so addresses work on every Windows language.
* Windows only returns a *cached* AP list. We ask the Wi-Fi driver for a fresh scan
  (WlanScan, no admin needed) from a short-lived child process so a native crash could
  never take the app down.
"""
import re
import subprocess
import sys
import time

from ..util import _CREATE_NO_WINDOW, band_of, norm_mac, pct_to_dbm, run
from . import guess_ip, width_guess

_TRIGGER = r'''
import ctypes, ctypes.wintypes as w
class GUID(ctypes.Structure):
    _fields_ = [("a", w.DWORD), ("b", w.WORD), ("c", w.WORD), ("d", ctypes.c_ubyte * 8)]
class INFO(ctypes.Structure):
    _fields_ = [("guid", GUID), ("desc", ctypes.c_wchar * 256), ("state", w.DWORD)]
class LIST(ctypes.Structure):
    _fields_ = [("n", w.DWORD), ("i", w.DWORD), ("items", INFO * 1)]
api = ctypes.WinDLL("wlanapi")
api.WlanOpenHandle.argtypes = [w.DWORD, ctypes.c_void_p, ctypes.POINTER(w.DWORD), ctypes.POINTER(w.HANDLE)]
api.WlanEnumInterfaces.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.POINTER(ctypes.POINTER(LIST))]
api.WlanScan.argtypes = [w.HANDLE, ctypes.POINTER(GUID), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
api.WlanFreeMemory.argtypes = [ctypes.c_void_p]
api.WlanCloseHandle.argtypes = [w.HANDLE, ctypes.c_void_p]
h, ver = w.HANDLE(), w.DWORD()
if api.WlanOpenHandle(2, None, ctypes.byref(ver), ctypes.byref(h)) == 0:
    lst = ctypes.POINTER(LIST)()
    if api.WlanEnumInterfaces(h, None, ctypes.byref(lst)) == 0:
        base = ctypes.addressof(lst.contents.items)
        for k in range(lst.contents.n):
            it = INFO.from_address(base + k * ctypes.sizeof(INFO))
            api.WlanScan(h, ctypes.byref(it.guid), None, None, None)
        api.WlanFreeMemory(lst)
    api.WlanCloseHandle(h, None)
'''


def _fresh_scan():
    """Best effort: nudge the driver to rescan, then give it a moment. Silent on failure."""
    try:
        subprocess.run([sys.executable, "-c", _TRIGGER], capture_output=True, timeout=8,
                       creationflags=_CREATE_NO_WINDOW)
        time.sleep(3)
    except (OSError, subprocess.SubprocessError):
        pass


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def parse_interfaces(text):
    """`netsh wlan show interfaces` -> link dict (or None if not connected)."""
    f = {}
    for line in text.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            f.setdefault(k.strip().lower(), v.strip())
    state = f.get("state", "").lower()
    if not f.get("channel") or "disconnect" in state or not (f.get("signal") or f.get("rssi")):
        return None
    ch = int(_num(f["channel"]))
    phy = f.get("radio type")
    band = band_of(ch, f.get("band"))
    if f.get("rssi") and _num(f["rssi"]) is not None:
        sig = int(_num(f["rssi"]))
    else:
        sig = pct_to_dbm(_num(f["signal"]))
    rate = _num(f.get("receive rate (mbps)")), _num(f.get("transmit rate (mbps)"))
    rate = [r for r in rate if r]
    return {
        "ssid": f.get("ssid") or None,
        "bssid": norm_mac(f.get("ap bssid") or f.get("bssid") or ""),
        "iface": f.get("name"),
        "band": band, "channel": ch, "width": width_guess(band, phy), "width_guess": True,
        "signal": sig, "noise": None,
        "rate": round(min(rate)) if rate else None,   # the slower direction is what limits you
        "phy": phy,
        "security": f.get("authentication"),
        "cipher": f.get("cipher"),
    }


def parse_networks(text):
    """`netsh wlan show networks mode=bssid` -> list of AP dicts (one per BSSID)."""
    out, ssid, auth, cur = [], None, None, None
    for line in text.splitlines():
        m = re.match(r"\s*SSID\s+\d+\s*:\s*(.*)$", line)
        if m:
            ssid, auth, cur = m.group(1).strip() or None, None, None
            continue
        m = re.match(r"\s*BSSID\s+\d+\s*:\s*(\S+)", line)
        if m:
            cur = {"ssid": ssid, "bssid": norm_mac(m.group(1)), "security": auth, "band": None,
                   "channel": None, "signal": None, "phy": None, "busy": None}
            out.append(cur)
            continue
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1))
        k = k.lower()
        if cur is None:
            if k == "authentication":
                auth = v
        elif k == "signal" and _num(v) is not None:
            cur["signal"] = pct_to_dbm(_num(v))
        elif k == "radio type":
            cur["phy"] = v
        elif k == "band":
            cur["_band"] = v
        elif k == "channel" and _num(v) is not None:
            cur["channel"] = int(_num(v))
        elif k == "channel utilization":          # "78 (30 %)" -> 30  (Windows 11 only)
            p = re.search(r"\((\d+)\s*%\)", v)
            cur["busy"] = int(p.group(1)) if p else None
    nets = []
    for n in out:
        if n["channel"] is None or n["signal"] is None:
            continue
        n["band"] = band_of(n["channel"], n.pop("_band", None))
        n["width"] = width_guess(n["band"], n["phy"])
        nets.append(n)
    return nets


def wifi():
    notes = []
    _fresh_scan()
    itf = run(["netsh", "wlan", "show", "interfaces"])
    lst = run(["netsh", "wlan", "show", "networks", "mode=bssid"], timeout=20)
    if not itf.strip():
        return {"link": None, "networks": [], "connected": False,
                "notes": ["No Wi-Fi adapter was found (or the WLAN service is off)."]}
    link = parse_interfaces(itf)
    nets = parse_networks(lst)
    if re.search(r"location", itf + lst, re.I) and not nets:
        notes.append("Windows blocked the Wi-Fi scan. Turn on Location services (Settings > Privacy & "
                     "security > Location, allow desktop apps) and run the scan again.")
    if link is None:
        if re.search(r"\bSSID\b", itf) is None and "state" not in itf.lower():
            notes.append("Could not read the Wi-Fi details. This tool reads English Windows output.")
        else:
            notes.append("This computer is not connected to Wi-Fi.")
    else:
        notes.append("Windows does not report channel width, so it is assumed from the Wi-Fi standard.")
    return {"link": link, "networks": nets, "notes": notes, "connected": link is not None}


# ---- addresses (language independent) ------------------------------------------------------

def _prefix(mask):
    return sum(bin(int(o)).count("1") for o in mask.split("."))


def parse_route_print(text, local_ip):
    """Pick the default gateway and on-link subnet mask belonging to `local_ip`."""
    gw, best, mask, mask_len = None, 10 ** 9, None, 99
    for line in text.splitlines():
        p = line.split()
        if len(p) < 5 or not re.match(r"^\d+\.\d+\.\d+\.\d+$", p[0]):
            continue
        dest, nm, gate, itf = p[0], p[1], p[2], p[3]
        if dest == "0.0.0.0" and nm == "0.0.0.0" and (local_ip is None or itf == local_ip) \
                and re.match(r"^\d+\.\d+\.\d+\.\d+$", gate) and p[4].isdigit() and int(p[4]) < best:
            gw, best = gate, int(p[4])
        elif itf == local_ip and gate.lower().startswith("on-link") and re.match(r"^\d+\.", nm):
            n = _prefix(nm)
            if 8 <= n <= 30 and not dest.startswith(("127.", "169.254.", "224.", "255.")) and n < mask_len:
                mask, mask_len = nm, n
    return gw, mask


def ipconfig():
    ip = guess_ip()
    gw, mask = parse_route_print(run(["route", "print", "-4"]), ip)
    return {"ip": ip, "mask": mask or "255.255.255.0", "gateway": gw, "iface": None}
