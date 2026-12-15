"""Data models shared by discovery, networking, and the GUI."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True, slots=True)
class LLDPConnection:
    """A physical interface and the switch port announced over LLDP."""

    interface: str
    description: str
    switch: str
    port: str

    def as_dict(self) -> dict[str, str]:
        """Return the mapping shape used by the original application."""

        return asdict(self)


@dataclass(frozen=True, slots=True)
class NetworkSnapshot:
    """Values displayed in the Network Information panel."""

    ip_address: str
    gateway: str
    public_ip: str
    link_speed: str
