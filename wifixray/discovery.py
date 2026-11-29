"""Local device discovery without spawning a process per address.

1. Send one tiny UDP packet (a NetBIOS name request) to every address on the local subnet.
   This forces the OS to ARP-resolve each address *and* makes many Windows PCs / printers
   answer with their name.
2. Read the OS ARP table (the list of hardware addresses that answered ARP).
3. Reverse-DNS the remaining addresses (home routers often know DHCP host names).
Read-only: nothing is changed on any device. Only private subnets of up to 1,022 hosts are scanned.
"""
import ipaddress
import queue
import re
import select
import socket
import threading
import time

from . import vendors
from .util import IS_LINUX, is_random_mac, norm_mac, run

_NBSTAT = (b"\x80\x01\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00" b"\x20" + b"CK" + b"A" * 30 + b"\x00" + b"\x00\x21\x00\x01")
_SUFFIX = re.compile(r"\.(local|lan|home|localdomain|home\.arpa|domain\.name)\.?$", re.I)


def parse_nbstat(data):
    """NetBIOS node-status reply -> workstation name (or None)."""
    try:
        if len(data) < 57:
            return None
        count = data[56]
        for k in range(count):
            e = data[57 + 18 * k: 57 + 18 * (k + 1)]
            if len(e) < 18:
                break
            flags = int.from_bytes(e[16:18], "big")
            if e[15] == 0 and not flags & 0x8000:            # type 0x00 = workstation, unique name
                name = e[:15].decode("ascii", "replace").strip()
                return name or None
    except (IndexError, ValueError):
        pass
    return None


_IP = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")
_MAC = re.compile(r"\b([0-9A-Fa-f]{1,2}(?:[:\-][0-9A-Fa-f]{1,2}){5})\b")


def parse_arp(text, net):
    """Text of `arp -a` / `arp -an` / /proc/net/arp -> {ip: MAC} for addresses inside `net`."""
    out = {}
    for line in text.splitlines():
        ip, mac = _IP.search(line), _MAC.search(line)
        if not ip or not mac:
            continue
        ip, mac = ip.group(1), norm_mac(mac.group(1))
        try:
            addr = ipaddress.ip_address(ip)
        except ValueError:
            continue
        if not mac or mac in ("FF:FF:FF:FF:FF:FF", "00:00:00:00:00:00") or addr not in net \
                or addr in (net.network_address, net.broadcast_address):
            continue
        out[ip] = mac
    return out


def _arp_table(net):
    if IS_LINUX:
        try:
            with open("/proc/net/arp", encoding="ascii", errors="replace") as f:
                text = f.read()
            # columns: IP, HW type, Flags, HW address, Mask, Device. Flags 0x0 = incomplete entry.
            text = "\n".join(l for l in text.splitlines()[1:] if len(l.split()) >= 4 and l.split()[2] != "0x0")
            return parse_arp(text, net)
        except OSError:
            pass
    return parse_arp(run(["arp", "-a"]) or run(["arp", "-an"]), net)


def _reverse_dns(ips, seconds=4.0):
    todo, names = queue.Queue(), {}
    for ip in ips:
        todo.put(ip)

    def worker():
        while True:
            try:
                ip = todo.get_nowait()
            except queue.Empty:
                return
            try:
                n = socket.gethostbyaddr(ip)[0]
                if n and not re.match(r"^[\d.]+$", n):
                    names[ip] = _SUFFIX.sub("", n)
            except OSError:
                pass

    ts = [threading.Thread(target=worker, daemon=True) for _ in range(min(12, max(1, len(ips))))]
    for t in ts:
        t.start()
    end = time.time() + seconds
    for t in ts:
        t.join(max(0.0, end - time.time()))
    return dict(names)


def _sweep(hosts):
    """Fire the NetBIOS query at every host; collect any names that come back."""
    names = {}
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setblocking(False)
    try:
        for rnd in range(2):                                   # 2nd pass catches hosts whose ARP was slow
            for h in hosts:
                try:
                    s.sendto(_NBSTAT, (h, 137))
                except OSError:
                    pass
            end = time.time() + 1.2
            while time.time() < end:
                r, _, _ = select.select([s], [], [], 0.2)
                if not r:
                    continue
                try:
                    data, addr = s.recvfrom(1024)
                except OSError:                      # Windows raises ConnectionReset after an ICMP "unreachable"
                    continue
                n = parse_nbstat(data)
                if n:
                    names[addr[0]] = n
    finally:
        s.close()
    return names


def discover(ip, mask, gateway, download_vendors=True):
    """Return {"devices": [...], "notes": [...], "subnet": str|None}."""
    notes = []
    try:
        net = ipaddress.ip_network(f"{ip}/{mask}", strict=False)
    except (ValueError, TypeError):
        return {"devices": [], "subnet": None, "notes": ["Could not work out the local network address."]}
    if not net.is_private:
        return {"devices": [], "subnet": str(net), "notes": ["This computer has a public address, so the device search was skipped."]}
    if net.num_addresses > 1024:
        net = ipaddress.ip_network(f"{ip}/22", strict=False)
        notes.append(f"Your network is larger than a home network, so only {net} was searched.")
    hosts = [str(h) for h in net.hosts() if str(h) != ip]
    nb = _sweep(hosts)
    arp = _arp_table(net)
    ips = sorted(set(arp) | set(nb) - {ip}, key=lambda x: tuple(int(p) for p in x.split(".")))
    ips = [i for i in ips if i != ip]
    dns = _reverse_dns([i for i in ips if i not in nb and i != gateway])
    macs = {i: arp.get(i) for i in ips}
    maker = vendors.lookup([m for m in macs.values() if m and not is_random_mac(m)], download_vendors)
    devices = []
    for i in ips:
        mac = macs.get(i)
        devices.append({"ip": i, "mac": mac, "name": nb.get(i) or dns.get(i), "vendor": maker.get(mac) if mac else None,
                        "random_mac": bool(mac and is_random_mac(mac)), "gateway": i == gateway, "me": False})
    devices.append({"ip": ip, "mac": None, "name": socket.gethostname(), "vendor": None, "random_mac": False,
                    "gateway": False, "me": True})
    devices.sort(key=lambda d: (not d["gateway"], not d["me"], tuple(int(p) for p in d["ip"].split("."))))
    if not download_vendors and not vendors.os.path.exists(vendors.CACHE):
        notes.append("Device makers were not looked up (offline mode).")
    notes.append("Sleeping phones and devices that ignore network probes may not appear, so the count can be low.")
    return {"devices": devices, "subnet": str(net), "notes": notes}
