"""Latency / jitter / packet loss using the system `ping` (works without admin rights).

We count replies by the 'ttl=' marker and read the time after '=' or '<' followed by 'ms'.
That works in every Windows display language, which `Packets: Sent...` lines would not.
"""
import re
import statistics
import threading

from .util import IS_LINUX, IS_MAC, IS_WIN, run

_REPLY = re.compile(r"ttl[=:]", re.I)
_TIME = re.compile(r"[=<]\s*(\d+(?:[.,]\d+)?)\s*ms", re.I)


def _cmd(host, count):
    if IS_WIN:
        return ["ping", "-n", str(count), "-w", "1000", host]
    if IS_MAC:
        return ["ping", "-c", str(count), "-i", "0.25", "-W", "1000", host]
    return ["ping", "-c", str(count), "-i", "0.25", "-W", "1", host]


def parse_ping(text, sent):
    rtts = []
    for line in text.splitlines():
        if _REPLY.search(line):
            m = _TIME.search(line)
            rtts.append(float(m.group(1).replace(",", ".")) if m else 0.5)   # 'time<1ms' has no number to parse
    return summarize(rtts, sent)


def summarize(rtts, sent):
    got = len(rtts)
    out = {"sent": sent, "received": got, "loss": round(100 * (sent - got) / sent, 1) if sent else None,
           "min": None, "avg": None, "max": None, "jitter": None}
    if rtts:
        out.update(min=round(min(rtts), 1), avg=round(statistics.fmean(rtts), 1), max=round(max(rtts), 1),
                   jitter=round(statistics.fmean(abs(a - b) for a, b in zip(rtts, rtts[1:])), 1) if got > 1 else 0.0)
    return out


def ping(host, count=12):
    if not host:
        return None
    timeout = count * (1.1 if IS_WIN else 0.4) + 8
    res = parse_ping(run(_cmd(host, count), timeout), count)
    if res["received"] == 0 and not IS_WIN:      # some systems refuse a fast interval: retry once, slowly
        res = parse_ping(run(["ping", "-c", "5", host], 15), 5)
    return res


def test(gateway, internet_host="1.1.1.1", count=12):
    """Ping the router (the Wi-Fi hop) and the internet at the same time."""
    out = {}

    def go(key, host):
        out[key] = ping(host, count)

    ts = [threading.Thread(target=go, args=("gateway", gateway), daemon=True),
          threading.Thread(target=go, args=("internet", internet_host), daemon=True)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return out
