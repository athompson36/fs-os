/* ═══════════════════════════════════════════════════════════════
   FLYOVER STUDIO OS — Dashboard JS
   Navigation · Chat · Document Viewer · Search · Settings
   ═══════════════════════════════════════════════════════════════ */

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------
let chatHistory = [];

// ---------------------------------------------------------------------------
// Navigation
// ---------------------------------------------------------------------------

function navigateTo(sectionId) {
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.nav-btn[data-section]').forEach(b => b.classList.remove('active'));

  const section = document.getElementById(sectionId);
  const btn = document.querySelector(`.nav-btn[data-section="${sectionId}"]`);
  if (section) section.classList.add('active');
  if (btn) btn.classList.add('active');

  if (history.replaceState) {
    history.replaceState(null, '', '#' + sectionId);
  }
  if (sectionId === 'remote' && typeof refreshRemoteStatus === 'function') {
    refreshRemoteStatus();
  }
  if (sectionId === 'studio-ops' && typeof refreshStudioOps === 'function') {
    refreshStudioOps();
  }
}

document.querySelectorAll('.nav-btn[data-section]').forEach(btn => {
  btn.addEventListener('click', () => navigateTo(btn.dataset.section));
});

// Deep-link: /#modules opens Modules tracker
(function initHashRoute() {
  const hash = (location.hash || '').replace(/^#/, '');
  if (hash && document.getElementById(hash)) {
    navigateTo(hash);
  }
})();

// ---------------------------------------------------------------------------
// Document viewer
// ---------------------------------------------------------------------------

function viewDoc(path) {
  const viewer = document.getElementById('doc-viewer');
  const title = document.getElementById('viewer-title');
  const content = document.getElementById('viewer-content');

  title.textContent = path;
  content.innerHTML = '<p style="color:var(--text-2)">Loading...</p>';
  viewer.classList.remove('hidden');

  fetch(`/api/document?path=${encodeURIComponent(path)}`)
    .then(r => r.json())
    .then(data => {
      if (data.error) {
        content.innerHTML = `<p style="color:var(--error)">${data.error}</p>`;
      } else {
        content.innerHTML = data.html;
      }
    })
    .catch(err => {
      content.innerHTML = `<p style="color:var(--error)">Failed to load: ${err.message}</p>`;
    });
}

function closeViewer() {
  document.getElementById('doc-viewer').classList.add('hidden');
}

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    closeViewer();
    const settings = document.getElementById('settings-overlay');
    if (!settings.classList.contains('hidden')) closeSettings();
  }
});

// ---------------------------------------------------------------------------
// Chat
// ---------------------------------------------------------------------------

function toggleChat() {
  const panel = document.getElementById('chat-panel');
  const isHidden = panel.classList.contains('hidden') || !panel.classList.contains('open');

  if (isHidden) {
    panel.classList.remove('hidden');
    requestAnimationFrame(() => {
      panel.classList.add('open');
      document.body.classList.add('chat-open');
    });
    document.getElementById('chat-input').focus();
  } else {
    panel.classList.remove('open');
    document.body.classList.remove('chat-open');
    setTimeout(() => panel.classList.add('hidden'), 300);
  }
}

document.getElementById('btn-chat').addEventListener('click', toggleChat);

document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key === 'j') {
    e.preventDefault();
    toggleChat();
  }
});

function appendChatMessage(role, content) {
  const container = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;

  if (role === 'assistant' && typeof marked !== 'undefined') {
    div.innerHTML = '<div class="markdown-body">' + marked.parse(content) + '</div>';
  } else {
    div.textContent = content;
  }

  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return div;
}

