"""Flyover Studio OS — MCP Federation Bridge.

Manages declarative MCP server configuration (fs-maestro, NeuralMix Studio 2.8,
and built-in fs-os studio tools), non-blocking live health probing, dynamic
tool discovery, dry-run validation, and safe tool invocation.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from studio_data import (
    PROJECT_ROOT,
    audit_studio_integrity,
    get_midi_channels,
    get_plugins,
    get_projects,
    preview_daw_rig,
    scan_documents,
)

CONFIG_LOCAL = PROJECT_ROOT / "config" / "mcp-servers.json"
CONFIG_EXAMPLE = PROJECT_ROOT / "config" / "mcp-servers.example.json"


def load_mcp_registry() -> list[dict[str, Any]]:
    """Load non-secret MCP server definitions from local config or example template."""
    cfg_path = CONFIG_LOCAL if CONFIG_LOCAL.is_file() else CONFIG_EXAMPLE
    if not cfg_path.is_file():
        return []
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        return list(data.get("servers", []))
    except (OSError, json.JSONDecodeError):
        return []


def _http_json(
    url: str,
    payload: dict[str, Any] | None = None,
    timeout: float = 2.0,
    headers: dict[str, str] | None = None,
) -> tuple[bool, Any, int]:
    """Perform a short-timeout local HTTP JSON call without external dependencies."""
    req_headers = {"Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    data_bytes = None
    method = "GET"
    if payload is not None:
        method = "POST"
        req_headers["Content-Type"] = "application/json"
        data_bytes = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data_bytes, headers=req_headers, method=method)
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed_ms = int((time.monotonic() - t0) * 1000)
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return True, json.loads(raw), elapsed_ms
            except json.JSONDecodeError:
                return True, {"raw": raw[:500]}, elapsed_ms
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        return False, {"error": str(exc)}, elapsed_ms


def _auth_headers(server: dict[str, Any]) -> dict[str, str]:
    env_var = (server.get("auth_env") or "").strip()
    if not env_var:
        return {}
    token = os.environ.get(env_var, "").strip()
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# Built-in fs-os MCP Tools (Executable Immediately)
# ---------------------------------------------------------------------------

BUILTIN_FSOS_TOOLS: list[dict[str, Any]] = [
    {
        "name": "fsos.audit_studio_integrity",
        "server_id": "fs-os",
        "description": "Run live studio checks: .secrets/ guard, project link resolution, HW-xxx parity, TBD count.",
        "mutating": False,
        "default_args": {},
    },
    {
        "name": "fsos.query_plugins",
        "server_id": "fs-os",
        "description": "Filter NeuralMix 17 JUCE plugins + studio 3rd-party anchors by source, CPU tier, or keyword.",
        "mutating": False,
        "default_args": {"source": "juce", "cpu_tier": "green", "query": ""},
    },
    {
        "name": "fsos.get_midi_route",
        "server_id": "fs-os",
        "description": "Look up studio MIDI channel assignments and USB/DIN bus routing.",
        "mutating": False,
        "default_args": {"query": "Plinky"},
    },
    {
        "name": "fsos.generate_daw_rig",
        "server_id": "fs-os",
        "description": "Preview Studio One & Logic Pro rig checklists from HW-xxx inventory IDs.",
        "mutating": False,
        "default_args": {
            "rig_name": "ALLORE Core Session",
            "include_ids": ["HW-009", "HW-011", "HW-013", "HW-016", "HW-018"],
        },
    },
    {
        "name": "fsos.search_studio_docs",
        "server_id": "fs-os",
        "description": "Search all indexed Cursor Docs, roadmaps, and project contexts by keyword.",
        "mutating": False,
        "default_args": {"query": "NeuralMix"},
    },
]

NEURALMIX_DEFAULT_TOOLS: list[dict[str, Any]] = [
    {
        "name": "neuralmix.ping",
        "server_id": "neuralmix",
        "description": "Ping NeuralMix Studio 2.8 backend (/api/mcp) and measure response latency.",
        "mutating": False,
        "default_args": {},
    },
    {
        "name": "neuralmix.get_plugin_list",
        "server_id": "neuralmix",
        "description": "Query live registered plugins from NeuralMix Studio (:5001/api/mcp).",
        "mutating": False,
        "default_args": {"include_juce": True, "include_builtin": True},
    },
    {
        "name": "neuralmix.get_session_metadata",
        "server_id": "neuralmix",
        "description": "Read active NeuralMix Studio session metadata by session_id.",
        "mutating": False,
        "default_args": {"session_id": "active"},
    },
    {
        "name": "neuralmix.osc_route",
        "server_id": "neuralmix",
        "description": "Send an OSC route command via NeuralMix /api/mcp (defaults to dry-run for safety).",
        "mutating": True,
        "default_args": {"route": "/live-show/cue/next", "value": 1},
    },
]

MAESTRO_PLACEHOLDER_TOOLS: list[dict[str, Any]] = [
    {
        "name": "maestro.discover_tools",
        "server_id": "fs-maestro",
        "description": "Run MCP JSON-RPC 2.0 tools/list discovery against the configured fs-maestro endpoint.",
        "mutating": False,
        "default_args": {},
    },
]


def _probe_server(server: dict[str, Any]) -> dict[str, Any]:
    sid = server.get("id", "unknown")
    transport = server.get("transport", "streamable-http")
    timeout = float(server.get("timeout_sec", 2.0))
    url = (server.get("url") or "").strip()

    base = {
        "id": sid,
        "name": server.get("name", sid),
        "role": server.get("role", ""),
        "transport": transport,
        "url": url or "(not configured — set in config/mcp-servers.json)",
        "safety_policy": server.get("safety_policy", "confirm_before_write"),
        "enabled": bool(server.get("enabled", True)),
        "latency_ms": None,
        "status": "unconfigured",
        "status_detail": "",
        "tools": [],
    }

    if sid == "fs-os" or transport == "builtin":
        base["status"] = "online"
        base["latency_ms"] = 1
        base["status_detail"] = f"{len(BUILTIN_FSOS_TOOLS)} built-in studio tools active"
        base["tools"] = BUILTIN_FSOS_TOOLS
        return base

    if sid == "neuralmix" or transport == "neuralmix-rest-mcp":
        base["tools"] = NEURALMIX_DEFAULT_TOOLS
        if not url:
            base["status"] = "unconfigured"
            base["status_detail"] = "Set NeuralMix URL (default http://127.0.0.1:5001)"
            return base
        mcp_url = url.rstrip("/") + (server.get("mcp_path") or "/api/mcp")
        ok, data, ms = _http_json(
            mcp_url,
            payload={"id": "probe-1", "type": "request", "method": "ping", "params": {}},
            timeout=timeout,
            headers=_auth_headers(server),
        )
        base["latency_ms"] = ms
        if ok:
            base["status"] = "online"
            base["status_detail"] = "NeuralMix :5001 /api/mcp responding"
        else:
            base["status"] = "offline"
            base["status_detail"] = "Start NeuralMix Studio (./start-both.sh on :5001) to connect live"
        return base

    # Standard MCP server (fs-maestro or any added MCP server)
    base["tools"] = MAESTRO_PLACEHOLDER_TOOLS if sid == "fs-maestro" else []
    if transport == "stdio":
        cmd = server.get("command") or []
        if not cmd:
            base["status"] = "unconfigured"
            base["status_detail"] = "Set command[] in config/mcp-servers.json to attach fs-maestro"
        else:
            base["status"] = "configured"
            base["status_detail"] = f"stdio configured: {' '.join(cmd[:2])}"
        return base

    if not url:
        base["status"] = "unconfigured"
        base["status_detail"] = "Attach fs-maestro repo or set url in config/mcp-servers.json"
        return base

    ok, data, ms = _http_json(
        url,
        payload={"jsonrpc": "2.0", "id": "fsos-tools-list", "method": "tools/list", "params": {}},
        timeout=timeout,
        headers=_auth_headers(server),
    )
    base["latency_ms"] = ms
    if ok and isinstance(data, dict):
        base["status"] = "online"
        discovered = (data.get("result") or {}).get("tools") or []
        if discovered:
            base["tools"] = [
                {
                    "name": t.get("name", "unnamed"),
                    "server_id": sid,
                    "description": t.get("description", ""),
                    "mutating": bool(t.get("annotations", {}).get("destructiveHint", False)),
                    "default_args": {},
                }
                for t in discovered
            ]
        base["status_detail"] = f"Connected ({len(base['tools'])} tools discovered)"
    else:
        base["status"] = "offline"
        base["status_detail"] = f"Endpoint unreachable ({url})"
    return base


def get_mcp_status(probe_live: bool = True) -> dict[str, Any]:
    """Return status + discovered tool catalog for all registered MCP servers."""
    registry = load_mcp_registry()
    servers = []
    for srv in registry:
        if probe_live:
            servers.append(_probe_server(srv))
        else:
            sid = srv.get("id", "unknown")
            default_tools = (
                BUILTIN_FSOS_TOOLS
                if sid == "fs-os"
                else (NEURALMIX_DEFAULT_TOOLS if sid == "neuralmix" else MAESTRO_PLACEHOLDER_TOOLS)
            )
            servers.append(
                {
                    "id": sid,
                    "name": srv.get("name", sid),
                    "role": srv.get("role", ""),
                    "transport": srv.get("transport", "streamable-http"),
                    "url": srv.get("url") or "(not configured)",
                    "safety_policy": srv.get("safety_policy", "confirm_before_write"),
                    "enabled": bool(srv.get("enabled", True)),
                    "latency_ms": 1 if sid == "fs-os" else None,
                    "status": "online" if sid == "fs-os" else ("standby" if srv.get("url") else "unconfigured"),
                    "status_detail": "Ready" if sid == "fs-os" else "Click Ping / Discover to probe",
                    "tools": default_tools,
                }
            )

    all_tools = [t for s in servers for t in s["tools"]]
    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "config_source": "config/mcp-servers.json" if CONFIG_LOCAL.is_file() else "config/mcp-servers.example.json",
        "servers": servers,
        "tools": all_tools,
        "online_count": sum(1 for s in servers if s["status"] == "online"),
        "total_count": len(servers),
    }


def invoke_mcp_tool(
    server_id: str,
    tool_name: str,
    arguments: dict[str, Any] | None = None,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Safely invoke a built-in fs-os tool or proxy to NeuralMix / fs-maestro."""
    args = arguments or {}
    stamp = datetime.now(timezone.utc).isoformat()

    # 1. Built-in fs-os tools
    if server_id == "fs-os" or tool_name.startswith("fsos."):
        if tool_name == "fsos.audit_studio_integrity":
            return {"ok": True, "server_id": "fs-os", "tool": tool_name, "executed_at": stamp, "result": audit_studio_integrity()}
        if tool_name == "fsos.query_plugins":
            data = get_plugins()
            src = str(args.get("source", "all")).lower()
            tier = str(args.get("cpu_tier", "all")).lower()
            q = str(args.get("query", "")).lower()
            matches = [
                p
                for p in data["items"]
                if (src in ("", "all") or p["source"] == src)
                and (tier in ("", "all") or p["cpu_tier"] == tier)
                and (not q or q in f"{p['id']} {p['name']} {p['category']} {p['role']}".lower())
            ]
            return {
                "ok": True,
                "server_id": "fs-os",
                "tool": tool_name,
                "executed_at": stamp,
                "result": {"count": len(matches), "matches": matches, "ecosystem_counts": data["counts"]},
            }
        if tool_name == "fsos.get_midi_route":
            q = str(args.get("query", "")).lower()
            channels = get_midi_channels()
            matches = [
                c
                for c in channels
                if not q or q in f"{c['channel']} {c['assignment']} {c['context']} {c['bus']}".lower()
            ]
            return {"ok": True, "server_id": "fs-os", "tool": tool_name, "executed_at": stamp, "result": {"matches": matches}}
        if tool_name == "fsos.generate_daw_rig":
            res = preview_daw_rig(
                str(args.get("rig_name", "Flyover Session Rig")),
                list(args.get("include_ids") or ["HW-011", "HW-013", "HW-018"]),
                str(args.get("description", "")),
            )
            return {
                "ok": "error" not in res,
                "server_id": "fs-os",
                "tool": tool_name,
                "executed_at": stamp,
                "result": {
                    "rig_name": res.get("rig_name"),
                    "include_ids": res.get("include_ids"),
                    "track_count": res.get("track_count"),
                    "tracks": res.get("tracks"),
                },
            }
        if tool_name == "fsos.search_studio_docs":
            q = str(args.get("query", "")).lower()
            docs = scan_documents()
            hits = []
            for cat, items in docs.items():
                for d in items:
                    if not q or q in f"{cat} {d['name']} {d['path']}".lower():
                        hits.append({**d, "category": cat})
            return {
                "ok": True,
                "server_id": "fs-os",
                "tool": tool_name,
                "executed_at": stamp,
                "result": {"count": len(hits), "documents": hits[:25], "projects_count": len(get_projects())},
            }
        return {"ok": False, "error": f"Unknown fs-os tool: {tool_name}"}

    # 2. External MCP servers
    registry = {s.get("id"): s for s in load_mcp_registry()}
    server = registry.get(server_id)
    if not server:
        return {"ok": False, "error": f"Unknown MCP server: {server_id}"}

    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "server_id": server_id,
            "tool": tool_name,
            "executed_at": stamp,
            "result": {
                "status": "dry_run_validated",
                "safety_policy": server.get("safety_policy", "confirm_before_write"),
                "target_url": server.get("url") or "(configure in config/mcp-servers.json)",
                "would_send": {"method": tool_name, "params": args},
            },
        }

    url = (server.get("url") or "").strip()
    if not url:
        return {
            "ok": False,
            "server_id": server_id,
            "tool": tool_name,
            "error": f"{server_id} has no configured URL. Copy config/mcp-servers.example.json to config/mcp-servers.json and set its endpoint.",
        }

    timeout = float(server.get("timeout_sec", 3.0))
    if server_id == "neuralmix" or server.get("transport") == "neuralmix-rest-mcp":
        method = tool_name.split(".", 1)[-1]
        mcp_url = url.rstrip("/") + (server.get("mcp_path") or "/api/mcp")
        ok, data, ms = _http_json(
            mcp_url,
            payload={"id": f"fsos-{int(time.time())}", "type": "request", "method": method, "params": args},
            timeout=timeout,
            headers=_auth_headers(server),
        )
        return {"ok": ok, "server_id": server_id, "tool": tool_name, "latency_ms": ms, "executed_at": stamp, "result": data}

    # Standard MCP JSON-RPC 2.0 invocation (fs-maestro)
    rpc_method = "tools/list" if tool_name == "maestro.discover_tools" else "tools/call"
    rpc_params = {} if rpc_method == "tools/list" else {"name": tool_name, "arguments": args}
    ok, data, ms = _http_json(
        url,
        payload={"jsonrpc": "2.0", "id": f"fsos-{int(time.time())}", "method": rpc_method, "params": rpc_params},
        timeout=timeout,
        headers=_auth_headers(server),
    )
    return {"ok": ok, "server_id": server_id, "tool": tool_name, "latency_ms": ms, "executed_at": stamp, "result": data}
