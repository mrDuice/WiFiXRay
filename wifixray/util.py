"""Small shared helpers: subprocess wrapper, MAC handling, dBm conversions."""
import re
import subprocess
import sys

IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"
IS_LINUX = sys.platform.startswith("linux")

# Hide the console window that would flash up for each child process on Windows.
_CREATE_NO_WINDOW = 0x08000000 if IS_WIN else 0

BAND_LABEL = {"2g": "2.4 GHz", "5g": "5 GHz", "6g": "6 GHz"}


def run(cmd, timeout=15):
    """Run a command and return its stdout as text ('' on any failure). Never raises."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, errors="replace",
                           timeout=timeout, creationflags=_CREATE_NO_WINDOW)
        return p.stdout or ""
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""


def norm_mac(m):
    """'aa-bb-cc-dd-ee-ff' / 'AA:BB:..' / short octets -> 'AA:BB:CC:DD:EE:FF' (None if invalid)."""
    parts = re.split(r"[:\-]", (m or "").strip())
    if len(parts) != 6:
        return None
    try:
        return ":".join(f"{int(p, 16):02X}" for p in parts)
    except ValueError:
        return None


def is_random_mac(mac):
    """Locally-administered bit set => randomised 'private' address (modern phones)."""
    return bool(mac) and bool(int(mac[:2], 16) & 2)


def pct_to_dbm(pct):
    """Windows/NetworkManager signal quality (0-100) -> approximate dBm."""
    return round(max(0, min(100, pct)) / 2 - 100)


def band_of(channel, hint=None):
    """Return '2g' | '5g' | '6g' from a text hint such as '5 GHz', else guess from channel."""
    m = re.search(r"(2\.4|5|6)\s*GHz", hint or "")
    if m:
        return {"2.4": "2g", "5": "5g", "6": "6g"}[m.group(1)]
    return "2g" if channel <= 14 else "5g"


def freq_to_band_channel(mhz):
    """Frequency in MHz -> (band, channel)."""
    if 2400 <= mhz < 2500:
        return "2g", 14 if mhz == 2484 else (mhz - 2407) // 5
    if 5000 <= mhz < 5925:
        return "5g", (mhz - 5000) // 5
    if 5925 <= mhz <= 7125:
        return "6g", (mhz - 5950) // 5
    return None, None