function showTyping() {
  const container = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = 'chat-typing';
  div.id = 'typing-indicator';
  div.innerHTML = '<span></span><span></span><span></span>';
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

function removeTyping() {
  const el = document.getElementById('typing-indicator');
  if (el) el.remove();
}

document.getElementById('chat-form').addEventListener('submit', async e => {
  e.preventDefault();
  const input = document.getElementById('chat-input');
  const message = input.value.trim();
  if (!message) return;

  input.value = '';
  appendChatMessage('user', message);
  chatHistory.push({ role: 'user', content: message });
  showTyping();

  const apiKey = localStorage.getItem('flyover_api_key') || '';
  const provider = localStorage.getItem('flyover_provider') || 'openai';

  try {
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, history: chatHistory, api_key: apiKey, provider }),
    });

    removeTyping();
    const data = await resp.json();

    if (data.error) {
      const errDiv = document.createElement('div');
      errDiv.className = 'chat-msg error';
      errDiv.textContent = data.error;
      document.getElementById('chat-messages').appendChild(errDiv);

      if (data.needs_key) {
        openSettings();
      }
    } else {
      appendChatMessage('assistant', data.response);
      chatHistory.push({ role: 'assistant', content: data.response });
    }
  } catch (err) {
    removeTyping();
    const errDiv = document.createElement('div');
    errDiv.className = 'chat-msg error';
    errDiv.textContent = 'Connection error: ' + err.message;
    document.getElementById('chat-messages').appendChild(errDiv);
  }

  document.getElementById('chat-messages').scrollTop = document.getElementById('chat-messages').scrollHeight;
});

// ---------------------------------------------------------------------------
// Settings + Live Conversation (OFF by default)
// ---------------------------------------------------------------------------

let voiceConfig = null;
let capturingShortcut = false;
let shortcutHeld = false;

function formatMidiBinding(b) {
  if (!b) return 'No binding';
  return `${(b.type || 'note').toUpperCase()} ch${b.channel} #${b.note_or_cc}` +
    (b.port_name ? ` @ ${b.port_name}` : '');
}

function formatDmxBinding(b) {
  if (!b) return 'No binding';
  return `U${b.universe} Ch${b.channel} ≥ ${b.threshold}`;
}

function updateVoiceStatusPill(status) {
  const pill = document.getElementById('voice-status-pill');
  const ptt = document.getElementById('btn-ptt');
  if (!pill) return;

  if (!status || !status.live_conversation_enabled) {
    pill.textContent = 'Voice Off';
    pill.className = 'voice-status-pill voice-off';
    if (ptt) ptt.disabled = true;
    return;
  }

  if (status.listening || status.ptt_active) {
    pill.textContent = 'Listening';
    pill.className = 'voice-status-pill voice-listening';
  } else {
    pill.textContent = 'Voice Ready';
    pill.className = 'voice-status-pill voice-ready';
  }

  if (ptt) {
    const pttEnabled = (status.enabled_modes || []).includes('push_to_talk');
    ptt.disabled = !pttEnabled;
    ptt.classList.toggle('active', !!status.ptt_active);
  }
}

function syncActivationFieldset() {
  const master = document.getElementById('live-conversation-toggle');
  const fieldset = document.getElementById('activation-fieldset');
  if (fieldset && master) fieldset.disabled = !master.checked;
}

async function loadVoiceConfigIntoForm() {
  try {
    const resp = await fetch('/api/voice/config');
    voiceConfig = await resp.json();
  } catch (err) {
    console.warn('Failed to load voice config', err);
    voiceConfig = null;
    return;
  }

  const live = !!voiceConfig.live_conversation_enabled;
  document.getElementById('live-conversation-toggle').checked = live;
  syncActivationFieldset();

  const act = voiceConfig.activation || {};
  const wake = act.wake_name || {};
  const ptt = act.push_to_talk || {};
  const shortcut = act.keyboard_shortcut || {};
  const external = act.external_input || {};
  const midi = act.midi || {};
  const dmx = act.dmx || {};

  document.getElementById('act-wake-name').checked = !!wake.enabled;
  document.getElementById('wake-name-input').value = wake.name || 'Studio';
  document.getElementById('act-ptt').checked = ptt.enabled !== false;
  document.getElementById('ptt-hold').checked = ptt.hold_to_talk !== false;
  document.getElementById('act-shortcut').checked = !!shortcut.enabled;
  document.getElementById('shortcut-input').value = shortcut.shortcut || 'Ctrl+Shift+Space';
  document.getElementById('act-external').checked = !!external.enabled;
  document.getElementById('external-device-type').value = external.device_type || 'none';
  document.getElementById('external-device-id').value = external.device_id || '';
  document.getElementById('external-button-index').value = external.button_index || 0;
  document.getElementById('act-midi').checked = !!midi.enabled;
  document.getElementById('act-dmx').checked = !!dmx.enabled;
  document.getElementById('voice-audio-source').value = voiceConfig.audio_source || 'microphone';

  const midiLabel = document.getElementById('midi-binding-label');
  midiLabel.textContent = formatMidiBinding(midi.binding);
  midiLabel.className = 'binding-label' + (midi.binding ? ' bound' : '') + (midi.learn_mode ? ' learning' : '');

  const dmxLabel = document.getElementById('dmx-binding-label');
  dmxLabel.textContent = formatDmxBinding(dmx.binding);
  dmxLabel.className = 'binding-label' + (dmx.binding ? ' bound' : '') + (dmx.learn_mode ? ' learning' : '');

  updateVoiceStatusPill(voiceConfig.activation_status || {
    live_conversation_enabled: live,
    enabled_modes: live ? Object.keys(act).filter(k => act[k] && act[k].enabled) : [],
  });
}

