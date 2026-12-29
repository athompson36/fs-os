"""Flyover Studio OS — Dashboard v2

Local multi-tab web application for managing the Flyover Studios ecosystem:
  - Option A: Studio Console (Rack & Signal Deck)
  - Option B: Mission Control (Bento Cockpit + Cmd+K Agent + Rig Builder)
  - Option C: Visual Patchbay (Interactive 3-Layer SVG Topology + Inspector)
  - Dedicated NeuralMix & Plugins, MCP & Maestro Hub, Equipment & MIDI,
    and Projects & Documents tabs.

Run with: python dashboard/app.py  (or use launch.sh / launch.ps1)
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from flask import Flask, jsonify, render_template, request

from mcp_bridge import get_mcp_status, invoke_mcp_tool
from studio_data import (
    audit_studio_integrity,
    get_compact_studio_context,
    get_equipment,
    get_midi_channels,
    get_plugins,
    get_projects,
    get_software,
    load_markdown,
    preview_daw_rig,
    render_markdown,
    scan_documents,
)

app = Flask(__name__)


def _build_studio_payload(probe_mcp: bool = False) -> dict:
    equipment = get_equipment()
    software = get_software()
    projects = get_projects()
    documents = scan_documents()
    midi_channels = get_midi_channels()
    plugins = get_plugins()
    integrity = audit_studio_integrity()
    mcp = get_mcp_status(probe_live=probe_mcp)

    total_songs = sum(len(p["songs"]) for p in projects)
    total_docs = sum(len(dl) for dl in documents.values())
    active_hw = sum(1 for e in equipment if "Active" in e.get("Status", ""))

    stats = {
        "equipment": len(equipment),
        "active_hw": active_hw,
        "software": len(software),
        "songs": total_songs,
        "artists": len(projects),
        "documents": total_docs,
        "doc_categories": len(documents),
        "midi_channels": len(midi_channels),
        "neuralmix_juce": plugins["counts"]["neuralmix_juce"],
        "neuralmix_bundles": plugins["counts"]["neuralmix_bundles"],
        "neuralmix_builtin": plugins["counts"]["neuralmix_builtin_dsp"],
        "total_plugins": plugins["counts"]["total_ecosystem"],
        "mcp_servers": mcp["total_count"],
        "mcp_online": mcp["online_count"],
    }

    return {
        "equipment": equipment,
        "software": software,
        "projects": projects,
        "documents": documents,
        "midi_channels": midi_channels,
        "plugins": plugins,
        "integrity": integrity,
        "mcp": mcp,
        "stats": stats,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def dashboard():
    payload = _build_studio_payload(probe_mcp=False)
    return render_template(
        "index.html",
        **payload,
        initial_json=json.dumps(
            {
                "plugins": payload["plugins"]["items"],
                "midi_channels": payload["midi_channels"],
                "equipment": payload["equipment"],
                "software": payload["software"],
                "projects": payload["projects"],
                "mcp": payload["mcp"],
                "integrity": payload["integrity"],
            }
        ),
    )


@app.route("/api/studio/summary")
def api_studio_summary():
    probe = request.args.get("probe", "0") == "1"
    return jsonify(_build_studio_payload(probe_mcp=probe))


@app.route("/api/document")
def api_document():
    filepath = request.args.get("path", "")
    text = load_markdown(filepath)
    if text is None:
        return jsonify({"error": "Document not found or access denied"}), 404
    return jsonify({"path": filepath, "raw": text, "html": render_markdown(text)})


@app.route("/api/mcp/servers")
def api_mcp_servers():
    probe = request.args.get("probe", "1") != "0"
    return jsonify(get_mcp_status(probe_live=probe))


@app.route("/api/mcp/invoke", methods=["POST"])
def api_mcp_invoke():
    data = request.get_json(silent=True) or {}
    server_id = str(data.get("server_id", "fs-os")).strip()
    tool_name = str(data.get("tool", "")).strip()
    arguments = data.get("arguments") if isinstance(data.get("arguments"), dict) else {}
    dry_run = bool(data.get("dry_run", True))
    if not tool_name:
        return jsonify({"ok": False, "error": "Missing tool name"}), 400
    result = invoke_mcp_tool(server_id, tool_name, arguments, dry_run=dry_run)
    return jsonify(result), (200 if result.get("ok") else 400)


@app.route("/api/rig/preview", methods=["POST"])
def api_rig_preview():
    data = request.get_json(silent=True) or {}
    rig_name = str(data.get("rig_name", "Flyover Session Rig")).strip()
    include_ids = data.get("include_ids") if isinstance(data.get("include_ids"), list) else []
    description = str(data.get("description", "")).strip()
    res = preview_daw_rig(rig_name, include_ids, description)
    if "error" in res:
        return jsonify(res), 400
    return jsonify(res)


@app.route("/api/reload-context", methods=["POST"])
def reload_context():
    ctx = get_compact_studio_context(force=True)
    return jsonify({"ok": True, "length": len(ctx), "approx_tokens": len(ctx) // 4})


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    history = data.get("history") if isinstance(data.get("history"), list) else []
    api_key = str(data.get("api_key", "")).strip()
    provider = str(data.get("provider", "openai")).strip().lower()
    mode = str(data.get("mode", "Studio Tech")).strip()
    ollama_url = str(data.get("ollama_url", "http://127.0.0.1:11434")).strip()
    ollama_model = str(data.get("ollama_model", "llama3.2")).strip()

    if not message:
        return jsonify({"error": "Empty message"}), 400
    if provider != "ollama" and not api_key:
        return jsonify({"error": "No API key configured. Open Settings to add one (or switch to local Ollama).", "needs_key": True}), 400

    system_prompt = (
        "You are the Flyover Studio OS assistant — an expert AI managing a working music studio. "
        f"Active operating mode: {mode}.\n"
        "Respect binding studio policy in Cursor Docs/context/rules/ (never tell the user to modify rules files "
        "without explicit approval; binary media is immutable; secrets stay in .secrets/). "
        "Ground recommendations in the verified studio hardware, MIDI channel map, NeuralMix Studio 2.8 "
        "(17 native JUCE 8 plugins + 32 built-in DSP), third-party plugin cleanup strategy, and fs-maestro MCP integration.\n\n"
        + get_compact_studio_context()
    )

    try:
        if provider == "anthropic":
            return _chat_anthropic(api_key, system_prompt, history, message)
        if provider == "gemini":
            return _chat_gemini(api_key, system_prompt, history, message)
        if provider == "ollama":
            return _chat_ollama(ollama_url, ollama_model, system_prompt, history, message)
        return _chat_openai(api_key, system_prompt, history, message)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


def _chat_openai(api_key: str, system_prompt: str, history: list, message: str):
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    messages = [{"role": "system", "content": system_prompt}]
    for h in history[-20:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": str(h["content"])})
    messages.append({"role": "user", "content": message})
    resp = client.chat.completions.create(model="gpt-4o", messages=messages, max_tokens=2048, temperature=0.6)
    return jsonify({"response": resp.choices[0].message.content})


def _chat_anthropic(api_key: str, system_prompt: str, history: list, message: str):
    from anthropic import Anthropic

    client = Anthropic(api_key=api_key)
    messages = []
    for h in history[-20:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": str(h["content"])})
    messages.append({"role": "user", "content": message})
    resp = client.messages.create(
        model="claude-sonnet-4-20250514",
        system=system_prompt,
        messages=messages,
        max_tokens=2048,
    )
    return jsonify({"response": resp.content[0].text})


def _chat_gemini(api_key: str, system_prompt: str, history: list, message: str):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    contents = []
    for h in history[-20:]:
        role = "model" if h.get("role") == "assistant" else "user"
        if h.get("content"):
            contents.append({"role": role, "parts": [{"text": str(h["content"])}]})
    contents.append({"role": "user", "parts": [{"text": message}]})
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return jsonify({"response": text})


def _chat_ollama(base_url: str, model: str, system_prompt: str, history: list, message: str):
    url = base_url.rstrip("/") + "/api/chat"
    messages = [{"role": "system", "content": system_prompt}]
    for h in history[-20:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": str(h["content"])})
    messages.append({"role": "user", "content": message})
    req = urllib.request.Request(
        url,
        data=json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return jsonify({"response": data.get("message", {}).get("content", "")})


if __name__ == "__main__":
    port = int(os.environ.get("FS_OS_PORT", "5050"))
    host = os.environ.get("FS_OS_HOST", "127.0.0.1")
    debug = os.environ.get("FS_OS_DEBUG", "0") == "1"
    print()
    print("  ╔══════════════════════════════════════════════════════╗")
    print("  ║   FLYOVER STUDIO OS — Dashboard v2                   ║")
    print(f"  ║   http://{host}:{port:<40}║")
    print("  ╚══════════════════════════════════════════════════════╝")
    print()
    app.run(debug=debug, port=port, host=host)
