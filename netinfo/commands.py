"""Safe boundary for operating-system command execution."""

from __future__ import annotations

import subprocess
from collections.abc import Sequence


def run_command(
    args: Sequence[str],
    *,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a command without a shell and capture its text output."""

    return subprocess.run(
        list(args),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