function collectVoiceConfigFromForm() {
  return {
    live_conversation_enabled: document.getElementById('live-conversation-toggle').checked,
    audio_source: document.getElementById('voice-audio-source').value,
    activation: {
      wake_name: {
        enabled: document.getElementById('act-wake-name').checked,
        name: document.getElementById('wake-name-input').value.trim() || 'Studio',
        require_exact: false,
      },
      push_to_talk: {
        enabled: document.getElementById('act-ptt').checked,
        hold_to_talk: document.getElementById('ptt-hold').checked,
      },
      keyboard_shortcut: {
        enabled: document.getElementById('act-shortcut').checked,
        shortcut: document.getElementById('shortcut-input').value.trim() || 'Ctrl+Shift+Space',
        hold_to_talk: true,
      },
      external_input: {
        enabled: document.getElementById('act-external').checked,
        device_type: document.getElementById('external-device-type').value,
        device_id: document.getElementById('external-device-id').value.trim(),
        button_index: parseInt(document.getElementById('external-button-index').value, 10) || 0,
      },
      midi: {
        enabled: document.getElementById('act-midi').checked,
        learn_mode: false,
        binding: (voiceConfig && voiceConfig.activation && voiceConfig.activation.midi)
          ? voiceConfig.activation.midi.binding : null,
      },
      dmx: {
        enabled: document.getElementById('act-dmx').checked,
        learn_mode: false,
        binding: (voiceConfig && voiceConfig.activation && voiceConfig.activation.dmx)
          ? voiceConfig.activation.dmx.binding : null,
      },
    },
  };
}

function openSettings() {
  const overlay = document.getElementById('settings-overlay');
  overlay.classList.remove('hidden');

  document.getElementById('api-key-input').value = localStorage.getItem('flyover_api_key') || '';
  document.getElementById('llm-provider').value = localStorage.getItem('flyover_provider') || 'openai';
  loadVoiceConfigIntoForm();
}

function closeSettings() {
  document.getElementById('settings-overlay').classList.add('hidden');
  capturingShortcut = false;
  const btn = document.getElementById('btn-capture-shortcut');
  if (btn) btn.textContent = 'Capture next key';
}

async function saveSettings() {
  const key = document.getElementById('api-key-input').value.trim();
  const provider = document.getElementById('llm-provider').value;

  if (key) localStorage.setItem('flyover_api_key', key);
  else localStorage.removeItem('flyover_api_key');
  localStorage.setItem('flyover_provider', provider);

  try {
    const payload = collectVoiceConfigFromForm();
    const resp = await fetch('/api/voice/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    voiceConfig = await resp.json();
    updateVoiceStatusPill(voiceConfig.activation_status);
  } catch (err) {
    console.warn('Failed to save voice config', err);
  }

  closeSettings();
}

document.getElementById('btn-settings').addEventListener('click', openSettings);

document.querySelectorAll('.settings-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.settings-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.settings-pane').forEach(p => p.classList.remove('active'));
    tab.classList.add('active');
    const pane = document.getElementById('settings-tab-' + tab.dataset.tab);
    if (pane) pane.classList.add('active');
  });
});

const liveToggle = document.getElementById('live-conversation-toggle');
if (liveToggle) liveToggle.addEventListener('change', syncActivationFieldset);

