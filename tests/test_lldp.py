from __future__ import annotations

from typing import Any

import pytest

from netinfo.lldp import (
    decode_lldp_packet,
    discover_lldp,
    get_lldp_info,
    should_skip_interface,
)
from netinfo.models import LLDPConnection


class NoPayload:
    pass


class Ethernet:
    def __init__(self, payload: Any) -> None:
        self.payload = payload


class LLDPDUPortID:
    def __init__(self, value: bytes, payload: Any) -> None:
        self.id = value
        self.payload = payload


class LLDPDUSystemName:
    def __init__(self, value: bytes, payload: Any = None) -> None:
        self.system_name = value
        self.payload = payload if payload is not None else NoPayload()


def packet() -> Ethernet:
    return Ethernet(
        LLDPDUPortID(
            b"Gi1/0/24",
            LLDPDUSystemName(b"access-switch-01"),
        )
    )


def test_decode_lldp_packet() -> None:
    assert decode_lldp_packet(packet()) == ("access-switch-01", "Gi1/0/24")


@pytest.mark.parametrize(
    "description",
    [
        "Intel Wireless Wi-Fi Adapter",
        "VMware Virtual Ethernet Adapter",
        "WAN Miniport",
        "Teredo Tunneling Pseudo-Interface",
    ],
)
def test_virtual_and_wireless_adapters_are_skipped(description: str) -> None:
    assert should_skip_interface(description)


def test_physical_ethernet_is_not_skipped() -> None:
    assert not should_skip_interface("Intel(R) Ethernet Controller I225-LM")


class FakeBackend:
    def __init__(self) -> None:
        self.sniffed: list[str] = []

    def interfaces(self):
        return [
            {"name": "wifi", "description": "Wireless Wi-Fi Adapter"},
            {"name": "ethernet", "description": "Intel Ethernet Controller"},
        ]

    def sniff(self, *, iface, timeout, prn):
        assert timeout == 3
        self.sniffed.append(iface)
        prn(packet())


def test_discovery_preserves_original_complete_result_rule() -> None:
    backend = FakeBackend()
    messages: list[str] = []
    assert discover_lldp(backend, output=messages.append) == [
        LLDPConnection(
            interface="ethernet",
            description="Intel Ethernet Controller",
            switch="access-switch-01",
            port="Gi1/0/24",
        )
    ]
    assert backend.sniffed == ["ethernet"]
    assert "Skipping: Wireless Wi-Fi Adapter" in messages


def test_compatibility_api_returns_original_dictionary_shape(monkeypatch) -> None:
    connection = LLDPConnection("eth", "Ethernet", "switch", "port")
    monkeypatch.setattr("netinfo.lldp.discover_lldp", lambda: [connection])
    assert get_lldp_info() == [
        {
            "interface": "eth",
            "description": "Ethernet",
            "switch": "switch",
            "port": "port",
        }
    ]
