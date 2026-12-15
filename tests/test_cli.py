from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "command",
    [
        [sys.executable, "NETINFO.py", "--help"],
        [sys.executable, "NETINFO.txt", "--help"],
        [sys.executable, "-m", "netinfo", "--help"],
    ],
)
def test_launchers_show_help_without_importing_gui(command: list[str]) -> None:
    completed = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert completed.returncode == 0
    assert "Display Windows network information" in completed.stdout
