#!/usr/bin/env python3
"""System information collector. Zero dependencies."""
import os, sys, platform, socket, time

def basic():
    return {
        "hostname": socket.gethostname(),
        "platform": platform.system(),
        "platform_release": platform.release(),
        "platform_version": platform.version(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "python_impl": platform.python_implementation(),
    }

def cpu():
    count = os.cpu_count() or 0
    info = {"count": count}
    try:
        with open("/proc/loadavg") as f:
            parts = f.read().split()
            info["load_1m"] = float(parts[0])
            info["load_5m"] = float(parts[1])
            info["load_15m"] = float(parts[2])
    except:
        try:
            load = os.getloadavg()
            info["load_1m"] = load[0]
            info["load_5m"] = load[1]
            info["load_15m"] = load[2]
        except: pass
    return info

def memory():
    try:
        with open("/proc/meminfo") as f:
            data = {}
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    key = parts[0].strip()
                    val = int(parts[1].strip().split()[0]) * 1024
                    data[key] = val
            return {"total": data.get("MemTotal", 0), "free": data.get("MemFree", 0),
                    "available": data.get("MemAvailable", 0)}
    except:
        return {"note": "memory info not available on this platform"}

def disk(path="/"):
    try:
        stat = os.statvfs(path)
        total = stat.f_frsize * stat.f_blocks
        free = stat.f_frsize * stat.f_bavail
        used = total - free
        return {"total": total, "used": used, "free": free,
                "percent": round(used/total*100, 1) if total else 0}
    except:
        return {}

def network():
    info = {"hostname": socket.gethostname()}
    try: info["fqdn"] = socket.getfqdn()
    except: pass
    try: info["ip"] = socket.gethostbyname(socket.gethostname())
    except: pass
    return info

def uptime():
    try:
        with open("/proc/uptime") as f:
            return float(f.read().split()[0])
    except:
        return None

def _fmt_size(n):
    for u in ("B","KB","MB","GB","TB"):
        if n < 1024: return f"{n:.1f} {u}"
        n /= 1024

def summary():
    b = basic(); c = cpu(); d = disk("/")
    lines = [
        f"Host: {b['hostname']} ({b['platform']} {b['platform_release']})",
        f"Arch: {b['architecture']} | Python: {b['python_version']}",
        f"CPUs: {c['count']} | Load: {c.get('load_1m','?')}",
    ]
    if d:
        lines.append(f"Disk: {_fmt_size(d['used'])} / {_fmt_size(d['total'])} ({d['percent']}%)")
    return "\n".join(lines)

if __name__ == "__main__":
    print(summary())
