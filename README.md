# WiFi X-Ray

A small, read-only Wi-Fi checker. One click gives you a 0-100 health score, plain-language advice,
and technical details if you want them. Python standard library only; no Electron, no packages.

## Run

Needs Python 3.9+ (Windows, macOS or Linux). From this folder:

    python -m wifixray            # opens http://127.0.0.1:8765 in your browser
    pip install .                 # optional: adds a `wifixray` command

Windows: double-click `run_windows.bat`.

Nothing is measured until you click **Run full check** (or a card's **Run** link).

Other options: `--demo` (sample data), `--report out.html` (one full check, save report, exit),
`--plan 300` (your plan's Mbps), `--offline` (never download the device-maker list), `--no-browser`, `--port N`.

## Look

The default theme is animated sci-fi: a boot screen, a ring gauge that counts up to your score, a radar
that plots nearby networks (closer to the centre = stronger signal) and devices, and a live speed trace
during the test. Only GPU-friendly properties (transform, opacity) are animated, and nothing animates
the network: scanning still happens only when you click.

* **Theme** in the top bar switches to the plain "Clean" look.
* **Effects** turns every animation off (also automatic if your system asks for reduced motion).

## What it measures

| Check | How |
| --- | --- |
| Wi-Fi link (SSID, signal, band, channel, width, link speed, security) | `netsh` (Windows), `iw`/`nmcli` (Linux), `system_profiler` (macOS) |
| Nearby networks | same tools; Windows is asked for a fresh scan first |
| Channel congestion | frequency-overlap maths: loud neighbours = 3 points, audible = 1, faint = 0 |
| Devices | one UDP packet per address (no process per address), then the ARP table and reverse DNS |
| Latency, jitter, packet loss | system `ping` to your router and to 1.1.1.1, run in parallel |
| Speed, lag under load | HTTPS transfers to speed.cloudflare.com, 6 s down + 5 s up, with data caps |

**Health score** = weighted average of the checks that ran: signal 20, speed 20, packet loss 15, channel 15,
latency 10, lag under load 10, security 10. A partial scan still scores and says so.
An open or WEP network is capped at 59. Labels: 90+ Excellent, 75+ Good, 60+ Fair, 40+ Poor, below Bad.
It is this tool's own summary number, not a standard. The page shows the breakdown.

## Safety and privacy

* Read-only: no cracking, deauth, injection, exploitation or credential collection. It never changes a setting.
* The page is served on 127.0.0.1 only. Scans need a per-run token and a matching Host header, so other
  websites cannot trigger them. Network names are escaped before display.
* Internet traffic: the speed test (speed.cloudflare.com), pings to 1.1.1.1, and a one-time download of the
  public Wireshark device-maker list to `~/.wifixray/` (skip with `--offline`).
* Saved reports contain names and addresses. Use "Hide names and addresses" before sharing a screenshot.
* Scan only networks you own or manage.

## Layout

    wifixray/
      __main__.py     command line
      app.py          local web server (GET state, POST run)
      core.py         session: runs one test job at a time, in a worker thread
      analysis.py     channel overlap, interference, best channel
      health.py       score, cards, recommendations
      latency.py  speed.py  discovery.py  vendors.py
      platforms/      windows.py  macos.py  linux.py  (each: wifi() and ipconfig())
      ui/index.html   the whole page (both themes): inline CSS and JS, no external files
      report.py       renders the same page as a saved report
      demo.py         sample data for --demo
    tests/            python -m unittest discover -s tests

To support another OS, add a module in `platforms/` with `wifi()` and `ipconfig()` returning the dicts
described in `platforms/__init__.py`.

## Known limitations

* **Windows code has only been tested against sample command output, not on a live PC.** Please report problems.
* Windows `netsh` labels are read in English. Other display languages cannot be parsed (the app says so).
  Addresses, ping and speed work in any language.
* Windows does not report channel width; it is assumed from the Wi-Fi standard (shown as "assumed").
* Windows 11 24H2 needs Location services on for Wi-Fi scans. Windows only reports Channel Utilization on some drivers.
* macOS hides network names from command-line tools, so neighbours are anonymous and "your network" is matched by channel and signal.
* Device discovery cannot see sleeping phones or hosts that ignore probes; names depend on NetBIOS / the router's DNS.
  Phones with randomised hardware addresses show no maker.
* Interference counts overlap and loudness; it cannot see how busy a neighbour is.
* Speed uses Python threads, so very fast links (about 500 Mbps and up) may read low. Use a dedicated tool for gigabit lines.
* Only the Wi-Fi connection this computer is on is rated. Wired connections show "not connected to Wi-Fi".