const btnCaptureShortcut = document.getElementById('btn-capture-shortcut');
if (btnCaptureShortcut) {
  btnCaptureShortcut.addEventListener('click', () => {
    capturingShortcut = true;
    btnCaptureShortcut.textContent = 'Press keys…';
  });
}

async function armMidiLearn() {
  const label = document.getElementById('midi-binding-label');
  label.textContent = 'Listening for MIDI…';
  label.className = 'binding-label learning';
  document.getElementById('act-midi').checked = true;
  const resp = await fetch('/api/voice/midi/learn', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ armed: true }),
  });
  const data = await resp.json();
  if (!data.ok && data.error) {
    label.textContent = data.error;
    label.className = 'binding-label';
  }
}

async function armDmxLearn() {
  const label = document.getElementById('dmx-binding-label');
  label.textContent = 'Listening for DMX…';
  label.className = 'binding-label learning';
  document.getElementById('act-dmx').checked = true;
  const resp = await fetch('/api/voice/dmx/learn', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ armed: true }),
  });
  const data = await resp.json();
  if (!data.ok && data.error) {
    label.textContent = data.error;
    label.className = 'binding-label';
  }
}

document.getElementById('btn-midi-learn')?.addEventListener('click', armMidiLearn);
document.getElementById('btn-dmx-learn')?.addEventListener('click', armDmxLearn);

// ---------------------------------------------------------------------------
// Push-to-Talk
// ---------------------------------------------------------------------------

async function setPtt(active) {
  try {
    const resp = await fetch('/api/voice/ptt', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ active }),
    });
    const data = await resp.json();
    updateVoiceStatusPill(data);
    return data;
  } catch (err) {
    console.warn('PTT failed', err);
  }
}

const btnPtt = document.getElementById('btn-ptt');
if (btnPtt) {
  btnPtt.addEventListener('mousedown', e => { e.preventDefault(); setPtt(true); });
  btnPtt.addEventListener('mouseup', () => setPtt(false));
  btnPtt.addEventListener('mouseleave', () => {
    if (btnPtt.classList.contains('active')) setPtt(false);
  });
  btnPtt.addEventListener('touchstart', e => { e.preventDefault(); setPtt(true); }, { passive: false });
  btnPtt.addEventListener('touchend', () => setPtt(false));
}

function eventMatchesShortcut(e, shortcut) {
  if (!shortcut) return false;
  const parts = shortcut.toLowerCase().split('+').map(s => s.trim());
  const needCtrl = parts.includes('ctrl') || parts.includes('control');
  const needMeta = parts.includes('meta') || parts.includes('cmd') || parts.includes('command');
  const needAlt = parts.includes('alt') || parts.includes('option');
  const needShift = parts.includes('shift');
  const keyPart = parts.filter(p => !['ctrl', 'control', 'meta', 'cmd', 'command', 'alt', 'option', 'shift'].includes(p))[0];
  if (!!e.ctrlKey !== needCtrl) return false;
  if (!!e.metaKey !== needMeta) return false;
  if (!!e.altKey !== needAlt) return false;
  if (!!e.shiftKey !== needShift) return false;
  if (!keyPart) return false;
  const key = e.key === ' ' ? 'space' : e.key.toLowerCase();
  return key === keyPart || e.code.toLowerCase() === keyPart || e.code.toLowerCase() === `key${keyPart}`;
}

function shortcutFromEvent(e) {
  const parts = [];
  if (e.ctrlKey) parts.push('Ctrl');
  if (e.metaKey) parts.push('Meta');
  if (e.altKey) parts.push('Alt');
  if (e.shiftKey) parts.push('Shift');
  let key = e.key;
  if (key === ' ') key = 'Space';
  else if (key.length === 1) key = key.toUpperCase();
  if (!['Control', 'Meta', 'Alt', 'Shift'].includes(e.key)) parts.push(key);
  return parts.join('+');
}

// ---------------------------------------------------------------------------
// Search / Filter
// ---------------------------------------------------------------------------

const eqSearch = document.getElementById('equipment-search');
if (eqSearch) {
  eqSearch.addEventListener('input', () => {
    const q = eqSearch.value.toLowerCase();
    document.querySelectorAll('.equipment-card[data-search]').forEach(card => {
      const text = card.getAttribute('data-search').toLowerCase();
      card.classList.toggle('hidden-by-filter', q && !text.includes(q));
    });
  });
}

