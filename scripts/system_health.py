#!/usr/bin/env python3
"""Problem 2.1: System Health Monitoring Script.

Checks CPU usage, memory usage, disk space and the top running processes on a
Linux system. Prints an ALERT to the console for every metric above its
threshold (default 80%) and exits 1 if any alert fired, else 0.

Usage:
    python3 scripts/system_health.py [--cpu 80] [--memory 80] [--disk 80] [--path /]

No third-party packages needed (reads /proc directly).
"""
import argparse
import shutil
import subprocess
import sys
import time


def cpu_percent(interval=0.5):
    """CPU utilisation % measured over a short interval from /proc/stat."""
    def snapshot():
        with open("/proc/stat") as f:
            return list(map(int, f.readline().split()[1:]))
    a = snapshot()
    time.sleep(interval)
    b = snapshot()
    idle_delta = b[3] - a[3]          # idle is the 4th field
    total_delta = sum(b) - sum(a)
    return 100 * (1 - idle_delta / total_delta) if total_delta else 0.0


def mem_percent():
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":", 1)
            info[key] = int(value.split()[0])
    return 100 * (1 - info["MemAvailable"] / info["MemTotal"])


def top_processes(count=5):
    out = subprocess.run(
        ["ps", "-eo", "pid,comm,%cpu,%mem", "--sort=-%cpu"],
        capture_output=True, text=True,
    ).stdout.splitlines()
    return out[: count + 1]  # header + rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, default=80, help="CPU alert threshold %%")
    parser.add_argument("--memory", type=float, default=80, help="Memory alert threshold %%")
    parser.add_argument("--disk", type=float, default=80, help="Disk alert threshold %%")
    parser.add_argument("--path", default="/", help="Filesystem path to check")
    args = parser.parse_args()

    cpu, mem = cpu_percent(), mem_percent()
    usage = shutil.disk_usage(args.path)
    disk_pct = 100 * usage.used / usage.total

    print(f"CPU: {cpu:.1f}%  Memory: {mem:.1f}%  Disk {args.path}: {disk_pct:.1f}%")
    print("Top processes by CPU:")
    for line in top_processes():
        print(" ", line)

    alerts = [
        f"ALERT: {name} {value:.1f}% exceeds threshold {limit:.0f}%"
        for name, value, limit in [
            ("CPU", cpu, args.cpu),
            ("Memory", mem, args.memory),
            ("Disk", disk_pct, args.disk),
        ]
        if value > limit
    ]
    print("\n".join(alerts) if alerts else "All metrics within thresholds.")
    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())
