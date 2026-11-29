"""Command line entry point:  python -m wifixray"""
import argparse
import sys

from . import __version__, report
from .core import Session


def main(argv=None):
    ap = argparse.ArgumentParser(prog="wifixray", description="WiFi X-Ray: a lightweight, read-only Wi-Fi diagnostic tool.")
    ap.add_argument("--port", type=int, default=8765, help="local port for the page (default 8765, 0 = any free port)")
    ap.add_argument("--no-browser", action="store_true", help="do not open the browser automatically")
    ap.add_argument("--offline", action="store_true", help="never download the device-maker list")
    ap.add_argument("--plan", type=float, help="your internet plan's download speed in Mbps (optional, sharpens the score)")
    ap.add_argument("--report", metavar="FILE.html", help="run one full check now, save an HTML report, and exit (no server)")
    ap.add_argument("--demo", action="store_true", help="use made-up sample data (no scanning)")
    ap.add_argument("--version", action="version", version=f"WiFi X-Ray {__version__}")
    a = ap.parse_args(argv)

    if a.demo:
        from .demo import DemoSession
        s = DemoSession()
    else:
        s = Session(offline=a.offline)
    s.plan = a.plan

    if a.report:
        print("Running a full check (about 40 seconds)...", flush=True)
        s.run_blocking("full")
        snap = s.snapshot()
        with open(a.report, "w", encoding="utf-8") as f:
            f.write(report.render({"token": None, "report": snap}))
        v = snap["view"]
        print(f"Wi-Fi Health: {v['score']}/100 - {v['label']}" if v["score"] is not None else "No score (is this computer on Wi-Fi?)")
        for k, e in snap["errors"].items():
            print(f"  {k} failed: {e}")
        print(f"Report saved to {a.report}")
        return 0

    from .app import serve
    serve(a.port, not a.no_browser, a.offline, s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