const docSearch = document.getElementById('doc-search');
if (docSearch) {
  docSearch.addEventListener('input', () => {
    const q = docSearch.value.toLowerCase();
    document.querySelectorAll('.doc-item[data-search]').forEach(item => {
      const text = item.getAttribute('data-search').toLowerCase();
      item.classList.toggle('hidden-by-filter', q && !text.includes(q));
    });
  });
}

// ---------------------------------------------------------------------------
// Keyboard shortcuts
// ---------------------------------------------------------------------------

document.addEventListener('keydown', e => {
  if (capturingShortcut) {
    e.preventDefault();
    if (['Control', 'Meta', 'Alt', 'Shift'].includes(e.key)) return;
    const combo = shortcutFromEvent(e);
    document.getElementById('shortcut-input').value = combo;
    capturingShortcut = false;
    const btn = document.getElementById('btn-capture-shortcut');
    if (btn) btn.textContent = 'Capture next key';
    return;
  }

  if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
    e.preventDefault();
    navigateTo('documents');
    const search = document.getElementById('doc-search');
    if (search) search.focus();
    return;
  }

  // Configured voice shortcut
  const shortcut = voiceConfig?.activation?.keyboard_shortcut;
  if (
    voiceConfig?.live_conversation_enabled &&
    shortcut?.enabled &&
    !shortcutHeld &&
    eventMatchesShortcut(e, shortcut.shortcut)
  ) {
    e.preventDefault();
    shortcutHeld = true;
    setPtt(true);
  }
});

document.addEventListener('keyup', e => {
  const shortcut = voiceConfig?.activation?.keyboard_shortcut;
  if (shortcutHeld && shortcut?.enabled && eventMatchesShortcut(e, shortcut.shortcut)) {
    shortcutHeld = false;
    setPtt(false);
  }
});

// Load voice status on boot (live conversation remains off until enabled)
fetch('/api/voice/status')
  .then(r => r.json())
  .then(status => {
    updateVoiceStatusPill(status);
    return fetch('/api/voice/config');
  })
  .then(r => r.json())
  .then(cfg => { voiceConfig = cfg; })
  .catch(() => {});

// ---------------------------------------------------------------------------
// Remote Access (WireGuard VPN + companion QR / invite)
// ---------------------------------------------------------------------------

let remoteStatus = null;

function renderRemoteStatus(status) {
  remoteStatus = status;
  const enabled = document.getElementById('remote-vpn-enabled');
  const hint = document.getElementById('remote-setup-hint');
  const chips = document.getElementById('remote-status-chips');
  const name = document.getElementById('remote-studio-name');
  const endpoint = document.getElementById('remote-endpoint');
  const port = document.getElementById('remote-listen-port');

  if (!enabled) return;

  enabled.checked = !!status.enabled;
  enabled.disabled = !status.setup_complete;
  if (name && !name.dataset.dirty) name.value = status.studio_name || 'Flyover Studio';
  if (endpoint && !endpoint.dataset.dirty) endpoint.value = status.endpoint_host || '';
  if (port && !port.dataset.dirty) port.value = status.listen_port || 51820;

  if (hint) {
    hint.textContent = status.setup_complete
      ? (status.enabled ? 'VPN marked enabled — apply with wg-quick on the host.' : 'Setup complete. Toggle VPN when ready.')
      : 'Run Easy Setup first.';
  }

  if (chips) {
    chips.innerHTML = [
      `<span class="status-chip">setup: ${status.setup_complete ? 'ready' : 'needed'}</span>`,
      `<span class="status-chip">vpn: ${status.enabled ? 'on' : 'off'}</span>`,
      `<span class="status-chip">peers: ${status.peer_count || 0}</span>`,
      `<span class="status-chip">invites: ${status.invite_count || 0}</span>`,
      status.server_public_key
        ? `<span class="status-chip" title="${status.server_public_key}">pubkey: ${status.server_public_key.slice(0, 8)}…</span>`
        : '',
    ].filter(Boolean).join('');
  }

  const list = document.getElementById('remote-peers-list');
  if (list) {
    const peers = status.peers || [];
    if (!peers.length) {
      list.innerHTML = '<p class="empty-note">No companions paired yet.</p>';
    } else {
      list.innerHTML = peers.map(p => `
        <div class="remote-peer-row">
          <span class="peer-name">${escapeHtml(p.name)}</span>
          <span class="peer-addr">${escapeHtml(p.address)}</span>
          <span class="status-chip">${escapeHtml(p.device_type || 'phone')}</span>
          <button type="button" class="btn-ghost btn-sm" data-revoke-peer="${p.peer_id}">Revoke</button>
        </div>
      `).join('');
      list.querySelectorAll('[data-revoke-peer]').forEach(btn => {
        btn.addEventListener('click', async () => {
          await fetch('/api/remote/peer/' + btn.dataset.revokePeer + '/revoke', { method: 'POST' });
          refreshRemoteStatus();
        });
      });
    }
  }
}

