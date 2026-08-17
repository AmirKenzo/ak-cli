"""Server management commands: each function prints its result via rich."""

from __future__ import annotations

import platform
import socket
import time
from datetime import datetime, timedelta

import psutil
from rich.console import Console
from rich.table import Table

console = Console()


def system_info() -> None:
    table = Table(title="System Information")
    table.add_column("Item")
    table.add_column("Value")

    table.add_row("OS", platform.system())
    table.add_row("OS Version", platform.version())
    table.add_row("Architecture", platform.machine())
    table.add_row("Python", platform.python_version())
    table.add_row("Hostname", socket.gethostname())

    console.print(table)


def disk_usage() -> None:
    table = Table(title="Disk Usage")
    table.add_column("Mount")
    table.add_column("Total")
    table.add_column("Used")
    table.add_column("Free")
    table.add_column("Used %")

    gb = 1024**3

    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue

        table.add_row(
            part.mountpoint,
            f"{usage.total / gb:.2f} GB",
            f"{usage.used / gb:.2f} GB",
            f"{usage.free / gb:.2f} GB",
            f"{usage.percent:.1f}%",
        )

    console.print(table)


def network_info() -> None:
    table = Table(title="Network Information")
    table.add_column("Interface")
    table.add_column("Address")

    for iface, addrs in psutil.net_if_addrs().items():
        for addr in addrs:
            if addr.family == socket.AF_INET:
                table.add_row(iface, addr.address)

    console.print(table)


def memory_info() -> None:
    table = Table(title="Memory Usage")
    table.add_column("Item")
    table.add_column("Value")

    gb = 1024**3
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()

    table.add_row("Total RAM", f"{vm.total / gb:.2f} GB")
    table.add_row("Used RAM", f"{vm.used / gb:.2f} GB")
    table.add_row("Free RAM", f"{vm.available / gb:.2f} GB")
    table.add_row("RAM Used %", f"{vm.percent:.1f}%")
    table.add_row("Total Swap", f"{swap.total / gb:.2f} GB")
    table.add_row("Used Swap", f"{swap.used / gb:.2f} GB")

    console.print(table)


def cpu_info() -> None:
    table = Table(title="CPU Information")
    table.add_column("Item")
    table.add_column("Value")

    freq = psutil.cpu_freq()

    table.add_row("Physical Cores", str(psutil.cpu_count(logical=False)))
    table.add_row("Logical Cores", str(psutil.cpu_count(logical=True)))
    table.add_row("Current Usage", f"{psutil.cpu_percent(interval=1):.1f}%")
    if freq is not None:
        table.add_row("Current Frequency", f"{freq.current:.0f} MHz")

    console.print(table)


def process_list(limit: int = 10) -> None:
    table = Table(title=f"Top {limit} Processes by Memory")
    table.add_column("PID")
    table.add_column("Name")
    table.add_column("CPU %")
    table.add_column("Memory %")

    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    procs.sort(key=lambda p: p["memory_percent"] or 0.0, reverse=True)

    for info in procs[:limit]:
        table.add_row(
            str(info["pid"]),
            info["name"] or "-",
            f"{info['cpu_percent'] or 0.0:.1f}",
            f"{info['memory_percent'] or 0.0:.1f}",
        )

    console.print(table)


def uptime() -> None:
    boot_ts = psutil.boot_time()
    boot_dt = datetime.fromtimestamp(boot_ts)
    delta = timedelta(seconds=time.time() - boot_ts)

    table = Table(title="System Uptime")
    table.add_column("Item")
    table.add_column("Value")

    table.add_row("Boot Time", boot_dt.strftime("%Y-%m-%d %H:%M:%S"))
    table.add_row("Uptime", str(delta).split(".")[0])

    console.print(table)


def logged_in_users() -> None:
    table = Table(title="Logged-in Users")
    table.add_column("User")
    table.add_column("Terminal")
    table.add_column("Host")
    table.add_column("Started")

    for user in psutil.users():
        started = datetime.fromtimestamp(user.started).strftime("%Y-%m-%d %H:%M:%S")
        table.add_row(user.name, user.terminal or "-", user.host or "-", started)

    console.print(table)


def port_check(host: str, port: int, timeout: float = 3.0) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))

    if result == 0:
        console.print(f"[green]{host}:{port} is OPEN[/green]")
    else:
        console.print(f"[red]{host}:{port} is CLOSED or unreachable[/red]")
