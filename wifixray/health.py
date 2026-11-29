"""Health score (0-100), dashboard cards and plain-language recommendations.

The score is this tool's own summary number, not a standard. It is a weighted average of the
checks that have been run, so a partial scan still gives a score (flagged as partial).
"""
from .util import BAND_LABEL

WEIGHTS = {"signal": 20, "speed": 20, "latency": 10, "loaded": 10, "loss": 15, "channel": 15, "security": 10}
CHECK_NAMES = {"signal": "signal", "speed": "speed", "latency": "latency", "loaded": "lag under load",
               "loss": "packet loss", "channel": "channel", "security": "security"}
_BIG = {"high": 0, "med": 1, "low": 2, "info": 3, "good": 4}


def interp(x, pts):
    """Piecewise-linear lookup. pts = [(x0, y0), (x1, y1), ...] sorted by x."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


SIGNAL = [(-90, 0), (-80, .15), (-75, .35), (-70, .55), (-67, .7), (-60, .9), (-50, 1)]
DOWN = [(0, 0), (1, 0), (5, .2), (10, .4), (25, .65), (50, .85), (100, 1)]
DOWN_PLAN = [(0, 0), (.25, .3), (.5, .6), (.8, 1)]
UP = [(0, 0), (.3, 0), (1, .2), (2, .35), (5, .6), (10, .8), (20, 1)]
NET_MS = [(0, 1), (20, 1), (40, .85), (80, .6), (150, .3), (300, 0)]
HOP_MS = [(0, 1), (5, 1), (10, .85), (25, .6), (50, .3), (100, 0)]
LOSS = [(0, 1), (1, .7), (2, .5), (5, .15), (10, 0)]
GAP = [(0, 1), (30, 1), (60, .8), (100, .5), (200, .2), (400, 0)]
CHAN = {"none": 1.0, "low": .85, "medium": .55, "high": .2}


def tone_of(s):
    return "good" if s >= .75 else "ok" if s >= .5 else "warn" if s >= .3 else "bad"


def label_of(score):
    return "Excellent" if score >= 90 else "Good" if score >= 75 else "Fair" if score >= 60 else "Poor" if score >= 40 else "Bad"


def security_score(sec):
    s = (sec or "").lower()
    if not s:
        return None
    if s.startswith(("open", "none")) and "encrypt" not in s:
        return 0.0
    if "wpa3" in s or "wpa2" in s or "rsn" in s:
        return 1.0
    if "wep" in s:
        return 0.05
    if "wpa" in s:
        return 0.4
    return None


def signal_word(dbm):
    return ("Excellent" if dbm >= -55 else "Good" if dbm >= -65 else "Fair" if dbm >= -70
            else "Weak" if dbm >= -75 else "Very weak")


def component_scores(d, plan=None):
    """-> {key: (0..1 score, detail string)} for every check we have data for."""
    c = {}
    link, ch, sp, lat = (d.get("wifi") or {}).get("link"), d.get("channels"), d.get("speed"), d.get("latency")
    if link and link.get("signal") is not None:
        c["signal"] = (interp(link["signal"], SIGNAL), f"{link['signal']} dBm")
    sec = security_score((link or {}).get("security") or "")
    if sec is not None:
        c["security"] = (sec, link["security"])
    if ch:
        c["channel"] = (CHAN[ch["level"]], f"{ch['level']} interference")
    if sp and not sp.get("error"):
        ds = interp(sp["down"] / plan, DOWN_PLAN) if plan else interp(sp["down"], DOWN)
        c["speed"] = (0.75 * ds + 0.25 * interp(sp["up"], UP), f"{sp['down']} down / {sp['up']} up Mbps")
        if sp.get("gap") is not None:
            c["loaded"] = (interp(sp["gap"], GAP), f"+{sp['gap']} ms when busy")
    if lat:
        parts = []
        if lat.get("internet") and lat["internet"]["avg"] is not None:
            parts.append(interp(lat["internet"]["avg"], NET_MS))
        g = lat.get("gateway")
        if g and g["avg"] is not None:
            parts.append(interp(g["avg"] + (g["jitter"] or 0), HOP_MS))
        if parts:
            c["latency"] = (sum(parts) / len(parts), "")
        losses = [x["loss"] for x in (lat.get("gateway"), lat.get("internet")) if x and x["loss"] is not None]
        if losses:
            c["loss"] = (interp(max(losses), LOSS), f"{max(losses)}% lost")
    return c


def score(d, plan=None):
    c = component_scores(d, plan)
    if not c:
        return None, c
    tot = sum(WEIGHTS[k] for k in c)
    val = sum(WEIGHTS[k] * s for k, (s, _) in c.items()) / tot * 100
    link = (d.get("wifi") or {}).get("link") or {}
    sec = security_score(link.get("security") or "")
    if sec is not None and sec < 0.1:
        val = min(val, 59)                      # an open / WEP network can never rate better than "Poor"
    return int(round(val)), c


# ---------------------------------------------------------------- recommendations

def advise(d, plan=None):
    A = []

    def add(sev, title, detail, fix=None):
        A.append({"sev": sev, "title": title, "detail": detail, "fix": fix})

    link, ch, sp, lat, dev = (d.get("wifi") or {}).get("link"), d.get("channels"), d.get("speed"), d.get("latency"), d.get("devices")
    if d.get("wifi") and not link:
        add("high", "This computer is not connected to Wi-Fi", "WiFi X-Ray tests the Wi-Fi network this computer is connected to.",
            "Connect to your Wi-Fi network, then run the check again. (A cable connection cannot be rated for Wi-Fi.)")
    if link:
        s = link["signal"]
        if s <= -75:
            add("high", "Your Wi-Fi signal is very weak here", f"The signal is {s} dBm. Below about -75 dBm, speed drops sharply and calls break up.",
                "Move closer to the router, or place the router in a central, raised, open spot. If the distance cannot change, a mesh Wi-Fi system works better than a single repeater.")
        elif s <= -67:
            add("med", "Your Wi-Fi signal is only fair here", f"The signal is {s} dBm: fine for browsing, borderline for video calls.",
                "Move a little closer to the router, or raise it and clear obstacles around it.")
        else:
            add("good", "Signal is strong", f"{s} dBm: {signal_word(s).lower()}.")
        if link.get("noise") is not None and s - link["noise"] < 20:
            add("med", "This spot is noisy", f"The signal is only {s - link['noise']} dB above background noise (about 20 dB is needed).",
                "Move away from microwaves and cordless phones, or use the 5 GHz network.")
        sec = security_score(link.get("security") or "")
        if sec is not None and sec < 0.1:
            add("high", "Your Wi-Fi is not properly protected", f"The network uses {link['security'] or 'no'} security.",
                "In your router's wireless settings, choose WPA2 (AES) or WPA3 and set a strong password.")
        elif sec is not None and sec < 0.5:
            add("med", "Your Wi-Fi uses old security", f"The network uses {link['security']}, which is easier to break than WPA2 or WPA3.",
                "In your router's wireless settings, switch security to WPA2 (AES) or WPA3.")
        if link["band"] == "2g" and ch and any(n["mine"] and n["band"] in ("5g", "6g") for n in ch["neighbors"]):
            add("med", "You are on the slower 2.4 GHz band", "Your router also broadcasts a 5 GHz network. It is usually faster and far less crowded.",
                "Connect to the 5 GHz network (often named with '5G' or '5GHz'), unless you are far from the router.")
    if ch:
        band = BAND_LABEL[ch["band"]]
        best = ch.get("best")
        move = (f"In your router's wireless settings, set the {band} channel to {best['channel']}"
                + (f" ({best['width']} MHz)" if ch["band"] == "5g" else "") + ".") if best and best["change"] else None
        loud = f", {ch['loud']} of them loud" if ch["loud"] else ""
        if ch["level"] in ("high", "medium"):
            add("high" if ch["level"] == "high" else "med",
                f"Your {band} channel is " + ("crowded" if ch["level"] == "high" else "shared with neighbours"),
                f"{ch['overlap']} of {ch['total']} nearby networks overlap channel {ch['channel']}{loud} (strongest {ch['strongest']} dBm). "
                "Your devices have to take turns with them.",
                move or ("No clearer channel is available. Use 5 GHz where you can." if ch["band"] == "2g" else "No clearer channel is available right now."))
        elif ch["level"] == "low":
            add("low", f"A neighbour faintly overlaps your {band} channel",
                f"{ch['overlap']} nearby network overlaps channel {ch['channel']}, but weakly, so the effect is small.", move)
        else:
            add("good", f"{band} channel is clear", f"No other network overlaps channel {ch['channel']}.")
        if ch["band"] == "2g" and ch["width"] >= 40 and not link.get("width_guess"):
            add("med", "2.4 GHz is set too wide", "At 40 MHz it covers most of the 2.4 GHz band and overlaps nearly every neighbour.",
                "Set the 2.4 GHz channel width to 20 MHz in your router.")
        if ch.get("own_busy") is not None and ch["own_busy"] >= 60:
            add("med", "Your channel is very busy", f"Your router reports its channel is {ch['own_busy']}% busy with traffic.",
                move or "Reduce heavy use on this band, or move some devices to the other band.")
    if lat:
        g, n = lat.get("gateway"), lat.get("internet")
        down = lambda x: x is not None and x.get("received") == 0
        if down(n) and (g is None or down(g)):
            add("high", "No connection to the internet" if g is None else "No reply from your router or the internet",
                "Every test packet was lost.", "Check that you are connected to Wi-Fi, then restart the router and modem and test again.")
        elif down(g):
            add("high", "Your router did not answer", "Test packets to your router were all lost, so the Wi-Fi link is not working properly.",
                "Move closer to the router, or restart it, then test again.")
        elif g and g["loss"] is not None and g["loss"] >= 2:
            add("high" if g["loss"] >= 5 else "med", "Your Wi-Fi is dropping data", f"{g['loss']}% of test packets to your router never came back. That points to weak signal or interference.",
                "Move closer to the router or switch to 5 GHz. If it persists, try another channel or restart the router.")
        elif g and g["avg"] is not None and g["avg"] + (g["jitter"] or 0) > 25:
            add("med", "Your router responds slowly over Wi-Fi", f"It takes {g['avg']} ms (varying by {g['jitter']} ms) to reach your router. On a good link this is under 10 ms.",
                "Improve the signal or switch to 5 GHz. Other busy Wi-Fi devices can also cause this.")
        if down(n) or down(g):
            pass
        elif n and n["loss"] is not None and n["loss"] >= 2 and not (g and g["loss"] and g["loss"] >= 2):
            add("high" if n["loss"] >= 5 else "med", "Your internet connection is dropping data",
                f"{n['loss']}% of test packets to the internet were lost, while the link to your router was fine. The problem is beyond your Wi-Fi.",
                "Restart the modem/router. If it keeps happening, contact your internet provider.")
        elif n and n["avg"] is not None and n["avg"] > 80 and not (g and g["avg"] and g["avg"] > 25):
            add("med", "Internet response is slow", f"It takes about {n['avg']} ms to reach the internet. The delay is beyond your Wi-Fi.",
                "Restart the modem/router. If it stays high, ask your provider. VPNs and distant servers also add delay.")
        if g and n and g["loss"] is not None and g["loss"] < 2 and n["loss"] is not None and n["loss"] < 2 \
                and (g["avg"] or 0) + (g["jitter"] or 0) <= 25 and (n["avg"] or 0) <= 80:
            add("good", "Latency and packet loss look healthy", f"Router {g['avg']} ms, internet {n['avg']} ms, no meaningful loss.")
    if sp and not sp.get("error"):
        ratio = sp["down"] / plan if plan else None
        if ratio is not None and ratio < 0.5:
            sig_bad = link and link["signal"] <= -67
            add("med", f"You get {round(ratio * 100)}% of your plan speed", f"The test measured {sp['down']} Mbps on a {plan} Mbps plan.",
                "Move closer to the router and test again." if sig_bad else
                "Test once with a cable plugged into the router. If it is just as slow, the line or plan is the limit: contact your provider.")
        elif ratio is None and sp["down"] < 10:
            add("med", "Download speed is low", f"The test measured {sp['down']} Mbps.",
                "Test next to the router. If it stays low, the internet line is the limit.")
        else:
            add("good", "Internet speed is fine", f"{sp['down']} Mbps down, {sp['up']} Mbps up.")
        if sp.get("gap") is not None and sp["gap"] >= 100:
            add("med", "Lag rises when the line is busy", f"Ping goes from {sp['idle']} ms to about {sp['loaded']} ms during a download, so calls and games stutter while others download.",
                "Look for 'QoS', 'Smart Queue' or 'SQM' in your router settings and turn it on, then test again.")
        elif sp.get("gap") is not None and sp["gap"] >= 40:
            add("low", "A little lag under load", f"Ping goes from {sp['idle']} ms to about {sp['loaded']} ms during a download.", None)
        if sp["up"] < 2:
            add("low", "Upload speed is low", f"Uploads run at {sp['up']} Mbps, which can make video calls and cloud backups struggle.", None)
    if dev and dev.get("devices"):
        n = len(dev["devices"])
        add("info", f"{n} devices found on your network", "Sleeping devices may be missing. Devices with a randomised address show as 'Private address'.",
            "If you see a device you do not recognise, change your Wi-Fi password in the router settings.")
    A.sort(key=lambda a: _BIG[a["sev"]])
    return A


# ---------------------------------------------------------------- dashboard view-model

def cards(d, comp, plan=None):
    link, ch, sp, lat, dev = (d.get("wifi") or {}).get("link"), d.get("channels"), d.get("speed"), d.get("latency"), d.get("devices")
    out = {}
    if d.get("wifi") and not link:
        out["signal"] = {"value": "--", "note": "Not connected", "tone": "bad", "sub": "Join your Wi-Fi first"}
        out["channel"] = {"value": "--", "note": "Not connected", "tone": "bad", "sub": ""}
    if link:
        s = link["signal"]
        out["signal"] = {"value": f"{s} dBm", "note": signal_word(s), "tone": tone_of(comp["signal"][0]),
                         "sub": f"{BAND_LABEL[link['band']]}" + (f" · {link['rate']} Mbps link" if link.get("rate") else "")}
    if sp:
        if sp.get("error"):
            out["speed"] = {"value": "Failed", "note": sp["error"], "tone": "bad", "sub": ""}
        else:
            out["speed"] = {"value": f"{sp['down']:g}", "unit": "Mbps down", "note": f"{sp['up']:g} Mbps up",
                            "tone": tone_of(comp["speed"][0]), "sub": f"{round(sp['down'] / plan * 100)}% of plan" if plan else ""}
    if lat and "latency" in comp:
        n, g = lat.get("internet"), lat.get("gateway")
        loss = max([x["loss"] for x in (n, g) if x and x["loss"] is not None] or [0])
        out["latency"] = {"value": f"{n['avg']:g} ms" if n and n["avg"] is not None else f"{g['avg']:g} ms",
                          "note": f"{loss:g}% packet loss", "tone": tone_of(min(comp["latency"][0], comp.get("loss", (1,))[0])),
                          "sub": f"Router {g['avg']:g} ms" if g and g["avg"] is not None else ""}
    elif lat:
        out["latency"] = {"value": "No reply", "note": "Could not reach the router or internet", "tone": "bad", "sub": ""}
    if ch:
        best = ch.get("best")
        out["channel"] = {"value": f"Ch {ch['channel']}", "note": {"none": "Clear", "low": "Low interference", "medium": "Shared", "high": "Crowded"}[ch["level"]],
                          "tone": tone_of(comp["channel"][0]), "sub": f"{BAND_LABEL[ch['band']]} · {ch['overlap']} of {ch['total']} overlap"}
    if dev:
        n = len(dev.get("devices") or [])
        out["devices"] = {"value": str(n), "note": "on your network" if n else "none found", "tone": "info", "sub": dev.get("subnet") or ""}
    return out


def build(d, plan=None):
    """Everything the page needs, from the raw results gathered so far."""
    sc, comp = score(d, plan)
    off = bool(d.get("wifi")) and not (d["wifi"] or {}).get("link")
    if off:
        sc = None                                  # nothing to rate: this computer is not on Wi-Fi
    adv = advise(d, plan)
    problems = [a for a in adv if a["sev"] in ("high", "med")]
    if off:
        headline = "This computer is not connected to Wi-Fi."
    elif sc is None:
        headline = None
    elif problems:
        headline = problems[0]["title"] + "."
    else:
        headline = "Your Wi-Fi is working well." if sc >= 75 else "No major problems found."
    missing = [CHECK_NAMES[k] for k in WEIGHTS if k not in comp]
    return {
        "score": sc, "label": label_of(sc) if sc is not None else None, "tone": tone_of(sc / 100) if sc is not None else None,
        "headline": headline, "checks": len(comp), "total_checks": len(WEIGHTS), "missing": missing,
        "breakdown": [{"key": k, "name": CHECK_NAMES[k], "score": round(comp[k][0] * 100), "weight": WEIGHTS[k], "detail": comp[k][1]} for k in WEIGHTS if k in comp],
        "cards": cards(d, comp, plan), "advice": adv, "offline": off,
    }
