"""Flyover Studio OS — Studio Data, Security & Integrity Helpers.

Reads canonical markdown inventories, context docs, project folders,
NeuralMix plugin specs, and provides hardened document loading, HTML
sanitization, DAW rig previewing, and studio integrity checks.
"""

from __future__ import annotations

import html
import importlib.util
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import markdown as md_lib

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Explicit allowlist of top-level directories/files readable via /api/document.
ALLOWED_DOC_ROOTS = (
    "Cursor Docs",
    "Projects",
    "FS-Plugin-List",
    "docs",
    "config",
    "tools",
    "Joue",
    "Plinky",
    "Zynthian",
    "README.md",
)

# Non-negotiable Rule 09 denylist — never serve secrets or git internals.
BLOCKED_SEGMENTS = frozenset({".secrets", ".git", ".venv", "__pycache__", "node_modules"})
BLOCKED_SUFFIXES = frozenset({".env", ".key", ".pem", ".p12", ".pfx"})


# ---------------------------------------------------------------------------
# Text & HTML Safety Helpers
# ---------------------------------------------------------------------------

def strip_md(text: str) -> str:
    """Remove inline markdown bold/italic/code markers for plain display."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    return text.strip()


def sanitize_html(raw_html: str) -> str:
    """Strip unsafe script/iframe/object tags and inline event handlers.

    Defense-in-depth alongside client-side Sanitizer API / DOM sanitizer.
    """
    cleaned = re.sub(
        r"(?is)<\s*(script|iframe|object|embed|style|link|meta|base|form)[^>]*>.*?<\s*/\s*\1\s*>",
        "",
        raw_html,
    )
    cleaned = re.sub(
        r"(?is)<\s*(script|iframe|object|embed|style|link|meta|base|input|button)\b[^>]*/?>",
        "",
        cleaned,
    )
    # Remove inline event handlers (onclick=, onerror=, etc.)
    cleaned = re.sub(r"""(?i)\s+on[a-z]+\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)""", "", cleaned)
    # Neutralize javascript:/vbscript:/data:text/html URIs in href/src
    cleaned = re.sub(
        r"""(?i)(href|src)\s*=\s*(["'])\s*(?:javascript|vbscript|data\s*:\s*text/html)[^"']*\2""",
        r'\1="#"',
        cleaned,
    )
    return cleaned


def render_markdown(text: str) -> str:
    rendered = md_lib.markdown(text, extensions=["tables", "fenced_code", "toc"])
    return sanitize_html(rendered)


def resolve_safe_doc_path(rel_path: str) -> Path | None:
    """Resolve a relative studio doc path strictly inside allowlisted roots.

    Returns None for path traversal, symlink escapes, .secrets/, or blocked files.
    """
    if not rel_path or "\x00" in rel_path:
        return None
    normalized = rel_path.replace("\\", "/").strip()
    if normalized.startswith("/") or ".." in Path(normalized).parts:
        return None

    parts = Path(normalized).parts
    if not parts:
        return None
    if any(seg in BLOCKED_SEGMENTS or seg.startswith(".env") for seg in parts):
        return None
    if parts[0] not in ALLOWED_DOC_ROOTS:
        return None

    candidate = (PROJECT_ROOT / normalized).resolve()
    try:
        rel_resolved = candidate.relative_to(PROJECT_ROOT.resolve())
    except ValueError:
        return None

    if any(seg in BLOCKED_SEGMENTS or seg.startswith(".env") for seg in rel_resolved.parts):
        return None
    if candidate.suffix.lower() in BLOCKED_SUFFIXES:
        return None
    if not candidate.is_file():
        return None
    return candidate


def load_markdown(rel_path: str) -> str | None:
    path = resolve_safe_doc_path(rel_path)
    if path is None:
        return None
    return path.read_text(encoding="utf-8", errors="replace")


def parse_md_table(text: str) -> list[dict[str, str]]:
    """Parse the first markdown table in text into a list of dicts."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 3:
        return []
    headers = [h.strip() for h in lines[0].split("|")[1:-1]]
    rows: list[dict[str, str]] = []
    for line in lines[2:]:
        if re.match(r"^\|\s*:?-{2,}", line):
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) == len(headers):
            rows.append({h: strip_md(c) for h, c in zip(headers, cells)})
    return rows


# ---------------------------------------------------------------------------
# Studio Data Loaders
# ---------------------------------------------------------------------------

def scan_documents() -> dict[str, list[dict[str, str]]]:
    result: dict[str, list[dict[str, str]]] = {}

    docs_root = PROJECT_ROOT / "Cursor Docs"
    if docs_root.is_dir():
        for md in sorted(docs_root.rglob("*.md")):
            rel = md.relative_to(PROJECT_ROOT)
            p = rel.parts
            if len(p) >= 4 and p[1] == "context" and p[2] == "rules":
                category = "rules"
            elif len(p) > 2:
                category = p[1]
            else:
                category = "root"
            result.setdefault(category, []).append(
                {
                    "name": md.stem.replace("-", " ").replace("_", " ").title(),
                    "path": rel.as_posix(),
                    "filename": md.name,
                    "modified": datetime.fromtimestamp(md.stat().st_mtime).strftime("%Y-%m-%d"),
                }
            )

    # Also expose top-level architecture / strategy docs
    extra_dirs = [("docs", "roadmap"), ("FS-Plugin-List", "plugins")]
    for folder, category in extra_dirs:
        d = PROJECT_ROOT / folder
        if d.is_dir():
            for md in sorted(d.glob("*.md")):
                rel = md.relative_to(PROJECT_ROOT)
                result.setdefault(category, []).append(
                    {
                        "name": md.stem.replace("-", " ").replace("_", " ").title(),
                        "path": rel.as_posix(),
                        "filename": md.name,
                        "modified": datetime.fromtimestamp(md.stat().st_mtime).strftime("%Y-%m-%d"),
                    }
                )

    return result


def get_equipment() -> list[dict[str, str]]:
    text = load_markdown("Cursor Docs/inventories/hardware-inventory.md")
    return parse_md_table(text) if text else []


def get_software() -> list[dict[str, str]]:
    text = load_markdown("Cursor Docs/inventories/software-inventory.md")
    return parse_md_table(text) if text else []


def get_projects() -> list[dict[str, Any]]:
    """Discover all artist projects and songs with exact verified markdown paths."""
    projects_dir = PROJECT_ROOT / "Projects"
    result: list[dict[str, Any]] = []
    if not projects_dir.is_dir():
        return result

    for d in sorted(projects_dir.iterdir()):
        if not d.is_dir() or d.name.startswith("."):
            continue
        songs: list[dict[str, Any]] = []
        for sub in sorted(d.iterdir()):
            if not sub.is_dir() or sub.name.startswith("."):
                continue
            ctx_files = sorted(sub.glob("*context*.md"))
            scratch_dir = sub / "scratch"
            scratch_files = (
                [
                    {
                        "name": f.stem.replace("_", " ").replace("-", " ").title(),
                        "filename": f.name,
                        "path": f.relative_to(PROJECT_ROOT).as_posix(),
                    }
                    for f in sorted(scratch_dir.glob("*.md"))
                ]
                if scratch_dir.is_dir()
                else []
            )
            songs.append(
                {
                    "name": sub.name,
                    "has_context": bool(ctx_files),
                    "context_path": ctx_files[0].relative_to(PROJECT_ROOT).as_posix() if ctx_files else None,
                    "has_scratch": bool(scratch_files),
                    "scratch_files": scratch_files,
                    "path": sub.relative_to(PROJECT_ROOT).as_posix(),
                }
            )
        artist_ctx = sorted(d.glob("*context*.md"))
        result.append(
            {
                "artist": d.name,
                "songs": songs,
                "path": d.relative_to(PROJECT_ROOT).as_posix(),
                "has_context": bool(artist_ctx),
                "context_path": artist_ctx[0].relative_to(PROJECT_ROOT).as_posix() if artist_ctx else None,
            }
        )
    return result


def get_midi_channels() -> list[dict[str, str]]:
    text = load_markdown("Cursor Docs/context/midi-device-layout.md")
    if not text:
        return []
    channels: list[dict[str, str]] = []
    in_channel_table = False
    for line in text.splitlines():
        stripped = line.strip()
        if "| Ch |" in stripped:
            in_channel_table = True
            continue
        if in_channel_table:
            if not stripped.startswith("|"):
                break
            if stripped.startswith("|--") or stripped.startswith("| --"):
                continue
            cells = [c.strip() for c in stripped.split("|")[1:-1]]
            if len(cells) >= 3:
                ch = strip_md(cells[0])
                if ch:
                    ctx_val = strip_md(cells[2]) if len(cells) > 2 else ""
                    bus = "DIN" if "DIN" in ctx_val.upper() or "UM-1" in ctx_val.upper() else "USB"
                    if ch in ("10", "16"):
                        bus = "ANY" if ch == "10" else "RSV"
                    channels.append(
                        {
                            "channel": ch,
                            "assignment": strip_md(cells[1]),
                            "context": ctx_val,
                            "rationale": strip_md(cells[3]) if len(cells) > 3 else "",
                            "bus": bus,
                        }
                    )
    return channels


def get_plugins() -> dict[str, Any]:
    """Load NeuralMix 17 native JUCE 8 plugins + 3rd-party studio highlights & counts."""
    nm_text = load_markdown("Cursor Docs/inventories/neuralmix-plugins.md") or ""
    nm_rows = parse_md_table(nm_text)

    juce_plugins: list[dict[str, str]] = []
    for row in nm_rows:
        tier_raw = row.get("CPU Tier", "Green").lower()
        tier = "red" if "red" in tier_raw else ("yellow" if "yellow" in tier_raw else "green")
        juce_plugins.append(
            {
                "id": row.get("ID", ""),
                "name": row.get("Plugin", ""),
                "vendor": "FS-Tech (NeuralMix)",
                "source": "juce",
                "category": row.get("Category", ""),
                "formats": row.get("Formats", "VST3, AU"),
                "cpu_tier": tier,
                "readiness": row.get("NeuralMix Readiness", "Native"),
                "role": row.get("Role / Studio Tie-In", ""),
                "status": row.get("Status", "Active"),
            }
        )

    # Curated core third-party studio anchors from Flyover_Studios_Plugin_Cleanup_Strategy.md
    third_party_core = [
        {
            "id": "3P-FF-01",
            "name": "FabFilter Pro-Q",
            "vendor": "FabFilter",
            "source": "3p",
            "category": "Equalizer",
            "formats": "VST3 Stereo",
            "cpu_tier": "green",
            "readiness": "Phase 10 Safe",
            "role": "Default mix template EQ (Phase 5 & Phase 8)",
            "status": "Active",
        },
        {
            "id": "3P-WV-01",
            "name": "Waves CLA-76",
            "vendor": "Waves",
            "source": "3p",
            "category": "Dynamics",
            "formats": "VST3 Stereo",
            "cpu_tier": "green",
            "readiness": "Phase 10 Safe",
            "role": "Default mix template FET compressor (Phase 8)",
            "status": "Active",
        },
        {
            "id": "3P-WV-02",
            "name": "Waves Vocal Rider / Tune RT",
            "vendor": "Waves",
            "source": "3p",
            "category": "Vocal Live",
            "formats": "VST3, AU Stereo",
            "cpu_tier": "green",
            "readiness": "Live-Critical AU",
            "role": "Explicit live-critical AU exception (Phase 1 & 2)",
            "status": "Active",
        },
        {
            "id": "3P-WV-03",
            "name": "Waves H-Delay",
            "vendor": "Waves",
            "source": "3p",
            "category": "Delay",
            "formats": "VST3 Stereo",
            "cpu_tier": "green",
            "readiness": "Phase 10 Safe",
            "role": "Default mix template delay send (Phase 8)",
            "status": "Active",
        },
        {
            "id": "3P-IZ-01",
            "name": "iZotope Neutron & Ozone (Full)",
            "vendor": "iZotope",
            "source": "3p",
            "category": "Mix / Master",
            "formats": "VST3 Stereo",
            "cpu_tier": "yellow",
            "readiness": "Studio Only",
            "role": "Rationalized full suites + Tonal Balance & Relay (Phase 6)",
            "status": "Active",
        },
        {
            "id": "3P-NI-01",
            "name": "NI Maschine 3 & Raum",
            "vendor": "Native Instruments",
            "source": "3p",
            "category": "Host / Reverb",
            "formats": "VST3, Standalone",
            "cpu_tier": "green",
            "readiness": "Phase 10 Safe",
            "role": "HW-009 beat host + default mix template reverb send (Phase 4 & 8)",
            "status": "Active",
        },
        {
            "id": "3P-IEM-01",
            "name": "IEM Ambisonic Suite (21 FX)",
            "vendor": "IEM",
            "source": "3p",
            "category": "Spatial 3D",
            "formats": "VST3",
            "cpu_tier": "red",
            "readiness": "Heavy Spatial",
            "role": "Spatial / ambisonic tooling alongside NeuralAmbiAlice (NMAA)",
            "status": "Active",
        },
    ]

    all_items = juce_plugins + third_party_core
    return {
        "items": all_items,
        "counts": {
            "neuralmix_juce": len(juce_plugins),
            "neuralmix_bundles": len(juce_plugins) * 2,
            "neuralmix_builtin_dsp": 32,
            "third_party_effects": 191,
            "third_party_instruments": 30,
            "ni_library": 105,
            "total_ecosystem": len(juce_plugins) + 32 + 191 + 30 + 105,
        },
        "tier_breakdown": {
            "green": sum(1 for p in juce_plugins if p["cpu_tier"] == "green"),
            "yellow": sum(1 for p in juce_plugins if p["cpu_tier"] == "yellow"),
            "red": sum(1 for p in juce_plugins if p["cpu_tier"] == "red"),
        },
    }


# ---------------------------------------------------------------------------
# DAW Rig Generator Bridge (Safe In-Process Preview)
# ---------------------------------------------------------------------------

def _load_daw_rig_module():
    rig_dir = PROJECT_ROOT / "tools" / "daw-rig-generator"
    gen_path = rig_dir / "generate_daw_rig.py"
    prof_path = rig_dir / "hw_profiles.py"
    if not gen_path.is_file() or not prof_path.is_file():
        return None, None

    prof_spec = importlib.util.spec_from_file_location("hw_profiles", prof_path)
    prof_mod = importlib.util.module_from_spec(prof_spec)
    prof_spec.loader.exec_module(prof_mod)

    import sys
    sys.modules["hw_profiles"] = prof_mod

    gen_spec = importlib.util.spec_from_file_location("generate_daw_rig", gen_path)
    gen_mod = importlib.util.module_from_spec(gen_spec)
    gen_spec.loader.exec_module(gen_mod)
    return gen_mod, prof_mod


def preview_daw_rig(rig_name: str, include_ids: list[str], description: str = "") -> dict[str, Any]:
    """Generate live Studio One + Logic Pro setup markdown without writing files."""
    gen_mod, _ = _load_daw_rig_module()
    if gen_mod is None:
        return {"error": "tools/daw-rig-generator not found"}

    inv_path = PROJECT_ROOT / "Cursor Docs" / "inventories" / "hardware-inventory.md"
    inventory = gen_mod.parse_inventory(inv_path)
    norm_ids = gen_mod.normalize_include_ids(include_ids)
    tracks = gen_mod.collect_midi_tracks(norm_ids, [])
    so_md, logic_md = gen_mod.build_markdown(
        rig_name or "Flyover Session Rig",
        description or "Generated live from Flyover Studio OS Dashboard.",
        norm_ids,
        inventory,
        tracks,
        {},
    )
    return {
        "rig_name": rig_name or "Flyover Session Rig",
        "include_ids": sorted(norm_ids),
        "tracks": tracks,
        "track_count": len(tracks),
        "studio_one_md": so_md,
        "logic_pro_md": logic_md,
    }


# ---------------------------------------------------------------------------
# Studio Integrity Auditor
# ---------------------------------------------------------------------------

def audit_studio_integrity() -> dict[str, Any]:
    """Run live non-destructive integrity checks across the fs-os repository."""
    equipment = get_equipment()
    projects = get_projects()
    midi_channels = get_midi_channels()
    plugins = get_plugins()

    # Verify all discovered project context files actually resolve safely
    broken_project_links: list[str] = []
    for p in projects:
        if p["context_path"] and resolve_safe_doc_path(p["context_path"]) is None:
            broken_project_links.append(p["context_path"])
        for s in p["songs"]:
            if s["context_path"] and resolve_safe_doc_path(s["context_path"]) is None:
                broken_project_links.append(s["context_path"])

    # Verify HW-xxx parity with tools/daw-rig-generator/hw_profiles.py
    _, prof_mod = _load_daw_rig_module()
    inv_hw_ids = {e.get("ID", "") for e in equipment if e.get("ID", "").startswith("HW-")}
    mapped_ids: set[str] = set()
    if prof_mod is not None:
        mapped_ids = (
            set(prof_mod.EQUIPMENT_PROFILES.keys())
            | set(prof_mod.JOUE_OVERLAY_IDS)
            | set(prof_mod.SKIP_STANDALONE_MIDI_TRACK)
        )
    unmapped_hw = sorted(inv_hw_ids - mapped_ids)

    # Count TBD markers across Cursor Docs & Projects
    tbd_total = 0
    for folder in ("Cursor Docs", "Projects"):
        d = PROJECT_ROOT / folder
        if d.is_dir():
            for md in d.rglob("*.md"):
                txt = md.read_text(encoding="utf-8", errors="replace")
                tbd_total += len(re.findall(r"\bTBD\b", txt))

    # Confirm .secrets/ is strictly blocked by resolve_safe_doc_path
    secrets_blocked = resolve_safe_doc_path(".secrets/license-keys.md") is None

    return {
        "secrets_isolated": secrets_blocked,
        "broken_project_links": broken_project_links,
        "hardware_count": len(inv_hw_ids),
        "hardware_unmapped_in_rig_gen": unmapped_hw,
        "midi_channels_mapped": len(midi_channels),
        "neuralmix_juce_cataloged": plugins["counts"]["neuralmix_juce"],
        "tbd_markers": tbd_total,
        "status": "healthy" if secrets_blocked and not broken_project_links and not unmapped_hw else "attention",
    }


# ---------------------------------------------------------------------------
# Compact Studio Context Builder (Replaces 37k-token raw dump)
# ---------------------------------------------------------------------------

_context_cache: tuple[float, str] | None = None


def _latest_docs_mtime() -> float:
    latest = 0.0
    for folder in ("Cursor Docs", "Projects", "docs", "FS-Plugin-List"):
        d = PROJECT_ROOT / folder
        if d.is_dir():
            for md in d.rglob("*.md"):
                try:
                    mt = md.stat().st_mtime
                    if mt > latest:
                        latest = mt
                except OSError:
                    continue
    return latest


def get_compact_studio_context(force: bool = False) -> str:
    """Build a lean, structured studio system context (~3–5k tokens) with auto mtime invalidation."""
    global _context_cache
    mtime = _latest_docs_mtime()
    if not force and _context_cache is not None and _context_cache[0] == mtime:
        return _context_cache[1]

    eq = get_equipment()
    sw = get_software()
    midi = get_midi_channels()
    projs = get_projects()
    plugs = get_plugins()

    lines = [
        "=== FLYOVER STUDIO OS — COMPACT STUDIO INDEX ===",
        "Binding policy: Follow Cursor Docs/context/rules/ (00–09). Never edit rules/* or .cursor/rules/*.mdc without explicit owner approval. Binary media (UF2/HFE/IMG/ZIP/XLSX/PDF) is immutable. Never commit secrets (.secrets/ is gitignored).",
        "Operating modes: Librarian, Studio Tech, Sound Design, Songwriting, Session Prep.",
        "",
        "## Hardware Inventory (HW-001..HW-018)",
    ]
    for e in eq:
        lines.append(
            f"- {e.get('ID')}: {e.get('Manufacturer')} {e.get('Model / item')} ({e.get('Category')}) — {e.get('Role')[:100]} [{e.get('Status')}]"
        )

    lines.append("\n## Software & Connected Services")
    for s in sw:
        lines.append(f"- {s.get('ID')}: {s.get('Vendor')} {s.get('Product')} ({s.get('Version')}) — {s.get('Role')[:110]}")

    lines.append("\n## Studio MIDI Channel Map (1–16)")
    for c in midi:
        lines.append(f"- Ch {c['channel']} [{c['bus']}]: {c['assignment']} ({c['context']})")

    lines.append("\n## NeuralMix Studio 2.8 Native JUCE 8 Plugins (17 plugins / 34 VST3+AU bundles)")
    for p in plugs["items"]:
        if p["source"] == "juce":
            lines.append(f"- {p['id']} {p['name']} [{p['category']}, {p['cpu_tier'].upper()}]: {p['role']}")
    lines.append(
        "Third-party catalog summary: 191 Effects, 30 Instruments, 105 NI Library products (VST3 Stereo default keep-format; AU Stereo kept for live-critical Waves Vocal Rider & Tune RT)."
    )

    lines.append("\n## Active Creative Projects")
    for p in projs:
        song_names = ", ".join(s["name"] for s in p["songs"]) or "artist-level context"
        lines.append(f"- {p['artist']} ({p['context_path'] or 'no ctx'}): {song_names}")

    ctx = "\n".join(lines)
    _context_cache = (mtime, ctx)
    return ctx


def escape_html_text(text: str) -> str:
    return html.escape(text, quote=True)
