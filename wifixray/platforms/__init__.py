"""Platform backends.

Each backend module exposes exactly two read-only functions:

    wifi()      -> {"link": dict|None, "networks": [dict], "notes": [str]}
    ipconfig()  -> {"ip": str|None, "mask": str|None, "gateway": str|None, "iface": str|None}

link / network dicts use the same keys on every OS:
    ssid, bssid, band ('2g'|'5g'|'6g'), channel, width (MHz), signal (dBm),
    rate (Mbps, link only), phy, security, noise (optional), busy (optional % airtime)
"""
import importlib

from ..util import IS_LINUX, IS_MAC, IS_WIN


def backend():
    name = "windows" if IS_WIN else "macos" if IS_MAC else "linux" if IS_LINUX else None
    if name is None:
        raise RuntimeError("Unsupported operating system (Windows, macOS and Linux are supported).")
    return importlib.import_module(f"{__name__}.{name}")


def guess_ip():
    """Fallback that sends no packets: ask the OS which local address it would use."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def width_guess(band, phy):
    """Windows/Linux-nmcli do not report channel width, so assume from the Wi-Fi standard."""
    if band == "2g":
        return 20
    p = (phy or "").lower()
    return 80 if any(x in p for x in ("ac", "ax", "be", "wi-fi 5", "wi-fi 6", "wi-fi 7")) else 40
