"""Channel overlap and interference analysis (pure functions, no I/O).

How it works (same idea as the reference project, simplified):
* Every AP is turned into a frequency range from its channel and width.
* A neighbour "overlaps" your network when those ranges touch.
* Loud overlapping neighbours cost 3 points, audible ones 1, faint ones 0.
  0 overlapping = none, <=1 point = low, <=4 = medium, more = high.
"""
import math

LEVELS = ["none", "low", "medium", "high"]
POINTS = {"strong": 3, "audible": 1, "faint": 0}


def level_of(signal):
    return "strong" if signal >= -70 else "audible" if signal >= -82 else "faint"


def _freq(band, ch):
    return 2407 + 5 * ch if band == "2g" else 5950 + 5 * ch if band == "6g" else 5000 + 5 * ch


def _center(band, ch, w):
    if band == "2g":
        return (ch + 2 if ch <= 7 else ch - 2) if w >= 40 else ch
    if w <= 20:
        return ch
    if band == "6g":
        return ch
    base = 149 if ch >= 149 else 100 if ch >= 100 else 36
    step = 32 if w >= 160 else 16 if w >= 80 else 8
    return base + ((ch - base) // step) * step + (14 if w >= 160 else 6 if w >= 80 else 2)


def _span(band, ch, w):
    f = _freq(band, _center(band, ch, w))
    half = (22 if band == "2g" and w <= 20 else w) / 2
    return f - half, f + half


def overlaps(band, c1, w1, c2, w2):
    a, b = _span(band, c1, w1), _span(band, c2, w2)
    return a[0] < b[1] and b[0] < a[1]


def _same_ap(n, link):
    if link.get("bssid") and n.get("bssid"):
        return n["bssid"] == link["bssid"]
    return (n["band"] == link["band"] and n["channel"] == link["channel"]
            and abs(n["signal"] - link["signal"]) <= 6
            and (not link.get("ssid") or not n.get("ssid") or n["ssid"] == link["ssid"]))


def identify_own(link, nets):
    """Mark which scanned APs belong to the user's own network. Returns (nets, own_ap or None)."""
    nets = [dict(n) for n in nets]
    ssid_visible = bool(link.get("ssid")) and any(n.get("ssid") for n in nets)
    own_ap = None
    for n in nets:
        n["mine"] = False
        if _same_ap(n, link):
            n["mine"], own_ap = True, n
        elif ssid_visible and n.get("ssid") == link["ssid"]:
            n["mine"] = True              # another radio / mesh node of the same network
    return nets, own_ap


def best_channel(band, cur_ch, cur_w, neigh):
    """Least crowded standard channel on this band (5 GHz radar/DFS channels are never suggested).
    Only proposes a change when it clearly helps."""
    def pts(ch, w):
        return sum(POINTS[n["level"]] for n in neigh if overlaps(band, ch, w, n["channel"], n["width"]))

    def load(ch, w):
        return sum(10 ** (n["signal"] / 10) for n in neigh if overlaps(band, ch, w, n["channel"], n["width"]))

    def count(ch, w):
        return sum(1 for n in neigh if overlaps(band, ch, w, n["channel"], n["width"]))

    if band == "2g":
        w, cands = 20, [1, 6, 11]
    elif band == "5g":
        w = cur_w if cur_w in (20, 40, 80) else 80
        cands = {20: [36, 40, 44, 48, 149, 153, 157, 161, 165], 40: [36, 44, 149, 157], 80: [36, 149]}[w]
    else:
        return None
    here, p_here = load(cur_ch, cur_w), pts(cur_ch, cur_w)
    best = min(cands, key=lambda c: (pts(c, w), load(c, w), abs(c - cur_ch)))
    there, p_there = load(best, w), pts(best, w)
    gain = 10 * math.log10(here / there) if here > 0 and there > 0 else (99 if here > 0 else 0)
    same = _center(band, best, w) == _center(band, cur_ch, cur_w) and w == cur_w
    change = (not same) and (p_there < p_here or (p_there == p_here and gain >= 3))
    return {"channel": best, "width": w, "change": bool(change), "overlap": count(best, w)}


def channel_map(band, own_ch, own_w, neigh):
    """Compact per-channel crowding table for the UI: [{channel, aps, score, mine}]."""
    chans = set(n["channel"] for n in neigh if n["band"] == band)
    chans.add(own_ch)
    if band == "2g":
        chans |= set(range(1, 12))
    rows = []
    for ch in sorted(chans):
        aps = [n for n in neigh if n["band"] == band]
        rows.append({"channel": ch,
                     "aps": sum(1 for n in aps if n["channel"] == ch),
                     "score": sum(POINTS[n["level"]] for n in aps if overlaps(band, ch, 20, n["channel"], n["width"])),
                     "mine": ch == own_ch})
    return rows


def analyze_channels(link, networks):
    """Full channel/interference picture for the band this computer is connected on."""
    if not link:
        return None
    nets, own_ap = identify_own(link, networks)
    band = link["band"]
    neigh = [{"ssid": n.get("ssid"), "bssid": n.get("bssid"), "band": n["band"], "channel": n["channel"],
              "width": n["width"], "signal": n["signal"], "security": n.get("security"), "busy": n.get("busy"),
              "level": level_of(n["signal"]), "mine": n["mine"],
              "hit": (not n["mine"]) and n["band"] == band and overlaps(band, link["channel"], link["width"], n["channel"], n["width"])}
             for n in nets]
    neigh.sort(key=lambda n: (n["band"], n["channel"], -n["signal"]))
    others = [n for n in neigh if not n["mine"]]
    inband = [n for n in others if n["band"] == band]
    hits = [n for n in inband if n["hit"]]
    pts = sum(POINTS[n["level"]] for n in hits)
    level = "none" if not hits else "low" if pts <= 1 else "medium" if pts <= 4 else "high"
    own_busy = own_ap.get("busy") if own_ap else None
    return {
        "band": band, "channel": link["channel"], "width": link["width"],
        "level": level, "points": pts, "overlap": len(hits), "total": len(inband),
        "loud": sum(1 for n in hits if n["level"] == "strong"),
        "strongest": max((n["signal"] for n in hits), default=None),
        "own_busy": own_busy, "best": best_channel(band, link["channel"], link["width"], inband),
        "map": channel_map(band, link["channel"], link["width"], inband) if band in ("2g", "5g") else [],
        "neighbors": neigh,
    }