function escapeHtml(s) {
  return String(s || '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));
}

async function refreshRemoteStatus() {
  try {
    const resp = await fetch('/api/remote/status');
    renderRemoteStatus(await resp.json());
  } catch (err) {
    console.warn('remote status failed', err);
  }
}

async function remoteEasySetup() {
  const body = {
    studio_name: document.getElementById('remote-studio-name').value.trim() || 'Flyover Studio',
    endpoint_host: document.getElementById('remote-endpoint').value.trim(),
    listen_port: parseInt(document.getElementById('remote-listen-port').value, 10) || 51820,
  };
  const resp = await fetch('/api/remote/setup', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await resp.json();
  if (!data.ok) {
    alert(data.error || 'Setup failed');
    return;
  }
  delete document.getElementById('remote-studio-name').dataset.dirty;
  delete document.getElementById('remote-endpoint').dataset.dirty;
  delete document.getElementById('remote-listen-port').dataset.dirty;
  renderRemoteStatus(data);
}

async function remoteSaveSettings() {
  const body = {
    studio_name: document.getElementById('remote-studio-name').value.trim(),
    endpoint_host: document.getElementById('remote-endpoint').value.trim(),
    listen_port: parseInt(document.getElementById('remote-listen-port').value, 10) || 51820,
  };
  const resp = await fetch('/api/remote/settings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  renderRemoteStatus(await resp.json());
}

async function remoteToggleEnabled() {
  const enabled = document.getElementById('remote-vpn-enabled').checked;
  const resp = await fetch('/api/remote/enable', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ enabled }),
  });
  const data = await resp.json();
  if (!data.ok) {
    alert(data.error || 'Could not toggle VPN');
    document.getElementById('remote-vpn-enabled').checked = false;
    return;
  }
  renderRemoteStatus(data);
}

async function showApplyHint() {
  const pre = document.getElementById('remote-apply-hint');
  const resp = await fetch('/api/remote/apply-hint');
  const data = await resp.json();
  pre.textContent = (data.commands || []).join('\n');
  pre.classList.remove('hidden');
}

async function createCompanionInvite() {
  if (!remoteStatus || !remoteStatus.setup_complete) {
    alert('Run Easy Setup before creating an invite.');
    return;
  }
  const device_name = document.getElementById('remote-device-name').value.trim() || 'Phone';
  const resp = await fetch('/api/remote/invite', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ device_name, device_type: 'phone' }),
  });
  const data = await resp.json();
  if (!data.ok) {
    alert(data.error || 'Invite failed');
    return;
  }

  const wrap = document.getElementById('remote-qr-wrap');
  const qrEl = document.getElementById('remote-qr');
  wrap.classList.remove('hidden');
  qrEl.innerHTML = '';

  const payload = data.qr_payload || data.invite_uri;
  if (typeof QRCode !== 'undefined') {
    QRCode.toCanvas(payload, { width: 220, margin: 1 }, (err, canvas) => {
      if (err) {
        qrEl.textContent = 'QR error — use invite URI below';
        return;
      }
      qrEl.appendChild(canvas);
    });
  } else {
    qrEl.textContent = 'QR library unavailable — use invite URI below';
  }

  document.getElementById('remote-invite-meta').textContent =
    `${device_name} · expires ${data.invite?.expires_at || ''}`;
  document.getElementById('remote-wg-conf').textContent = data.wireguard_config || '';
  document.getElementById('remote-invite-uri').textContent = data.invite_uri || '';
  refreshRemoteStatus();
}

