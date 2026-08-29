"""Raccolta metriche di sistema per la dashboard health-debian."""
import re
import subprocess
import time

import psutil

LAN_IFACE = "enp1s0"
WIFI_IFACE = "wlo1"
DISK_MOUNT = "/"

_prev_net = None  # (timestamp, {iface: (bytes_sent, bytes_recv)})


def get_ram():
    vm = psutil.virtual_memory()
    return {
        "used_gb": round((vm.total - vm.available) / 2**30, 2),
        "total_gb": round(vm.total / 2**30, 2),
        "percent": vm.percent,
    }


def get_cpu_percent():
    return psutil.cpu_percent(interval=None)


def _parse_sensors_fallback():
    try:
        out = subprocess.run(
            ["sensors"], capture_output=True, text=True, timeout=2
        ).stdout
    except (subprocess.SubprocessError, FileNotFoundError, OSError):
        return None
    match = re.search(r"(?:Package id 0|Tctl|Composite):\s*\+?([\d.]+)°?C", out)
    return float(match.group(1)) if match else None


def get_cpu_temp():
    temps = psutil.sensors_temperatures()
    for label in ("coretemp", "k10temp", "cpu_thermal"):
        entries = temps.get(label)
        if entries:
            return entries[0].current
    return _parse_sensors_fallback()


def _net_snapshot():
    counters = psutil.net_io_counters(pernic=True)
    return {
        iface: (c.bytes_sent, c.bytes_recv)
        for iface, c in counters.items()
        if iface in (LAN_IFACE, WIFI_IFACE)
    }


def get_net_rates():
    global _prev_net
    now = time.monotonic()
    current = _net_snapshot()

    rates = {LAN_IFACE: 0.0, WIFI_IFACE: 0.0}
    if _prev_net is not None:
        prev_ts, prev_snapshot = _prev_net
        elapsed = max(now - prev_ts, 1e-6)
        for iface in rates:
            if iface in current and iface in prev_snapshot:
                sent_prev, recv_prev = prev_snapshot[iface]
                sent_now, recv_now = current[iface]
                delta = (sent_now - sent_prev) + (recv_now - recv_prev)
                rates[iface] = max(delta, 0) / elapsed

    _prev_net = (now, current)
    return {
        "lan_bytes_per_s": round(rates[LAN_IFACE], 1),
        "wifi_bytes_per_s": round(rates[WIFI_IFACE], 1),
    }


def get_disk_usage():
    du = psutil.disk_usage(DISK_MOUNT)
    return {
        "mount": DISK_MOUNT,
        "used_gb": round(du.used / 2**30, 2),
        "total_gb": round(du.total / 2**30, 2),
        "percent": du.percent,
    }


def get_load_avg():
    load1, load5, load15 = psutil.getloadavg()
    return {
        "load1": round(load1, 2),
        "load5": round(load5, 2),
        "load15": round(load15, 2),
    }


def get_swap():
    sm = psutil.swap_memory()
    return {
        "used_gb": round(sm.used / 2**30, 2),
        "total_gb": round(sm.total / 2**30, 2),
        "percent": sm.percent,
    }


def get_uptime_seconds():
    return time.time() - psutil.boot_time()


def get_all_stats():
    return {
        "ram": get_ram(),
        "cpu_percent": get_cpu_percent(),
        "cpu_count": psutil.cpu_count(logical=True),
        "cpu_temp": get_cpu_temp(),
        "net": get_net_rates(),
        "disk": get_disk_usage(),
        "load": get_load_avg(),
        "swap": get_swap(),
        "uptime_seconds": round(get_uptime_seconds()),
    }
