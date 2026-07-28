"""Flyover Studio OS — Dashboard

Local web application for managing the Flyover Studios ecosystem.
Run with: python app.py  (or use launch.sh for automatic venv setup)
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime

from flask import Flask, render_template, jsonify, request
import markdown as md_lib

app = Flask(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def strip_md(text):
    """Remove markdown bold/italic/code markers for plain display."""
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    return text.strip()


def load_markdown(rel_path):
    full = PROJECT_ROOT / rel_path
    if full.is_file():
        return full.read_text(encoding='utf-8', errors='replace')
    return None


def render_markdown(text):
    return md_lib.markdown(text, extensions=['tables', 'fenced_code', 'toc'])


def parse_md_table(text):
    """Parse a markdown table into a list of dicts. Skips header separator."""
    lines = [l.strip() for l in text.splitlines() if l.strip().startswith('|')]
    if len(lines) < 3:
        return []
    headers = [h.strip() for h in lines[0].split('|')[1:-1]]
    rows = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.split('|')[1:-1]]
        if len(cells) == len(headers):
            rows.append({h: strip_md(c) for h, c in zip(headers, cells)})
    return rows


# ---------------------------------------------------------------------------
# Data loaders (read from project markdown files)
# ---------------------------------------------------------------------------

def scan_documents():
    docs_root = PROJECT_ROOT / 'Cursor Docs'
    result = {}
    if not docs_root.is_dir():
        return result
    for md in sorted(docs_root.rglob('*.md')):
        rel = md.relative_to(PROJECT_ROOT)
        p = rel.parts
        if len(p) >= 4 and p[0] == 'Cursor Docs' and p[1] == 'context' and p[2] == 'rules':
            category = 'rules'
        elif len(p) > 2:
            category = p[1]
        else:
            category = 'root'
        result.setdefault(category, []).append({
            'name': md.stem.replace('-', ' ').replace('_', ' ').title(),
            'path': str(rel),
            'filename': md.name,
            'modified': datetime.fromtimestamp(md.stat().st_mtime).strftime('%Y-%m-%d'),
        })
    return result


def get_equipment():
    text = load_markdown('Cursor Docs/inventories/hardware-inventory.md')
    return parse_md_table(text) if text else []


def get_software():
    text = load_markdown('Cursor Docs/inventories/software-inventory.md')
    return parse_md_table(text) if text else []


def get_projects():
    projects_dir = PROJECT_ROOT / 'Projects'
    result = []
    if not projects_dir.is_dir():
        return result
    for d in sorted(projects_dir.iterdir()):
        if not d.is_dir() or d.name.startswith('.'):
            continue
        songs = []
        for sub in sorted(d.iterdir()):
            if not sub.is_dir() or sub.name.startswith('.'):
                continue
            ctx_files = list(sub.glob('*context*.md'))
            scratch = (sub / 'scratch').is_dir()
            songs.append({
                'name': sub.name,
                'has_context': bool(ctx_files),
                'has_scratch': scratch,
                'path': str(sub.relative_to(PROJECT_ROOT)),
            })
        ctx = list(d.glob('*context*.md'))
        result.append({
            'artist': d.name,
            'songs': songs,
            'path': str(d.relative_to(PROJECT_ROOT)),
            'has_context': bool(ctx),
        })
    return result


def get_midi_channels():
    text = load_markdown('Cursor Docs/context/midi-device-layout.md')
    if not text:
        return []
    channels = []
    in_channel_table = False
    for line in text.splitlines():
        stripped = line.strip()
        if '| Ch |' in stripped:
            in_channel_table = True
            continue
        if in_channel_table:
            if not stripped.startswith('|'):
                break
            if stripped.startswith('|--') or stripped.startswith('| --'):
                continue
            cells = [c.strip() for c in stripped.split('|')[1:-1]]
            if len(cells) >= 3:
                ch = strip_md(cells[0])
                if ch:
                    channels.append({
                        'channel': ch,
                        'assignment': strip_md(cells[1]),
                        'context': strip_md(cells[2]) if len(cells) > 2 else '',
                        'rationale': strip_md(cells[3]) if len(cells) > 3 else '',
                    })
    return channels


def get_module_status():
    """Load module completion / integration status for the Modules dashboard page."""
    path = PROJECT_ROOT / 'Cursor Docs' / 'inventories' / 'module-status.json'
    if not path.is_file():
        return {'updated': None, 'modules': [], 'averages': {}, 'by_category': {}}
    data = json.loads(path.read_text(encoding='utf-8'))
    modules = data.get('modules', [])

    def avg(key):
        if not modules:
            return 0
        return round(sum(m.get(key, 0) for m in modules) / len(modules))

    by_category = {}
    for m in modules:
        by_category.setdefault(m.get('category', 'Other'), []).append(m)

    for m in modules:
        for key in ('code_completion', 'docs_completion', 'integration'):
            pct = int(m.get(key, 0))
            if pct >= 67:
                m[f'{key}_level'] = 'high'
            elif pct >= 34:
                m[f'{key}_level'] = 'mid'
            else:
                m[f'{key}_level'] = 'low'

    return {
        'updated': data.get('updated'),
        'audit_doc': data.get('audit_doc', ''),
        'modules': modules,
        'averages': {
            'code': avg('code_completion'),
            'docs': avg('docs_completion'),
            'integration': avg('integration'),
            'count': len(modules),
        },
        'by_category': by_category,
    }


def get_studio_context():
    """Build the full studio context string for the chatbot system prompt."""
    parts = []
    ctx_root = PROJECT_ROOT / 'Cursor Docs' / 'context'
    rules_idx = ctx_root / 'rules.md'
    rules_dir = ctx_root / 'rules'
    if rules_idx.is_file():
        parts.append(
            "=== STUDIO_RULES_INDEX: rules.md ===\n"
            + rules_idx.read_text(encoding='utf-8', errors='replace')
        )
    if rules_dir.is_dir():
        for f in sorted(rules_dir.glob('*.md')):
            parts.append(
                f"=== STUDIO_RULE: {f.name} ===\n"
                + f.read_text(encoding='utf-8', errors='replace')
            )
    for folder, label in [
        ('.cursor/rules', 'RULE'),
        ('Cursor Docs/context', 'CONTEXT'),
        ('Cursor Docs/inventories', 'INVENTORY'),
        ('Cursor Docs/workflows', 'WORKFLOW'),
        ('Cursor Docs/templates', 'TEMPLATE'),
        ('Cursor Docs/roadmaps', 'ROADMAP'),
    ]:
        d = PROJECT_ROOT / folder
        if not d.is_dir():
            continue
        if label == 'CONTEXT':
            for f in sorted(d.glob('*.md')):
                if f.name == 'rules.md':
                    continue
                parts.append(
                    f"=== {label}: {f.stem} ===\n"
                    + f.read_text(encoding='utf-8', errors='replace')
                )
        elif label == 'RULE':
            for f in sorted(d.glob('*.mdc')):
                parts.append(
                    f"=== {label}: {f.stem} ===\n"
                    + f.read_text(encoding='utf-8', errors='replace')
                )
        elif label == 'ROADMAP':
            for f in sorted(d.rglob('*.md')):
                parts.append(
                    f"=== {label}: {f.relative_to(d)} ===\n"
                    + f.read_text(encoding='utf-8', errors='replace')
                )
        else:
            for f in sorted(d.glob('*.md')):
                parts.append(
                    f"=== {label}: {f.stem} ===\n"
                    + f.read_text(encoding='utf-8', errors='replace')
                )

    proj_dir = PROJECT_ROOT / 'Projects'
    if proj_dir.is_dir():
        for f in sorted(proj_dir.rglob('*context*.md')):
            rel = f.relative_to(PROJECT_ROOT)
            parts.append(f"=== PROJECT: {rel} ===\n{f.read_text(encoding='utf-8', errors='replace')}")

    return '\n\n'.join(parts)


# Cache context on first request (it's all local files, fast to reload)
_context_cache = None

def cached_context():
    global _context_cache
    if _context_cache is None:
        _context_cache = get_studio_context()
    return _context_cache


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route('/')
def dashboard():
    equipment = get_equipment()
    software = get_software()
    projects = get_projects()
    documents = scan_documents()
    midi_channels = get_midi_channels()
    module_status = get_module_status()

    total_songs = sum(len(p['songs']) for p in projects)
    total_docs = sum(len(dl) for dl in documents.values())
    active_hw = sum(1 for e in equipment if 'Active' in e.get('Status', ''))

    stats = {
        'equipment': len(equipment),
        'active_hw': active_hw,
        'songs': total_songs,
        'artists': len(projects),
        'documents': total_docs,
        'midi_channels': len(midi_channels),
        'modules': module_status['averages'].get('count', 0),
        'avg_integration': module_status['averages'].get('integration', 0),
    }

    return render_template('index.html',
        equipment=equipment,
        software=software,
        projects=projects,
        documents=documents,
        midi_channels=midi_channels,
        module_status=module_status,
        stats=stats,
    )


@app.route('/api/modules')
def api_modules():
    return jsonify(get_module_status())


@app.route('/api/document')
def api_document():
    filepath = request.args.get('path', '')
    if '..' in filepath or filepath.startswith('/'):
        return jsonify({'error': 'Invalid path'}), 400
    text = load_markdown(filepath)
    if text is None:
        return jsonify({'error': 'File not found'}), 404
    return jsonify({'path': filepath, 'raw': text, 'html': render_markdown(text)})


@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json()
    message = data.get('message', '').strip()
    history = data.get('history', [])
    api_key = data.get('api_key', '')
    provider = data.get('provider', 'openai')

    if not api_key:
        return jsonify({'error': 'No API key configured. Open Settings to add one.', 'needs_key': True}), 400
    if not message:
        return jsonify({'error': 'Empty message'}), 400

    system_prompt = (
        "You are the Flyover Studio OS assistant — an expert AI that manages and advises on "
        "everything in a working music studio. You have complete knowledge of the studio's "
        "equipment, MIDI routing, projects, documentation, and workflows.\n\n"
        "The context includes STUDIO_RULES and STUDIO_RULES_INDEX sections — these are "
        "binding policy. Follow them. Never tell the user to change those rule files unless "
        "they explicitly want to update policy; if they ask you to edit rules, confirm approval first.\n\n"
        "Answer questions accurately based on the studio context below. Be concise but thorough. "
        "When suggesting changes, be specific about which documents or settings to update.\n\n"
        "Studio operating modes: Librarian, Studio Tech, Sound Design, Songwriting, Session Prep.\n\n"
        + cached_context()
    )

    try:
        if provider == 'anthropic':
            return _chat_anthropic(api_key, system_prompt, history, message)
        return _chat_openai(api_key, system_prompt, history, message)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _chat_openai(api_key, system_prompt, history, message):
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    messages = [{'role': 'system', 'content': system_prompt}]
    for h in history[-20:]:
        messages.append({'role': h['role'], 'content': h['content']})
    messages.append({'role': 'user', 'content': message})
    resp = client.chat.completions.create(model='gpt-4o', messages=messages, max_tokens=2048, temperature=0.7)
    return jsonify({'response': resp.choices[0].message.content})


def _chat_anthropic(api_key, system_prompt, history, message):
    from anthropic import Anthropic
    client = Anthropic(api_key=api_key)
    messages = []
    for h in history[-20:]:
        messages.append({'role': h['role'], 'content': h['content']})
    messages.append({'role': 'user', 'content': message})
    resp = client.messages.create(model='claude-sonnet-4-20250514', system=system_prompt, messages=messages, max_tokens=2048)
    return jsonify({'response': resp.content[0].text})


@app.route('/api/reload-context', methods=['POST'])
def reload_context():
    """Force-reload the studio context cache (e.g. after editing docs)."""
    global _context_cache
    _context_cache = get_studio_context()
    return jsonify({'ok': True, 'length': len(_context_cache)})


# ---------------------------------------------------------------------------
# Voice / Live Conversation (disabled by default)
# ---------------------------------------------------------------------------

_voice_controller = None


def get_voice_controller():
    """Lazy-load dashboard voice controller from tools/voice-audio-interaction."""
    global _voice_controller
    if _voice_controller is not None:
        return _voice_controller
    import sys
    tools_path = PROJECT_ROOT / 'tools' / 'voice-audio-interaction'
    if str(tools_path) not in sys.path:
        sys.path.insert(0, str(tools_path))
    from dashboard_config import DashboardController
    config_path = PROJECT_ROOT / 'Cursor Docs' / 'config' / 'voice-audio-config.json'
    _voice_controller = DashboardController(config_path=config_path)
    return _voice_controller


@app.route('/api/voice/config', methods=['GET', 'POST'])
def api_voice_config():
    ctrl = get_voice_controller()
    if request.method == 'GET':
        return jsonify(ctrl.get_config())
    data = request.get_json(silent=True) or {}
    return jsonify(ctrl.update_config(data))


@app.route('/api/voice/status')
def api_voice_status():
    return jsonify(get_voice_controller().activation.status())


@app.route('/api/voice/live-conversation', methods=['POST'])
def api_voice_live_conversation():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get('enabled', False))
    return jsonify(get_voice_controller().toggle_live_conversation(enabled))


@app.route('/api/voice/ptt', methods=['POST'])
def api_voice_ptt():
    """Push-to-talk press/release from dashboard UI button."""
    data = request.get_json(silent=True) or {}
    active = bool(data.get('active', False))
    return jsonify(get_voice_controller().activation.set_push_to_talk(active))


@app.route('/api/voice/midi/learn', methods=['POST'])
def api_voice_midi_learn():
    data = request.get_json(silent=True) or {}
    armed = bool(data.get('armed', True))
    result = get_voice_controller().activation.arm_midi_learn(armed)
    get_voice_controller().config.save(get_voice_controller().config_path)
    return jsonify(result)


@app.route('/api/voice/midi/ingest', methods=['POST'])
def api_voice_midi_ingest():
    data = request.get_json(silent=True) or {}
    result = get_voice_controller().activation.ingest_midi_message(data)
    if result.get('learned'):
        get_voice_controller().config.save(get_voice_controller().config_path)
    return jsonify(result)


@app.route('/api/voice/dmx/learn', methods=['POST'])
def api_voice_dmx_learn():
    data = request.get_json(silent=True) or {}
    armed = bool(data.get('armed', True))
    result = get_voice_controller().activation.arm_dmx_learn(armed)
    get_voice_controller().config.save(get_voice_controller().config_path)
    return jsonify(result)


@app.route('/api/voice/dmx/ingest', methods=['POST'])
def api_voice_dmx_ingest():
    data = request.get_json(silent=True) or {}
    result = get_voice_controller().activation.ingest_dmx_frame(data)
    if result.get('learned'):
        get_voice_controller().config.save(get_voice_controller().config_path)
    return jsonify(result)


# ---------------------------------------------------------------------------
# Remote Access — WireGuard VPN + companion pairing (OFF by default)
# ---------------------------------------------------------------------------

_remote_manager = None


def get_remote_manager():
    global _remote_manager
    if _remote_manager is not None:
        return _remote_manager
    import sys
    tools_path = PROJECT_ROOT / 'tools' / 'remote-access'
    if str(tools_path) not in sys.path:
        sys.path.insert(0, str(tools_path))
    from remote_access import RemoteAccessManager
    state_path = PROJECT_ROOT / 'Cursor Docs' / 'config' / 'remote-access.json'
    _remote_manager = RemoteAccessManager(state_path=state_path, project_root=PROJECT_ROOT)
    return _remote_manager


@app.route('/api/remote/status')
def api_remote_status():
    return jsonify(get_remote_manager().status())


@app.route('/api/remote/setup', methods=['POST'])
def api_remote_setup():
    data = request.get_json(silent=True) or {}
    try:
        status = get_remote_manager().easy_setup(
            studio_name=data.get('studio_name', 'Flyover Studio'),
            endpoint_host=data.get('endpoint_host', ''),
            listen_port=int(data.get('listen_port', 51820)),
            api_port=int(data.get('api_port', 5050)),
        )
        return jsonify({'ok': True, **status})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/remote/enable', methods=['POST'])
def api_remote_enable():
    data = request.get_json(silent=True) or {}
    try:
        status = get_remote_manager().set_enabled(bool(data.get('enabled', False)))
        return jsonify({'ok': True, **status})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/remote/settings', methods=['POST'])
def api_remote_settings():
    data = request.get_json(silent=True) or {}
    return jsonify({'ok': True, **get_remote_manager().update_settings(data)})


@app.route('/api/remote/invite', methods=['POST'])
def api_remote_invite():
    data = request.get_json(silent=True) or {}
    try:
        result = get_remote_manager().create_companion_invite(
            device_name=data.get('device_name', 'Phone'),
            device_type=data.get('device_type', 'phone'),
            ttl_hours=int(data.get('ttl_hours', 72)),
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/remote/invite/<invite_id>')
def api_remote_invite_get(invite_id):
    try:
        return jsonify(get_remote_manager().get_invite_qr(invite_id))
    except KeyError:
        return jsonify({'ok': False, 'error': 'Invite not found'}), 404
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/remote/invite/<invite_id>/revoke', methods=['POST'])
def api_remote_invite_revoke(invite_id):
    return jsonify({'ok': True, **get_remote_manager().revoke_invite(invite_id)})


@app.route('/api/remote/peer/<peer_id>/revoke', methods=['POST'])
def api_remote_peer_revoke(peer_id):
    return jsonify({'ok': True, **get_remote_manager().revoke_peer(peer_id)})


@app.route('/api/remote/pair', methods=['POST'])
def api_remote_pair():
    """Companion app redeems an invite token after QR / invite accept."""
    data = request.get_json(silent=True) or {}
    token = data.get('invite_token') or data.get('token') or ''
    result = get_remote_manager().redeem_invite(token, data.get('device'))
    code = 200 if result.get('ok') else 400
    return jsonify(result), code


@app.route('/api/remote/apply-hint')
def api_remote_apply_hint():
    return jsonify(get_remote_manager().apply_hint())


# ---------------------------------------------------------------------------
# Studio Service — session ops (adapted from service-department)
# ---------------------------------------------------------------------------

_studio_service = None


def get_studio_service():
    global _studio_service
    if _studio_service is not None:
        return _studio_service
    import sys
    tools_path = PROJECT_ROOT / 'tools' / 'studio-service'
    if str(tools_path) not in sys.path:
        sys.path.insert(0, str(tools_path))
    from studio_service import StudioServiceManager
    _studio_service = StudioServiceManager()
    return _studio_service


@app.route('/api/studio-service/status')
def api_studio_service_status():
    return jsonify(get_studio_service().dashboard())


@app.route('/api/studio-service/list/<table>')
def api_studio_service_list(table):
    try:
        limit = int(request.args.get('limit', 100))
        return jsonify({'ok': True, 'table': table, 'rows': get_studio_service().store.list_table(table, limit)})
    except ValueError as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/clients', methods=['POST'])
def api_studio_service_create_client():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    if not name:
        return jsonify({'ok': False, 'error': 'name required'}), 400
    try:
        row = get_studio_service().store.create_client(
            name=name,
            phone=data.get('phone', ''),
            email=data.get('email', ''),
            notes=data.get('notes', ''),
        )
        return jsonify({'ok': True, 'client': row})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/sessions', methods=['POST'])
def api_studio_service_create_session():
    data = request.get_json(silent=True) or {}
    client_id = data.get('client_id')
    title = (data.get('title') or '').strip()
    if not client_id or not title:
        return jsonify({'ok': False, 'error': 'client_id and title required'}), 400
    try:
        row = get_studio_service().store.create_session(
            client_id=client_id,
            title=title,
            session_type=data.get('session_type', 'tracking'),
            room_id=data.get('room_id'),
            engineer_id=data.get('engineer_id'),
            scheduled_start=data.get('scheduled_start'),
            scheduled_end=data.get('scheduled_end'),
            notes=data.get('notes', ''),
            project_path=data.get('project_path', ''),
        )
        return jsonify({'ok': True, 'session': row})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/sessions/<session_id>/status', methods=['POST'])
def api_studio_service_session_status(session_id):
    data = request.get_json(silent=True) or {}
    status = data.get('status')
    if not status:
        return jsonify({'ok': False, 'error': 'status required'}), 400
    try:
        row = get_studio_service().store.update_session_status(session_id, status)
        return jsonify({'ok': True, 'session': row})
    except (ValueError, KeyError) as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/sessions/<session_id>/items', methods=['POST'])
def api_studio_service_session_item(session_id):
    data = request.get_json(silent=True) or {}
    description = (data.get('description') or '').strip()
    if not description and not data.get('inventory_id'):
        return jsonify({'ok': False, 'error': 'description or inventory_id required'}), 400
    try:
        row = get_studio_service().store.add_session_item(
            session_id=session_id,
            description=description,
            quantity=float(data.get('quantity', 1)),
            unit_price=float(data.get('unit_price', 0)),
            unit_cost=float(data.get('unit_cost', 0)),
            inventory_id=data.get('inventory_id'),
            source=data.get('source', 'STUDIO_STOCK'),
        )
        return jsonify({'ok': True, 'item': row})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/sessions/<session_id>/quote', methods=['POST'])
def api_studio_service_quote(session_id):
    try:
        row = get_studio_service().store.create_quote_from_session(session_id)
        return jsonify({'ok': True, 'quote': row})
    except KeyError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/quotes/<quote_id>/approve', methods=['POST'])
def api_studio_service_approve_quote(quote_id):
    try:
        row = get_studio_service().store.approve_quote(quote_id)
        return jsonify({'ok': True, 'quote': row})
    except KeyError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404


@app.route('/api/studio-service/sessions/<session_id>/invoice', methods=['POST'])
def api_studio_service_invoice(session_id):
    try:
        row = get_studio_service().store.create_invoice_from_session(session_id)
        return jsonify({'ok': True, 'invoice': row})
    except KeyError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/invoices/<invoice_id>/approve', methods=['POST'])
def api_studio_service_approve_invoice(invoice_id):
    try:
        row = get_studio_service().store.approve_invoice(invoice_id)
        return jsonify({'ok': True, 'invoice': row})
    except KeyError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404


@app.route('/api/studio-service/invoices/<invoice_id>/pay', methods=['POST'])
def api_studio_service_pay(invoice_id):
    data = request.get_json(silent=True) or {}
    try:
        amount = float(data.get('amount', 0))
        if amount <= 0:
            return jsonify({'ok': False, 'error': 'amount must be > 0'}), 400
        row = get_studio_service().store.record_payment(
            invoice_id, amount=amount, method=data.get('method', 'transfer')
        )
        return jsonify({'ok': True, 'payment': row})
    except KeyError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/communications', methods=['POST'])
def api_studio_service_draft_comm():
    data = request.get_json(silent=True) or {}
    subject = (data.get('subject') or '').strip()
    body = (data.get('body') or '').strip()
    if not subject or not body:
        return jsonify({'ok': False, 'error': 'subject and body required'}), 400
    try:
        row = get_studio_service().store.draft_communication(
            subject=subject,
            body=body,
            client_id=data.get('client_id'),
            session_id=data.get('session_id'),
            channel=data.get('channel', 'email'),
        )
        return jsonify({'ok': True, 'communication': row})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 400


@app.route('/api/studio-service/communications/<comm_id>/approve', methods=['POST'])
def api_studio_service_approve_comm(comm_id):
    try:
        row = get_studio_service().store.approve_communication(comm_id)
        return jsonify({'ok': True, 'communication': row})
    except KeyError as e:
        return jsonify({'ok': False, 'error': str(e)}), 404


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    print()
    print('  ╔═══════════════════════════════════════════════╗')
    print('  ║   FLYOVER STUDIO OS — Dashboard               ║')
    print('  ║   http://localhost:5050                        ║')
    print('  ╚═══════════════════════════════════════════════╝')
    print()
    app.run(debug=True, port=5050, host='127.0.0.1')
