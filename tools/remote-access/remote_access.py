"""Flyover Studio OS — Remote Access (WireGuard VPN + companion pairing).

Built-in open-source VPN option using WireGuard. Easy setup from the
dashboard. Companion phone apps pair by scanning a QR code or accepting
an invite initiated from FS-OS.

VPN is DISABLED by default.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional
import base64
import hashlib
import json
import secrets
import shutil
import subprocess
import uuid

try:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    HAS_CRYPTO = True
except ImportError:  # pragma: no cover
    HAS_CRYPTO = False


SCHEMA_VERSION = "fsos.companion.invite/v1"
DEFAULT_VPN_SUBNET = "10.44.0.0/24"
DEFAULT_SERVER_IP = "10.44.0.1"
DEFAULT_LISTEN_PORT = 51820
DEFAULT_API_PORT = 5050
INVITE_TTL_HOURS = 72


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _b64_key(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def generate_wg_keypair() -> tuple[str, str]:
    """Return (private_key_b64, public_key_b64) for WireGuard (X25519)."""
    if HAS_CRYPTO:
        priv = X25519PrivateKey.generate()
        priv_bytes = priv.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )
        pub_bytes = priv.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        return _b64_key(priv_bytes), _b64_key(pub_bytes)

    # Fallback: require `wg` CLI
    wg = shutil.which("wg")
    if not wg:
        raise RuntimeError(
            "Need the 'cryptography' package or the WireGuard 'wg' CLI to generate keys."
        )
    priv = subprocess.check_output([wg, "genkey"], text=True).strip()
    pub = subprocess.check_output([wg, "pubkey"], input=priv + "\n", text=True).strip()
    return priv, pub


def public_key_from_private(private_key_b64: str) -> str:
    if HAS_CRYPTO:
        raw = base64.b64decode(private_key_b64)
        priv = X25519PrivateKey.from_private_bytes(raw)
        pub_bytes = priv.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        return _b64_key(pub_bytes)
    wg = shutil.which("wg")
    if not wg:
        raise RuntimeError("Need cryptography or wg CLI")
    return subprocess.check_output([wg, "pubkey"], input=private_key_b64 + "\n", text=True).strip()


def next_peer_ip(used: set[str], server_ip: str = DEFAULT_SERVER_IP) -> str:
    """Allocate next .2–.254 address in 10.44.0.x."""
    base = ".".join(server_ip.split(".")[:3])
    for i in range(2, 255):
        candidate = f"{base}.{i}"
        if candidate not in used and candidate != server_ip:
            return candidate
    raise RuntimeError("VPN peer address pool exhausted")


@dataclass
class VpnPeer:
    peer_id: str
    name: str
    private_key: str
    public_key: str
    address: str  # e.g. 10.44.0.2/32
    created_at: str
    last_seen: Optional[str] = None
    device_type: str = "phone"  # phone | tablet | laptop | other
    revoked: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "VpnPeer":
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class CompanionInvite:
    invite_id: str
    token: str
    peer_id: str
    created_at: str
    expires_at: str
    redeemed: bool = False
    revoked: bool = False
    label: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "CompanionInvite":
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})

    def is_valid(self) -> bool:
        if self.revoked or self.redeemed:
            return False
        try:
            exp = datetime.strptime(self.expires_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except ValueError:
            return False
        return _utcnow() < exp


@dataclass
class RemoteAccessState:
    """Persisted remote-access / VPN state."""
    enabled: bool = False
    studio_name: str = "Flyover Studio"
    interface_name: str = "fsos0"
    listen_port: int = DEFAULT_LISTEN_PORT
    server_address: str = f"{DEFAULT_SERVER_IP}/24"
    subnet: str = DEFAULT_VPN_SUBNET
    server_private_key: str = ""
    server_public_key: str = ""
    endpoint_host: str = ""  # public IP or DNS for peers (user-set)
    api_port: int = DEFAULT_API_PORT
    dns: str = ""  # optional DNS pushed to clients
    peers: list[dict] = field(default_factory=list)
    invites: list[dict] = field(default_factory=list)
    setup_complete: bool = False
    last_applied_at: Optional[str] = None
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "RemoteAccessState":
        known = {f.name for f in cls.__dataclass_fields__.values()}
        return cls(**{k: v for k, v in (data or {}).items() if k in known})


class RemoteAccessManager:
    """Manage WireGuard VPN server config and companion invites."""

    def __init__(self, state_path: Optional[Path] = None, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).resolve().parents[2]
        self.state_path = state_path or (
            self.project_root / "Cursor Docs" / "config" / "remote-access.json"
        )
        self.wg_dir = self.project_root / "Cursor Docs" / "config" / "wireguard"
        self.state = self._load()

    def _load(self) -> RemoteAccessState:
        if not self.state_path.exists():
            return RemoteAccessState()
        data = json.loads(self.state_path.read_text(encoding="utf-8"))
        return RemoteAccessState.from_dict(data)

    def save(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps(self.state.to_dict(), indent=2) + "\n",
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Easy setup
    # ------------------------------------------------------------------

    def status(self) -> dict:
        peers = [VpnPeer.from_dict(p) for p in self.state.peers]
        active_peers = [p for p in peers if not p.revoked]
        invites = [CompanionInvite.from_dict(i) for i in self.state.invites]
        valid_invites = [i for i in invites if i.is_valid()]
        wg_available = bool(shutil.which("wg") or shutil.which("wg-quick"))
        return {
            "enabled": self.state.enabled,
            "setup_complete": self.state.setup_complete,
            "studio_name": self.state.studio_name,
            "interface_name": self.state.interface_name,
            "listen_port": self.state.listen_port,
            "server_address": self.state.server_address,
            "subnet": self.state.subnet,
            "server_public_key": self.state.server_public_key,
            "endpoint_host": self.state.endpoint_host,
            "api_port": self.state.api_port,
            "peer_count": len(active_peers),
            "invite_count": len(valid_invites),
            "peers": [self._peer_public(p) for p in active_peers],
            "invites": [self._invite_public(i) for i in valid_invites],
            "wg_cli_available": wg_available,
            "crypto_available": HAS_CRYPTO,
            "last_applied_at": self.state.last_applied_at,
            "vpn_off_by_default": True,
        }

    def easy_setup(
        self,
        studio_name: str = "Flyover Studio",
        endpoint_host: str = "",
        listen_port: int = DEFAULT_LISTEN_PORT,
        api_port: int = DEFAULT_API_PORT,
    ) -> dict:
        """One-click setup: generate server keys and mark ready (VPN still off until enabled)."""
        priv, pub = generate_wg_keypair()
        self.state.studio_name = studio_name.strip() or "Flyover Studio"
        self.state.endpoint_host = endpoint_host.strip()
        self.state.listen_port = int(listen_port)
        self.state.api_port = int(api_port)
        self.state.server_private_key = priv
        self.state.server_public_key = pub
        self.state.server_address = f"{DEFAULT_SERVER_IP}/24"
        self.state.subnet = DEFAULT_VPN_SUBNET
        self.state.setup_complete = True
        self.state.enabled = False  # still off until user enables
        self.state.notes = "Run Apply / Enable after setting a public endpoint host if remote access is needed."
        self.save()
        self._write_server_conf()
        return self.status()

    def set_enabled(self, enabled: bool) -> dict:
        if enabled and not self.state.setup_complete:
            raise RuntimeError("Run easy setup before enabling the VPN.")
        if enabled and not self.state.endpoint_host:
            # Allow LAN-only / local testing with a placeholder
            self.state.endpoint_host = self.state.endpoint_host or "127.0.0.1"
        self.state.enabled = bool(enabled)
        self.save()
        self._write_server_conf()
        return self.status()

    def update_settings(self, updates: dict) -> dict:
        for key in ("studio_name", "endpoint_host", "dns", "interface_name"):
            if key in updates and updates[key] is not None:
                setattr(self.state, key, updates[key])
        if "listen_port" in updates and updates["listen_port"]:
            self.state.listen_port = int(updates["listen_port"])
        if "api_port" in updates and updates["api_port"]:
            self.state.api_port = int(updates["api_port"])
        self.save()
        if self.state.setup_complete:
            self._write_server_conf()
        return self.status()

    # ------------------------------------------------------------------
    # Peers + invites
    # ------------------------------------------------------------------

    def create_companion_invite(
        self,
        device_name: str = "Phone",
        device_type: str = "phone",
        ttl_hours: int = INVITE_TTL_HOURS,
    ) -> dict:
        """Create a peer + invite. Returns QR payload for companion app."""
        if not self.state.setup_complete:
            raise RuntimeError("Complete VPN easy setup first.")

        used = set()
        for p in self.state.peers:
            addr = (p.get("address") or "").split("/")[0]
            if addr:
                used.add(addr)

        peer_priv, peer_pub = generate_wg_keypair()
        address = next_peer_ip(used)
        peer = VpnPeer(
            peer_id=str(uuid.uuid4()),
            name=device_name.strip() or "Phone",
            private_key=peer_priv,
            public_key=peer_pub,
            address=f"{address}/32",
            created_at=_iso(_utcnow()),
            device_type=device_type,
        )
        token = secrets.token_urlsafe(24)
        invite = CompanionInvite(
            invite_id=str(uuid.uuid4()),
            token=token,
            peer_id=peer.peer_id,
            created_at=_iso(_utcnow()),
            expires_at=_iso(_utcnow() + timedelta(hours=ttl_hours)),
            label=device_name,
        )
        self.state.peers.append(peer.to_dict())
        self.state.invites.append(invite.to_dict())
        self.save()
        self._write_server_conf()

        payload = self.build_invite_payload(invite, peer)
        return {
            "ok": True,
            "invite": self._invite_public(invite),
            "peer": self._peer_public(peer),
            "qr_payload": payload["qr_text"],
            "invite_uri": payload["invite_uri"],
            "wireguard_config": payload["wireguard_config"],
            "companion_json": payload["companion_json"],
        }

    def build_invite_payload(self, invite: CompanionInvite, peer: VpnPeer) -> dict:
        endpoint = self.state.endpoint_host or "SET_ENDPOINT_HOST"
        server_addr = self.state.server_address.split("/")[0]
        wg_conf = self._client_config(peer, endpoint)
        companion = {
            "schema": SCHEMA_VERSION,
            "studio_name": self.state.studio_name,
            "invite_id": invite.invite_id,
            "invite_token": invite.token,
            "expires_at": invite.expires_at,
            "vpn": {
                "type": "wireguard",
                "interface": peer.name.replace(" ", "_")[:15] or "fsos",
                "config": wg_conf,
                "server_public_key": self.state.server_public_key,
                "endpoint": f"{endpoint}:{self.state.listen_port}",
                "address": peer.address,
            },
            "api": {
                "base_url": f"http://{server_addr}:{self.state.api_port}",
                "pair_path": "/api/remote/pair",
                "invite_token": invite.token,
            },
            "pairing": {
                "method": "qr_or_invite",
                "instructions": "Scan this QR in the FS-OS companion app, or import the WireGuard config.",
            },
        }
        # Compact URI for QR (companion apps parse this)
        uri = f"fsos://pair?token={invite.token}&invite={invite.invite_id}"
        # QR carries full JSON (companion) — also return WG-only text for stock WireGuard apps
        return {
            "companion_json": companion,
            "qr_text": json.dumps(companion, separators=(",", ":")),
            "invite_uri": uri,
            "wireguard_config": wg_conf,
        }

    def get_invite_qr(self, invite_id: str) -> dict:
        invite = self._find_invite(invite_id)
        if not invite:
            raise KeyError("Invite not found")
        if not invite.is_valid():
            raise RuntimeError("Invite expired, redeemed, or revoked")
        peer = self._find_peer(invite.peer_id)
        if not peer or peer.revoked:
            raise RuntimeError("Peer missing or revoked")
        payload = self.build_invite_payload(invite, peer)
        return {
            "ok": True,
            "invite": self._invite_public(invite),
            "qr_payload": payload["qr_text"],
            "invite_uri": payload["invite_uri"],
            "wireguard_config": payload["wireguard_config"],
            "companion_json": payload["companion_json"],
        }

    def redeem_invite(self, token: str, device_info: Optional[dict] = None) -> dict:
        """Companion app calls this after scanning / accepting invite (over VPN or LAN)."""
        invite = None
        for raw in self.state.invites:
            cand = CompanionInvite.from_dict(raw)
            if cand.token == token:
                invite = cand
                break
        if not invite or not invite.is_valid():
            return {"ok": False, "error": "Invalid or expired invite"}

        peer = self._find_peer(invite.peer_id)
        if not peer or peer.revoked:
            return {"ok": False, "error": "Peer unavailable"}

        # Mark redeemed
        for i, raw in enumerate(self.state.invites):
            if raw.get("invite_id") == invite.invite_id:
                raw["redeemed"] = True
                self.state.invites[i] = raw
                break
        for i, raw in enumerate(self.state.peers):
            if raw.get("peer_id") == peer.peer_id:
                raw["last_seen"] = _iso(_utcnow())
                if device_info and device_info.get("name"):
                    raw["name"] = device_info["name"]
                self.state.peers[i] = raw
                break
        self.save()

        return {
            "ok": True,
            "studio_name": self.state.studio_name,
            "peer_id": peer.peer_id,
            "api_base_url": f"http://{self.state.server_address.split('/')[0]}:{self.state.api_port}",
            "message": "Paired with Flyover Studio OS",
        }

    def revoke_peer(self, peer_id: str) -> dict:
        for i, raw in enumerate(self.state.peers):
            if raw.get("peer_id") == peer_id:
                raw["revoked"] = True
                self.state.peers[i] = raw
        for i, raw in enumerate(self.state.invites):
            if raw.get("peer_id") == peer_id:
                raw["revoked"] = True
                self.state.invites[i] = raw
        self.save()
        self._write_server_conf()
        return self.status()

    def revoke_invite(self, invite_id: str) -> dict:
        for i, raw in enumerate(self.state.invites):
            if raw.get("invite_id") == invite_id:
                raw["revoked"] = True
                self.state.invites[i] = raw
        self.save()
        return self.status()

    # ------------------------------------------------------------------
    # WireGuard config files
    # ------------------------------------------------------------------

    def server_config_text(self) -> str:
        if not self.state.server_private_key:
            return ""
        lines = [
            "# Flyover Studio OS — WireGuard server (generated)",
            "# Apply with: sudo wg-quick up <this file>",
            "[Interface]",
            f"PrivateKey = {self.state.server_private_key}",
            f"Address = {self.state.server_address}",
            f"ListenPort = {self.state.listen_port}",
            "",
        ]
        for raw in self.state.peers:
            peer = VpnPeer.from_dict(raw)
            if peer.revoked:
                continue
            lines.extend([
                f"# Peer: {peer.name} ({peer.peer_id})",
                "[Peer]",
                f"PublicKey = {peer.public_key}",
                f"AllowedIPs = {peer.address}",
                "",
            ])
        return "\n".join(lines)

    def _client_config(self, peer: VpnPeer, endpoint_host: str) -> str:
        lines = [
            "[Interface]",
            f"PrivateKey = {peer.private_key}",
            f"Address = {peer.address}",
        ]
        if self.state.dns:
            lines.append(f"DNS = {self.state.dns}")
        lines.extend([
            "",
            "[Peer]",
            f"PublicKey = {self.state.server_public_key}",
            f"Endpoint = {endpoint_host}:{self.state.listen_port}",
            f"AllowedIPs = {self.state.subnet}",
            "PersistentKeepalive = 25",
            "",
        ])
        return "\n".join(lines)

    def _write_server_conf(self) -> Path:
        self.wg_dir.mkdir(parents=True, exist_ok=True)
        path = self.wg_dir / f"{self.state.interface_name}.conf"
        # Restrictive permissions best-effort
        path.write_text(self.server_config_text(), encoding="utf-8")
        try:
            path.chmod(0o600)
        except OSError:
            pass
        self.state.last_applied_at = _iso(_utcnow())
        self.save()
        return path

    def apply_hint(self) -> dict:
        """Return commands to bring the VPN up (does not require root in FS-OS)."""
        conf = self.wg_dir / f"{self.state.interface_name}.conf"
        return {
            "config_path": str(conf.relative_to(self.project_root)) if conf.exists() else None,
            "commands": [
                "# Install WireGuard (once)",
                "# macOS: brew install wireguard-tools",
                "# Debian/Ubuntu: sudo apt install wireguard wireguard-tools",
                "",
                "# Bring up FS-OS VPN",
                f"sudo wg-quick up '{conf}'",
                "",
                "# Status",
                "sudo wg show",
                "",
                "# Tear down",
                f"sudo wg-quick down '{conf}'",
            ],
            "enabled_in_os": self.state.enabled,
            "setup_complete": self.state.setup_complete,
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _find_peer(self, peer_id: str) -> Optional[VpnPeer]:
        for raw in self.state.peers:
            if raw.get("peer_id") == peer_id:
                return VpnPeer.from_dict(raw)
        return None

    def _find_invite(self, invite_id: str) -> Optional[CompanionInvite]:
        for raw in self.state.invites:
            if raw.get("invite_id") == invite_id:
                return CompanionInvite.from_dict(raw)
        return None

    def _peer_public(self, peer: VpnPeer) -> dict:
        return {
            "peer_id": peer.peer_id,
            "name": peer.name,
            "address": peer.address,
            "public_key": peer.public_key,
            "device_type": peer.device_type,
            "created_at": peer.created_at,
            "last_seen": peer.last_seen,
            "revoked": peer.revoked,
        }

    def _invite_public(self, invite: CompanionInvite) -> dict:
        return {
            "invite_id": invite.invite_id,
            "peer_id": invite.peer_id,
            "label": invite.label,
            "created_at": invite.created_at,
            "expires_at": invite.expires_at,
            "redeemed": invite.redeemed,
            "revoked": invite.revoked,
            "valid": invite.is_valid(),
            # token intentionally omitted from list views — use get_invite_qr
        }


def create_default_state(path: Optional[Path] = None) -> RemoteAccessState:
    mgr = RemoteAccessManager(state_path=path)
    mgr.save()
    return mgr.state
