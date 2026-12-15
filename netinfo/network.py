"""Network information collectors used by the desktop application."""

from __future__ import annotations

import re
import socket
import subprocess
from collections.abc import Callable
from typing import Any

import requests

from .commands import run_command
from .models import NetworkSnapshot

CommandRunner = Callable[..., subprocess.CompletedProcess[str]]


def get_ip_address(
    hostname_getter: Callable[[], str] = socket.gethostname,
    resolver: Callable[[str], str] = socket.gethostbyname,
) -> str:
    """Return the IPv4 address resolved for the local host name."""

    try:
        return resolver(hostname_getter())
    except Exception as exc:
        return f"Error: {exc}"


def parse_gateway_output(output: str) -> str:
    """Extract the first IPv4 default gateway from English `ipconfig` output."""

    match = re.search(r"Default Gateway[. ]*: *([\d.]+)", output)
    return match.group(1) if match else "Not Found"


def get_gateway(command_runner: CommandRunner = run_command) -> str:
    """Return the Windows default gateway reported by `ipconfig`."""

    try:
        result = command_runner(["ipconfig"], timeout=10)
        return parse_gateway_output(result.stdout)
    except Exception as exc:
        return f"Error: {exc}"


def get_public_ip(http_get: Callable[..., Any] = requests.get) -> str:
    """Return the public address reported by api.ipify.org."""

    try:
        response = http_get("https://api.ipify.org", timeout=5)
        return response.text
    except Exception as exc:
        return f"Error: {exc}"


def ping_test(
    host: str = "8.8.8.8",
    command_runner: CommandRunner = run_command,
) -> str:
    """Run the original four-request Windows ping test."""

    try:
        result = command_runner(["ping", "-n", "4", host], timeout=15)
        return result.stdout
    except Exception as exc:
        return f"Error: {exc}"


def parse_bandwidth_output(output: str) -> str:
    """Return the first data row from PowerShell's adapter CSV output."""

    lines = output.strip().splitlines()
    if len(lines) >= 2:
        return lines[1].replace('"', "")
    return "Unknown"


def get_bandwidth(command_runner: CommandRunner = run_command) -> str:
    """Return the name and link speed of the first active Windows adapter."""

    powershell_command = (
        "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | "
        "Select-Object -First 1 Name,LinkSpeed | "
        "ConvertTo-Csv -NoTypeInformation"
    )
    try:
        result = command_runner(
            ["powershell", "-NoProfile", "-Command", powershell_command],
            timeout=10,
        )
        return parse_bandwidth_output(result.stdout)
    except Exception as exc:
        return f"Error: {exc}"


def collect_network_snapshot() -> NetworkSnapshot:
    """Collect all values shown in the Network Information panel."""

    return NetworkSnapshot(
        ip_address=get_ip_address(),
        gateway=get_gateway(),
        public_ip=get_public_ip(),
        link_speed=get_bandwidth(),
    )
