"""Verification suite for Flyover Studio OS Dashboard v2, MCP Bridge & Security."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = REPO_ROOT / "dashboard"
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from app import app  # noqa: E402
from studio_data import (  # noqa: E402
    audit_studio_integrity,
    get_compact_studio_context,
    get_plugins,
    get_projects,
    sanitize_html,
)


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_index_renders_all_workspace_tabs(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    for panel_id in (
        "panel-console",
        "panel-mission",
        "panel-patchbay",
        "panel-plugins",
        "panel-mcp",
        "panel-gear",
        "panel-projects",
    ):
        assert panel_id in body
    # Ensure both Option A/B/C titles and NeuralMix/fs-maestro appear
    assert "Studio Console" in body
    assert "Mission Control" in body
    assert "Visual Patchbay" in body
    assert "fs-maestro" in body
    assert "NeuralMix" in body


@pytest.mark.parametrize(
    "blocked_path",
    [
        ".secrets/license-keys.md",
        "../README.md",
        "/etc/passwd",
        ".git/HEAD",
        ".env",
        "dashboard/app.py",
    ],
)
def test_document_endpoint_blocks_secrets_and_traversal(client, blocked_path):
    resp = client.get(f"/api/document?path={blocked_path}")
    assert resp.status_code == 404


def test_all_discovered_project_context_links_load(client):
    projects = get_projects()
    assert len(projects) >= 6
    checked = 0
    for p in projects:
        if p["context_path"]:
            resp = client.get(f"/api/document?path={p['context_path']}")
            assert resp.status_code == 200, f"Broken artist context: {p['context_path']}"
            checked += 1
        for s in p["songs"]:
            if s["context_path"]:
                resp = client.get(f"/api/document?path={s['context_path']}")
                assert resp.status_code == 200, f"Broken song context: {s['context_path']}"
                checked += 1
    assert checked >= 7


def test_html_sanitizer_strips_xss_vectors():
    dirty = (
        '<p onclick="alert(1)">Hello</p>'
        "<script>alert('xss')</script>"
        '<a href="javascript:alert(1)">bad</a>'
        '<img src="x" onerror="steal()">'
    )
    clean = sanitize_html(dirty)
    assert "<script" not in clean.lower()
    assert "onclick" not in clean.lower()
    assert "onerror" not in clean.lower()
    assert "javascript:" not in clean.lower()
    assert "Hello" in clean


def test_neuralmix_17_juce_plugins_cataloged():
    data = get_plugins()
    juce = [p for p in data["items"] if p["source"] == "juce"]
    assert len(juce) == 17
    ids = {p["id"] for p in juce}
    assert {"NMCS", "NMEQ", "NMPL", "NMDR", "NMAA", "NMOZ"} <= ids
    assert data["counts"]["neuralmix_bundles"] == 34


def test_compact_context_stays_lean():
    ctx = get_compact_studio_context(force=True)
    assert len(ctx) < 15_000, f"Compact context unexpectedly large: {len(ctx)} chars"
    assert "NeuralMix Studio" in ctx
    assert "fs-maestro" in ctx


def test_mcp_servers_and_builtin_invocations(client):
    resp = client.get("/api/mcp/servers?probe=0")
    assert resp.status_code == 200
    data = resp.get_json()
    ids = {s["id"] for s in data["servers"]}
    assert {"fs-maestro", "neuralmix", "fs-os"} <= ids

    # Execute built-in studio integrity tool
    r1 = client.post(
        "/api/mcp/invoke",
        json={"server_id": "fs-os", "tool": "fsos.audit_studio_integrity", "arguments": {}},
    )
    assert r1.status_code == 200
    j1 = r1.get_json()
    assert j1["ok"] is True
    assert j1["result"]["secrets_isolated"] is True
    assert j1["result"]["broken_project_links"] == []
    assert j1["result"]["status"] == "healthy"

    # Execute dry-run against fs-maestro
    r2 = client.post(
        "/api/mcp/invoke",
        json={"server_id": "fs-maestro", "tool": "maestro.discover_tools", "arguments": {}, "dry_run": True},
    )
    assert r2.status_code == 200
    assert r2.get_json()["dry_run"] is True


def test_daw_rig_preview_endpoint(client):
    resp = client.post(
        "/api/rig/preview",
        json={"rig_name": "Test Rig", "include_ids": ["HW-011", "HW-013", "HW-018"]},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["track_count"] == 3
    assert "Poly D" in data["studio_one_md"]
    assert "Plinky" in data["logic_pro_md"]


def test_studio_integrity_is_healthy():
    report = audit_studio_integrity()
    assert report["secrets_isolated"] is True
    assert report["broken_project_links"] == []
    assert report["hardware_unmapped_in_rig_gen"] == []
    assert report["neuralmix_juce_cataloged"] == 17
