"""MAC address -> device maker, from Wireshark's public 'manuf' list.

The 3 MB list is downloaded once (only when you run a device scan), cached in ~/.wifixray and
scanned line by line for just the prefixes we need, so memory use stays tiny.
"""
import os
import re
import time
import urllib.request

URL = "https://www.wireshark.org/download/automated/data/manuf"
CACHE_DIR = os.path.join(os.path.expanduser("~"), ".wifixray")
CACHE = os.path.join(CACHE_DIR, "manuf")
_SUFFIX = re.compile(r"[,.]?\s+(inc|ltd|llc|co|corp|corporation|limited|company|gmbh|s\.?a\.?|ag|bv|pte|pvt|"
                     r"technologies|technology|electronics|communications?|international|holdings?|group|"
                     r"systems?|\(shenzhen\)|\(china\))\.?$", re.I)


def _fetch():
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        req = urllib.request.Request(URL, headers={"User-Agent": "wifi-xray/1.0"})
        with urllib.request.urlopen(req, timeout=12) as r:
            data = r.read(8_000_000)
        if len(data) > 200_000:
            with open(CACHE, "wb") as f:
                f.write(data)
    except (OSError, ValueError):
        pass


def _clean(name):
    for _ in range(4):
        name = _SUFFIX.sub("", name).strip(" ,.")
    return name or None


def lookup(macs, download=True):
    """Return {mac: maker} for the given non-random MACs. Missing/unknown ones are left out."""
    want = {m[:8]: m for m in macs if m}
    if not want:
        return {}
    stale = not os.path.exists(CACHE) or time.time() - os.path.getmtime(CACHE) > 120 * 86400
    if stale and download:
        _fetch()
    out = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8", errors="replace") as f:
            for line in f:
                if line[:1] == "#" or len(line) < 9 or line[2] != ":" or line[8] not in "\t ":
                    continue
                pre = line[:8].upper()
                if pre in want:
                    p = [x.strip() for x in line.rstrip("\n").split("\t")]
                    name = _clean(p[2] if len(p) > 2 and p[2] else p[1] if len(p) > 1 else "")
                    if name and "IEEE Registration" not in name:
                        out[want[pre]] = name
    return out
