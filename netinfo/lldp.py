"""LLDP discovery and Scapy integration."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any, Protocol

from .models import LLDPConnection

NO_LLDP = "No LLDP Detected"
SKIPPED_ADAPTER_TERMS = (
    "loopback",
    "vmware",
    "hyper-v",
    "virtual",
    "vpn",
    "wireless",
    "wi-fi",
    "miniport",
    "6to4",
    "ip-https",
    "isatap",
    "teredo",
)


class ScapyUnavailableError(RuntimeError):
    """Raised when Scapy's Windows LLDP dependencies cannot be loaded."""


class LLDPBackend(Protocol):
    """Minimal interface needed by the discovery algorithm."""

    def interfaces(self) -> Iterable[dict[str, Any]]: ...

    def sniff(
        self,
        *,
        iface: str,
        timeout: float,
        prn: Callable[[Any], None],
    ) -> None: ...


class ScapyBackend:
    """Production LLDP backend backed by Scapy and Npcap."""

    def __init__(self) -> None:
        try:
            import scapy
            from scapy.all import sniff
            from scapy.arch.windows import get_windows_if_list
            from scapy.contrib.lldp import LLDPDUPortID, LLDPDUSystemName  # noqa: F401
        except Exception as exc:
            raise ScapyUnavailableError(str(exc)) from exc

        self.version = getattr(scapy, "__version__", "unknown")
        self._sniff = sniff
        self._get_windows_if_list = get_windows_if_list

    def interfaces(self) -> Iterable[dict[str, Any]]:
        return self._get_windows_if_list()

    def sniff(
        self,
        *,
        iface: str,
        timeout: float,
        prn: Callable[[Any], None],
    ) -> None:
        self._sniff(
            iface=iface,
            filter="ether proto 0x88cc",
            timeout=timeout,
            store=False,
            prn=prn,
        )


def should_skip_interface(description: str) -> bool:
    """Match the original physical-Ethernet adapter filter."""

    lowered = description.lower()
    return any(term in lowered for term in SKIPPED_ADAPTER_TERMS)


def _decode_text(value: Any) -> str:
    if isinstance(value, bytes):
        return value.decode(errors="ignore")
    return str(value)


def decode_lldp_packet(packet: Any) -> tuple[str | None, str | None]:
    """Traverse a Scapy payload chain and return `(switch, port)`."""

    switch: str | None = None
    port: str | None = None
    current = packet
    seen: set[int] = set()

    while current is not None and id(current) not in seen:
        seen.add(id(current))
        class_name = current.__class__.__name__
        if class_name == "LLDPDUPortID" and hasattr(current, "id"):
            port = _decode_text(current.id)
        elif class_name == "LLDPDUSystemName" and hasattr(current, "system_name"):
            switch = _decode_text(current.system_name)

        payload = getattr(current, "payload", None)
        payload_class = getattr(payload, "__class__", type(None)).__name__
        if payload is current or payload_class == "NoPayload":
            break
        current = payload

    return switch, port


def discover_lldp(
    backend: LLDPBackend | None = None,
    *,
    timeout: float = 3,
    output: Callable[[str], None] = print,
) -> list[LLDPConnection]:
    """Listen for LLDP on eligible interfaces and return complete discoveries."""

    if backend is None:
        try:
            backend = ScapyBackend()
            output(f"Scapy: {backend.version}")
            output("sniff import OK")
            output("LLDP import OK")
        except ScapyUnavailableError as exc:
            output(f"IMPORT FAILURE: {exc!r}")
            return []

    results: list[LLDPConnection] = []

    for interface in backend.interfaces():
        name = str(interface.get("name", ""))
        description = str(interface.get("description", ""))

        output("=" * 60)
        output("INTERFACE")
        output(f"Name        : {name}")
        output(f"Description : {description}")
        output("=" * 60)

        if should_skip_interface(description):
            output(f"Skipping: {description}")
            continue

        data = {"switch": NO_LLDP, "port": NO_LLDP}

        def process(packet: Any) -> None:
            try:
                output(f"LLDP RECEIVED ON {name}")
                switch, port = decode_lldp_packet(packet)
                if port is not None:
                    data["port"] = port
                    output(f"PORT FOUND: {port}")
                if switch is not None:
                    data["switch"] = switch
                    output(f"SWITCH FOUND: {switch}")
            except Exception as exc:
                output(f"PROCESS ERROR: {exc}")

        try:
            output(f"Listening on {name}")
            backend.sniff(iface=name, timeout=timeout, prn=process)
            if data["port"] != NO_LLDP and data["switch"] != NO_LLDP:
                connection = LLDPConnection(
                    interface=name,
                    description=description,
                    switch=data["switch"],
                    port=data["port"],
                )
                results.append(connection)
                output("")
                output("LLDP DISCOVERY")
                output(f"Interface : {connection.interface}")
                output(f"Switch    : {connection.switch}")
                output(f"Port      : {connection.port}")
                output("-" * 50)
        except Exception as exc:
            output(f"{name} ERROR: {exc}")

    output("")
    output("-" * 60)
    output("FINAL RESULTS")
    output("-" * 60)
    if results:
        for index, connection in enumerate(results, start=1):
            output(f"Connection #{index}")
            output(f"  Interface   : {connection.interface}")
            output(f"  Description : {connection.description}")
            output(f"  Switch      : {connection.switch}")
            output(f"  Port        : {connection.port}")
            output("")
    else:
        output("No LLDP devices found")
    output("=" * 60)

    return results


def get_lldp_info() -> list[dict[str, str]]:
    """Compatibility API returning the original list-of-dictionaries shape."""

    return [connection.as_dict() for connection in discover_lldp()]
