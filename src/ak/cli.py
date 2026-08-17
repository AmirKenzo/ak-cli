"""Command-line entry point: argparse subcommands plus an interactive menu."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Callable

from rich.console import Console
from rich.panel import Panel

from ak import commands

console = Console()


@dataclass(frozen=True)
class Command:
    key: str
    label: str
    run: Callable[[argparse.Namespace], None]
    configure: Callable[[argparse.ArgumentParser], None] | None = None
    prompt: Callable[[], dict] | None = None


def _prompt_process_list() -> dict:
    raw = input("Limit [10]: ").strip()
    return {"limit": int(raw) if raw else 10}


def _prompt_port_check() -> dict:
    host = input("Host: ").strip()
    raw_port = input("Port: ").strip()
    return {"host": host, "port": int(raw_port)}


COMMANDS: list[Command] = [
    Command("system-info", "System Info", lambda args: commands.system_info()),
    Command("disk-usage", "Disk Usage", lambda args: commands.disk_usage()),
    Command("network-info", "Network Info", lambda args: commands.network_info()),
    Command("memory-info", "Memory Info", lambda args: commands.memory_info()),
    Command("cpu-info", "CPU Info", lambda args: commands.cpu_info()),
    Command(
        "process-list",
        "Top Processes",
        lambda args: commands.process_list(limit=args.limit),
        configure=lambda p: p.add_argument(
            "--limit", type=int, default=10, help="Number of processes to show"
        ),
        prompt=_prompt_process_list,
    ),
    Command("uptime", "Uptime", lambda args: commands.uptime()),
    Command("users", "Logged-in Users", lambda args: commands.logged_in_users()),
    Command(
        "port-check",
        "Port Check",
        lambda args: commands.port_check(args.host, args.port),
        configure=lambda p: (
            p.add_argument("host", help="Host or IP to check"),
            p.add_argument("port", type=int, help="TCP port to check"),
        ),
        prompt=_prompt_port_check,
    ),
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ak", description="AK - Simple server management CLI"
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("menu", help="Launch the interactive menu")

    for cmd in COMMANDS:
        sub = subparsers.add_parser(cmd.key, help=cmd.label)
        if cmd.configure is not None:
            cmd.configure(sub)
        sub.set_defaults(func=cmd.run)

    return parser


def menu() -> None:
    console.print(
        Panel.fit("[bold cyan]AK CLI[/bold cyan]\nSimple Server Management Tool")
    )

    while True:
        console.print("\n[bold]Select an option:[/bold]")
        for i, cmd in enumerate(COMMANDS, start=1):
            console.print(f"{i}. {cmd.label}")
        console.print(f"{len(COMMANDS) + 1}. Exit")

        choice = input("\n> ").strip()

        if choice == str(len(COMMANDS) + 1):
            console.print("[green]Goodbye![/green]")
            break

        try:
            index = int(choice) - 1
            if index < 0 or index >= len(COMMANDS):
                raise ValueError
        except ValueError:
            console.print("[red]Invalid option.[/red]")
            continue

        cmd = COMMANDS[index]
        try:
            kwargs = cmd.prompt() if cmd.prompt is not None else {}
            args = argparse.Namespace(**kwargs)
            cmd.run(args)
        except (ValueError, KeyboardInterrupt):
            console.print("[red]Invalid input.[/red]")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None or args.command == "menu":
        menu()
        return

    args.func(args)


if __name__ == "__main__":
    main()
