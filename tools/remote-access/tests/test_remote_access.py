"""Tests for FS-OS remote access / WireGuard pairing."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from remote_access import RemoteAccessManager, generate_wg_keypair, SCHEMA_VERSION


def test_vpn_disabled_by_default():
    with tempfile.TemporaryDirectory() as tmp:
        mgr = RemoteAccessManager(state_path=Path(tmp) / "ra.json", project_root=Path(tmp))
        st = mgr.status()
        assert st["enabled"] is False
        assert st["setup_complete"] is False
        assert st["vpn_off_by_default"] is True


def test_easy_setup_generates_keys():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        mgr = RemoteAccessManager(state_path=root / "ra.json", project_root=root)
        status = mgr.easy_setup(studio_name="Test Studio", endpoint_host="vpn.example.com")
        assert status["setup_complete"] is True
        assert status["enabled"] is False  # still off after setup
        assert status["server_public_key"]
        assert status["studio_name"] == "Test Studio"
        conf = root / "Cursor Docs" / "config" / "wireguard" / "fsos0.conf"
        assert conf.exists()
        text = conf.read_text()
        assert "[Interface]" in text
        assert "ListenPort = 51820" in text


def test_companion_invite_qr_payload():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        mgr = RemoteAccessManager(state_path=root / "ra.json", project_root=root)
        mgr.easy_setup(endpoint_host="1.2.3.4")
        result = mgr.create_companion_invite(device_name="Pixel", device_type="phone")
        assert result["ok"] is True
        payload = json.loads(result["qr_payload"])
        assert payload["schema"] == SCHEMA_VERSION
        assert payload["vpn"]["type"] == "wireguard"
        assert "PrivateKey" in payload["vpn"]["config"]
        assert payload["api"]["invite_token"]
        assert result["invite_uri"].startswith("fsos://pair?")
        assert result["peer"]["address"].startswith("10.44.0.")


def test_redeem_and_revoke():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        mgr = RemoteAccessManager(state_path=root / "ra.json", project_root=root)
        mgr.easy_setup(endpoint_host="1.2.3.4")
        created = mgr.create_companion_invite("iPhone")
        token = created["companion_json"]["invite_token"]
        peer_id = created["peer"]["peer_id"]
        invite_id = created["invite"]["invite_id"]

        redeemed = mgr.redeem_invite(token, {"name": "iPhone 15"})
        assert redeemed["ok"] is True

        # Second redeem fails
        again = mgr.redeem_invite(token)
        assert again["ok"] is False

        mgr.revoke_peer(peer_id)
        peers = [p for p in mgr.status()["peers"]]
        assert peers == []


def test_enable_requires_setup():
    with tempfile.TemporaryDirectory() as tmp:
        mgr = RemoteAccessManager(state_path=Path(tmp) / "ra.json", project_root=Path(tmp))
        try:
            mgr.set_enabled(True)
            assert False, "should have raised"
        except RuntimeError:
            pass


def test_keypair_roundtrip():
    priv, pub = generate_wg_keypair()
    assert len(priv) > 20
    assert len(pub) > 20
    assert priv != pub
