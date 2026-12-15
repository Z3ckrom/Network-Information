"""Tkinter user interface for Network Information Pro."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from .lldp import get_lldp_info
from .models import NetworkSnapshot
from .network import collect_network_snapshot, ping_test

APP_TITLE = "Network Information Pro"


class NetworkTester:
    """Display network data and coordinate background network operations."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1000x700")
        self.build_ui()

    def build_ui(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass

        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")
        ttk.Label(
            top,
            text=APP_TITLE,
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")

        cards = ttk.LabelFrame(self.root, text="Network Information", padding=10)
        cards.pack(fill="x", padx=10, pady=10)

        self.ip_var = tk.StringVar(value="-")
        self.gateway_var = tk.StringVar(value="-")
        self.public_var = tk.StringVar(value="-")
        self.speed_var = tk.StringVar(value="-")
        fields = (
            ("IP Address", self.ip_var),
            ("Gateway", self.gateway_var),
            ("Public IP", self.public_var),
            ("Link Speed", self.speed_var),
        )
        for row, (label, variable) in enumerate(fields):
            ttk.Label(
                cards,
                text=f"{label}:",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Label(cards, textvariable=variable).grid(
                row=row,
                column=1,
                sticky="w",
                padx=10,
            )

        lldp_frame = ttk.LabelFrame(
            self.root,
            text="LLDP Connections",
            padding=10,
        )
        lldp_frame.pack(fill="x", padx=10, pady=5)
        self.lldp_tree = ttk.Treeview(
            lldp_frame,
            columns=("Interface", "Switch", "Port"),
            show="headings",
            height=8,
        )
        self.lldp_tree.heading("Interface", text="Interface")
        self.lldp_tree.heading("Switch", text="Switch")
        self.lldp_tree.heading("Port", text="Port")
        self.lldp_tree.column("Interface", width=250, anchor="w")
        self.lldp_tree.column("Switch", width=180, anchor="w")
        self.lldp_tree.column("Port", width=100, anchor="center")
        self.lldp_tree.pack(fill="both", expand=True)

        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=10)
        ttk.Button(buttons, text="Refresh", command=self.refresh).pack(
            side="left",
            padx=5,
        )
        ttk.Button(
            buttons,
            text="Ping Google DNS",
            command=self.run_ping,
        ).pack(side="left", padx=5)
        ttk.Button(
            buttons,
            text="Pulse Cable",
            command=self.pulse_cable,
        ).pack(side="left", padx=5)

        log_frame = ttk.LabelFrame(self.root, text="Activity Log", padding=5)
        log_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.log = tk.Text(log_frame, height=20)
        self.log.pack(fill="both", expand=True)

    def write_log(self, text: str) -> None:
        def write() -> None:
            self.log.insert(tk.END, f"{text}\n")
            self.log.see(tk.END)

        self.root.after(0, write)

    def refresh(self) -> None:
        threading.Thread(target=self._refresh_worker, daemon=True).start()

    def _refresh_worker(self) -> None:
        snapshot = collect_network_snapshot()
        results = get_lldp_info()
        self.root.after(0, self._apply_refresh, snapshot, results)

    def _apply_refresh(
        self,
        snapshot: NetworkSnapshot,
        results: list[dict[str, str]],
    ) -> None:
        self.ip_var.set(snapshot.ip_address)
        self.gateway_var.set(snapshot.gateway)
        self.public_var.set(snapshot.public_ip)
        self.speed_var.set(snapshot.link_speed)
        self.update_lldp_tree(results)
        self.write_log("Network information refreshed")

    def update_lldp_tree(self, results: list[dict[str, str]]) -> None:
        self.lldp_tree.delete(*self.lldp_tree.get_children())
        if results:
            for device in results:
                self.lldp_tree.insert(
                    "",
                    "end",
                    values=(
                        device["interface"],
                        device["switch"],
                        device["port"],
                    ),
                )
            self.write_log(f"LLDP discovered on {len(results)} interface(s)")
        else:
            self.lldp_tree.insert(
                "",
                "end",
                values=("-", "No LLDP Detected", "-"),
            )
            self.write_log("No LLDP packets detected on any interface")

    def run_ping(self) -> None:
        threading.Thread(target=self._ping_worker, daemon=True).start()

    def _ping_worker(self) -> None:
        self.write_log(ping_test())

    def pulse_cable(self) -> None:
        messagebox.showinfo(
            "Not Implemented",
            "Cable pulse feature requires vendor-specific hardware support.",
        )