['remote-studio-name', 'remote-endpoint', 'remote-listen-port'].forEach(id => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('input', () => { el.dataset.dirty = '1'; });
});

document.getElementById('btn-remote-setup')?.addEventListener('click', remoteEasySetup);
document.getElementById('btn-remote-save')?.addEventListener('click', remoteSaveSettings);
document.getElementById('btn-remote-hint')?.addEventListener('click', showApplyHint);
document.getElementById('btn-remote-invite')?.addEventListener('click', createCompanionInvite);
document.getElementById('remote-vpn-enabled')?.addEventListener('change', remoteToggleEnabled);

refreshRemoteStatus();

// ---------------------------------------------------------------------------
// Studio Ops (Service Department → studio)
// ---------------------------------------------------------------------------

let studioOpsData = null;

async function refreshStudioOps() {
  try {
    const [statusResp, clientsResp, roomsResp] = await Promise.all([
      fetch('/api/studio-service/status'),
      fetch('/api/studio-service/list/clients'),
      fetch('/api/studio-service/list/rooms'),
    ]);
    studioOpsData = await statusResp.json();
    const clients = (await clientsResp.json()).rows || [];
    const rooms = (await roomsResp.json()).rows || [];
    renderStudioOps(studioOpsData, clients, rooms);
  } catch (err) {
    console.warn('studio ops refresh failed', err);
  }
}

