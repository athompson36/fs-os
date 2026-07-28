"""FS-OS Remote Access — WireGuard VPN + companion phone pairing."""

from remote_access import (
    SCHEMA_VERSION,
    RemoteAccessManager,
    RemoteAccessState,
    VpnPeer,
    CompanionInvite,
    generate_wg_keypair,
    create_default_state,
)

__version__ = "1.0.0"

__all__ = [
    "SCHEMA_VERSION",
    "RemoteAccessManager",
    "RemoteAccessState",
    "VpnPeer",
    "CompanionInvite",
    "generate_wg_keypair",
    "create_default_state",
]
