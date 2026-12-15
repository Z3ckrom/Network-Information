"""Command-line startup for Network Information Pro."""

from __future__ import annotations

import argparse
import ctypes
import sys
from collections.abc import Sequence

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="network-info-pro",
        description="Display Windows network information and discover LLDP neighbors.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--show-console",
        action="store_true",
        help="Keep the console visible while the graphical application runs.",
    )
    return parser


def hide_windows_console() -> None:
    """Hide the console as the original script did when the GUI launches."""

    if not sys.platform.startswith("win"):
        return
    try:
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32
        user32.ShowWindow(kernel32.GetConsoleWindow(), 0)
    except (AttributeError, OSError):
        pass


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.show_console:
        hide_windows_console()

    import tkinter as tk

    from .app import NetworkTester

    root = tk.Tk()
    NetworkTester(root)
    root.mainloop()
    return 0