function renderStudioOps(data, clients, rooms) {
  document.getElementById('so-clients').textContent = data.clients ?? '—';
  document.getElementById('so-sessions').textContent = data.sessions_open ?? '—';
  document.getElementById('so-quotes').textContent = data.quotes_draft ?? '—';
  document.getElementById('so-invoices').textContent = data.invoices_open ?? '—';
  document.getElementById('so-compliance').textContent = data.compliance_open ?? '—';

  const clientSel = document.getElementById('so-session-client');
  const roomSel = document.getElementById('so-session-room');
  if (clientSel) {
    const prev = clientSel.value;
    clientSel.innerHTML = clients.length
      ? clients.map(c => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.name)}</option>`).join('')
      : '<option value="">Add a client first</option>';
    if (prev) clientSel.value = prev;
  }
  if (roomSel) {
    const prev = roomSel.value;
    roomSel.innerHTML = '<option value="">— optional —</option>' +
      rooms.map(r => `<option value="${escapeHtml(r.id)}">${escapeHtml(r.name)}</option>`).join('');
    if (prev) roomSel.value = prev;
  }

  const sessEl = document.getElementById('so-sessions-list');
  const sessions = data.recent_sessions || [];
  if (!sessions.length) {
    sessEl.innerHTML = '<p class="empty-note">No sessions yet.</p>';
  } else {
    sessEl.innerHTML = sessions.map(s => `
      <div class="remote-list-row">
        <div>
          <strong>${escapeHtml(s.session_number || '')}</strong> ${escapeHtml(s.title)}
          <span class="status-chip">${escapeHtml(s.status)}</span>
        </div>
        <div class="remote-actions" style="margin:0">
          <button type="button" class="btn-ghost btn-sm" data-so-quote="${escapeHtml(s.id)}">Quote</button>
          <button type="button" class="btn-ghost btn-sm" data-so-invoice="${escapeHtml(s.id)}">Invoice</button>
        </div>
      </div>`).join('');
    sessEl.querySelectorAll('[data-so-quote]').forEach(btn => {
      btn.addEventListener('click', () => studioOpsQuote(btn.dataset.soQuote));
    });
    sessEl.querySelectorAll('[data-so-invoice]').forEach(btn => {
      btn.addEventListener('click', () => studioOpsInvoice(btn.dataset.soInvoice));
    });
  }

  const apEl = document.getElementById('so-approvals-list');
  const quotes = data.pending_quote_approvals || [];
  const invoices = data.open_invoices || [];
  const parts = [];
  quotes.forEach(q => {
    parts.push(`
      <div class="remote-list-row">
        <div>Quote <strong>${escapeHtml(q.quote_number)}</strong> · $${Number(q.total || 0).toFixed(2)}
          <span class="status-chip">${escapeHtml(q.status)}</span></div>
        <button type="button" class="btn-primary btn-sm" data-so-aq="${escapeHtml(q.id)}">Approve</button>
      </div>`);
  });
  invoices.filter(i => i.status === 'draft').forEach(inv => {
    parts.push(`
      <div class="remote-list-row">
        <div>Invoice <strong>${escapeHtml(inv.invoice_number)}</strong> · $${Number(inv.total || 0).toFixed(2)}
          <span class="status-chip">${escapeHtml(inv.status)}</span></div>
        <button type="button" class="btn-primary btn-sm" data-so-ai="${escapeHtml(inv.id)}">Approve</button>
      </div>`);
  });
  apEl.innerHTML = parts.length ? parts.join('') : '<p class="empty-note">None pending.</p>';
  apEl.querySelectorAll('[data-so-aq]').forEach(btn => {
    btn.addEventListener('click', () => studioOpsApproveQuote(btn.dataset.soAq));
  });
  apEl.querySelectorAll('[data-so-ai]').forEach(btn => {
    btn.addEventListener('click', () => studioOpsApproveInvoice(btn.dataset.soAi));
  });

  const cmpEl = document.getElementById('so-compliance-list');
  const compliance = data.compliance_due || [];
  cmpEl.innerHTML = compliance.length
    ? compliance.map(c => `
        <div class="remote-list-row">
          <div>${escapeHtml(c.title)}
            <span class="status-chip">${escapeHtml(c.category || '')}</span>
            <span class="field-hint">due ${escapeHtml(c.due_at || 'TBD')}</span>
          </div>
        </div>`).join('')
    : '<p class="empty-note">None open.</p>';
}

async function studioOpsAddClient() {
  const name = document.getElementById('so-client-name').value.trim();
  if (!name) { alert('Client name required'); return; }
  const resp = await fetch('/api/studio-service/clients', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name,
      email: document.getElementById('so-client-email').value.trim(),
      phone: document.getElementById('so-client-phone').value.trim(),
    }),
  });
  const data = await resp.json();
  if (!data.ok) { alert(data.error || 'Failed'); return; }
  document.getElementById('so-client-name').value = '';
  document.getElementById('so-client-email').value = '';
  document.getElementById('so-client-phone').value = '';
  refreshStudioOps();
}

async function studioOpsAddSession() {
  const client_id = document.getElementById('so-session-client').value;
  const title = document.getElementById('so-session-title').value.trim();
  if (!client_id || !title) { alert('Client and title required'); return; }
  const room_id = document.getElementById('so-session-room').value || null;
  const resp = await fetch('/api/studio-service/sessions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      client_id,
      title,
      session_type: document.getElementById('so-session-type').value,
      room_id,
    }),
  });
  const data = await resp.json();
  if (!data.ok) { alert(data.error || 'Failed'); return; }
  document.getElementById('so-session-title').value = '';
  refreshStudioOps();
}

async function studioOpsQuote(sessionId) {
  const resp = await fetch(`/api/studio-service/sessions/${sessionId}/quote`, { method: 'POST' });
  const data = await resp.json();
  if (!data.ok) { alert(data.error || 'Quote failed'); return; }
  refreshStudioOps();
}

async function studioOpsInvoice(sessionId) {
  const resp = await fetch(`/api/studio-service/sessions/${sessionId}/invoice`, { method: 'POST' });
  const data = await resp.json();
  if (!data.ok) { alert(data.error || 'Invoice failed'); return; }
  refreshStudioOps();
}

async function studioOpsApproveQuote(id) {
  const resp = await fetch(`/api/studio-service/quotes/${id}/approve`, { method: 'POST' });
  const data = await resp.json();
  if (!data.ok) { alert(data.error || 'Approve failed'); return; }
  refreshStudioOps();
}

async function studioOpsApproveInvoice(id) {
  const resp = await fetch(`/api/studio-service/invoices/${id}/approve`, { method: 'POST' });
  const data = await resp.json();
  if (!data.ok) { alert(data.error || 'Approve failed'); return; }
  refreshStudioOps();
}

document.getElementById('btn-so-client')?.addEventListener('click', studioOpsAddClient);
document.getElementById('btn-so-session')?.addEventListener('click', studioOpsAddSession);

refreshStudioOps();
