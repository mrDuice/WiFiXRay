"""Internet speed test against speed.cloudflare.com (stdlib only: http.client + threads).

* Runs only when asked. A few threads, 256 KB reusable buffer, so CPU and RAM stay small.
* Stops each phase at a time limit or a data cap (protects metered connections).
* Measures ping while the line is busy ("latency under load", a.k.a. bufferbloat).
"""
import http.client
import socket
import ssl
import statistics
import threading
import time

HOST = "speed.cloudflare.com"
PORT, TLS = 443, True            # overridable so the code can be tested against a local server
UA = "wifi-xray/1.0"
DL_CAP = 300 * 1024 * 1024
UL_CAP = 100 * 1024 * 1024


def tcp_ms(host=None, port=None, timeout=3):
    t = time.perf_counter()
    try:
        socket.create_connection((host or HOST, port or PORT), timeout).close()
    except OSError:
        return None
    return (time.perf_counter() - t) * 1000


def _conn(ctx):
    if TLS:
        return http.client.HTTPSConnection(HOST, PORT, timeout=8, context=ctx)
    return http.client.HTTPConnection(HOST, PORT, timeout=8)


def _download(stop, counts, i, ctx):
    buf = bytearray(262144)
    try:
        c = _conn(ctx)
        while not stop.is_set():
            c.request("GET", "/__down?bytes=50000000", headers={"User-Agent": UA})
            r = c.getresponse()
            if r.status != 200:
                return
            while not stop.is_set():
                n = r.readinto(buf)
                if not n:
                    break
                counts[i] += n
        c.close()
    except (OSError, http.client.HTTPException):
        pass


def _upload(stop, counts, i, ctx):
    chunk, size = b"\0" * 131072, 8 * 1024 * 1024
    try:
        c = _conn(ctx)
        while not stop.is_set():
            c.putrequest("POST", "/__up")
            c.putheader("Content-Length", str(size))
            c.putheader("Content-Type", "application/octet-stream")
            c.putheader("User-Agent", UA)
            c.endheaders()
            for _ in range(size // len(chunk)):
                if stop.is_set():
                    return
                c.send(chunk)
                counts[i] += len(chunk)
            c.getresponse().read()
        c.close()
    except (OSError, http.client.HTTPException):
        pass


def _phase(worker, threads, seconds, cap, probe, on_tick):
    """Run one transfer phase. Returns (Mbps, latency samples, bytes)."""
    ctx = ssl.create_default_context()
    stop, counts, lat = threading.Event(), [0] * threads, []

    def prober():
        while not stop.is_set():
            v = tcp_ms()
            if v:
                lat.append(v)
            stop.wait(0.35)

    ts = [threading.Thread(target=worker, args=(stop, counts, i, ctx), daemon=True) for i in range(threads)]
    if probe:
        ts.append(threading.Thread(target=prober, daemon=True))
    for t in ts:
        t.start()
    warm = 1.5                                   # ignore TCP/TLS ramp-up
    time.sleep(warm)
    b0, t0 = sum(counts), time.perf_counter()
    last_b, last_t = b0, t0
    while True:
        time.sleep(0.5)
        now, b = time.perf_counter(), sum(counts)
        if on_tick:
            on_tick((b - last_b) * 8 / max(now - last_t, 1e-6) / 1e6, min(1.0, (now - t0) / seconds))
        last_b, last_t = b, now
        if now - t0 >= seconds or b - b0 >= cap:
            break
    elapsed, total = time.perf_counter() - t0, sum(counts) - b0
    stop.set()
    return total * 8 / elapsed / 1e6, lat, total


def run_test(progress=None, dl_seconds=6, ul_seconds=5):
    """progress(phase, live_mbps, fraction) is called about twice a second."""
    say = progress or (lambda *a: None)
    idle = [v for v in (tcp_ms() for _ in range(5)) if v]
    if not idle:
        return {"error": f"Could not reach {HOST}. Check that the internet is working."}
    say("idle", None, 0)
    down, lat, dl_bytes = _phase(_download, 4, dl_seconds, DL_CAP, True, lambda m, f: say("download", m, f))
    if down <= 0.01:
        return {"error": "The download test received no data."}
    up, _, ul_bytes = _phase(_upload, 3, ul_seconds, UL_CAP, False, lambda m, f: say("upload", m, f))
    idle_ms = statistics.median(idle)
    loaded_ms = statistics.median(lat) if lat else None
    return {"down": round(down, 1), "up": round(up, 1), "idle": round(idle_ms), "loaded": round(loaded_ms) if loaded_ms else None,
            "gap": round(max(0, loaded_ms - idle_ms)) if loaded_ms else None,
            "mb_used": round((dl_bytes + ul_bytes) / 1e6), "server": HOST}
