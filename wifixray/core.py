"""Session: holds the latest results and runs one test job at a time, only when asked."""
import datetime
import platform
import threading

from . import __version__, analysis, discovery, health, latency, speed
from .platforms import backend

STEPS = {
    "wifi": ["wifi"], "devices": ["devices"], "latency": ["latency"], "speed": ["speed"],
    "full": ["wifi", "devices", "latency", "speed"],      # speed last: it saturates the line
}
STEP_TEXT = {
    "wifi": "Reading your Wi-Fi and nearby networks",
    "devices": "Looking for devices on your network",
    "latency": "Testing latency and packet loss",
    "speed": "Testing download and upload speed",
}


def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def os_name():
    s = platform.system()
    return {"Darwin": "macOS"}.get(s, s) + " " + (platform.mac_ver()[0] if s == "Darwin" else platform.release())


class Session:
    def __init__(self, offline=False):
        self.offline = offline
        self.lock = threading.Lock()
        self.data, self.times, self.errors, self.notes = {}, {}, {}, {}
        self.plan = None
        self.job = {"running": False, "task": None, "step": "", "pct": 0, "live": None}
        self.last_task = None

    # ---- running -------------------------------------------------------------------------
    def start(self, task):
        if task not in STEPS:
            raise ValueError("unknown task")
        with self.lock:
            if self.job["running"]:
                return False
            self.job = {"running": True, "task": task, "step": "Starting", "pct": 0, "live": None}
        threading.Thread(target=self._run, args=(task,), daemon=True).start()
        return True

    def run_blocking(self, task):
        if not self.start(task):
            return False
        while self.job["running"]:
            threading.Event().wait(0.2)
        return True

    def _set(self, **kw):
        with self.lock:
            self.job.update(kw)

    def _run(self, task):
        steps = STEPS[task]
        try:
            for i, s in enumerate(steps):
                self._set(step=STEP_TEXT[s], pct=round(100 * i / len(steps)), live=None)
                try:
                    getattr(self, "_do_" + s)(i, len(steps))
                    self.errors.pop(s, None)
                except Exception as e:                                  # one failed test must not stop the others
                    self.errors[s] = f"{type(e).__name__}: {e}"
        finally:
            with self.lock:
                self.last_task = task
                self.job = {"running": False, "task": None, "step": "", "pct": 100, "live": None}

    def _store(self, key, value, notes=None):
        with self.lock:
            self.data[key] = value
            self.times[key] = now_iso()
            self.notes[key] = notes or []

    # ---- individual tests ----------------------------------------------------------------
    def _ip(self):
        ip = self.data.get("ip")
        if not ip or not ip.get("gateway"):
            ip = backend().ipconfig()
            with self.lock:
                self.data["ip"] = ip
        return ip

    def _do_wifi(self, i, n):
        b = backend()
        res = b.wifi()
        ip = b.ipconfig()
        with self.lock:
            self.data["ip"] = ip
            self.data["channels"] = analysis.analyze_channels(res.get("link"), res.get("networks") or [])
        self._store("wifi", {"link": res.get("link"), "networks": res.get("networks") or [], "connected": res.get("connected")},
                    res.get("notes"))

    def _do_devices(self, i, n):
        ip = self._ip()
        if not ip.get("ip") or not ip.get("gateway"):
            raise RuntimeError("This computer is not connected to a network, so there is nothing to search.")
        res = discovery.discover(ip["ip"], ip["mask"], ip.get("gateway"), not self.offline)
        self._store("devices", {"devices": res["devices"], "subnet": res["subnet"]}, res["notes"])

    def _do_latency(self, i, n):
        ip = self._ip()
        res = latency.test(ip.get("gateway"))
        notes = []
        if not ip.get("gateway"):
            notes.append("The router's address could not be found, so only the internet was tested.")
        self._store("latency", res, notes)

    def _do_speed(self, i, n):
        base, span = 100 * i / n, 100 / n

        def on_tick(phase, mbps, frac):
            label = {"download": "Testing download speed", "upload": "Testing upload speed"}.get(phase, STEP_TEXT["speed"])
            f = {"idle": 0.0, "download": 0.5 * frac, "upload": 0.5 + 0.5 * frac}[phase]
            self._set(step=label, pct=round(base + span * f), live=None if mbps is None else round(mbps, 1))

        res = speed.run_test(on_tick)
        notes = ["Speed is measured with an HTTPS test against speed.cloudflare.com and uses roughly "
                 f"{res.get('mb_used', 0)} MB of data."] if not res.get("error") else []
        self._store("speed", res, notes)

    # ---- output ----------------------------------------------------------------------------
    def snapshot(self):
        with self.lock:
            d = {k: v for k, v in self.data.items()}
            times, errors, plan = dict(self.times), dict(self.errors), self.plan
            job = dict(self.job)
            notes = [n for k in ("wifi", "devices", "latency", "speed") for n in self.notes.get(k, [])]
        return {
            "version": __version__, "platform": os_name(), "generated": now_iso(), "job": job, "plan": plan,
            "view": health.build(d, plan), "wifi": d.get("wifi"), "ip": d.get("ip"), "channels": d.get("channels"),
            "latency": d.get("latency"), "speed": d.get("speed"), "devices": d.get("devices"),
            "times": times, "errors": errors, "notes": list(dict.fromkeys(notes)),
        }
