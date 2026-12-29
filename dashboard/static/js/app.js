/* ═══════════════════════════════════════════════════════════════
   FLYOVER STUDIO OS — Dashboard v2 Client JS
   All 3 Options (Console · Mission Control · Visual Patchbay)
   Native <dialog> · Safe HTML Sanitization · Live MCP & Rig APIs
   ═══════════════════════════════════════════════════════════════ */

const INITIAL = JSON.parse(document.getElementById('studio-initial-data')?.textContent || '{}');
let mcpState = INITIAL.mcp || { servers: [], tools: [] };
let selectedTool = (mcpState.tools || [])[0] || null;
let lastRigPreview = null;
let chatHistory = [];

// ---------------------------------------------------------------------------
// 1. Safe HTML Sanitization (Sanitizer API + DOMParser allowlist fallback)
// ---------------------------------------------------------------------------

function safeSetHTML(el, rawHtml) {
  if ('setHTML' in Element.prototype) {
    el.setHTML(rawHtml);
    return;
  }
  const parser = new DOMParser();
  const doc = parser.parseFromString(rawHtml || '', 'text/html');
  const blocked = ['script', 'iframe', 'object', 'embed', 'style', 'link', 'meta', 'base', 'form'];
  blocked.forEach(tag => doc.body.querySelectorAll(tag).forEach(n => n.remove()));
  doc.body.querySelectorAll('*').forEach(node => {
    for (const attr of Array.from(node.attributes)) {
      const name = attr.name.toLowerCase();
      const val = attr.value.trim().toLowerCase();
      if (name.startsWith('on') || ((name === 'href' || name === 'src') && (val.startsWith('javascript:') || val.startsWith('data:text/html')))) {
        node.removeAttribute(attr.name);
      }
    }
  });
  el.replaceChildren(...doc.body.childNodes);
}

// Lightweight markdown-to-HTML for chat responses (always piped through safeSetHTML)
function simpleMarkdownToHtml(text) {
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  let out = esc(text || '');
  out = out.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
  out = out.replace(/`([^`]+)`/g, '<code>$1</code>');
  out = out.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  out = out.replace(/\n/g, '<br>');
  return out;
}

// ---------------------------------------------------------------------------
// 2. Native <dialog> light-dismiss fallback (when closedBy is unsupported)
// ---------------------------------------------------------------------------

if (!('closedBy' in HTMLDialogElement.prototype)) {
  const isOutside = (e, dlg) => {
    const r = dlg.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  };
  document.querySelectorAll('dialog[closedby="any"]').forEach(dlg => {
    let downOutside = false;
    dlg.addEventListener('pointerdown', e => { downOutside = isOutside(e, dlg); });
    dlg.addEventListener('pointerup', e => { if (downOutside && isOutside(e, dlg)) dlg.close(); });
  });
}

// ---------------------------------------------------------------------------
// 3. Accessible Multi-Tab Navigation (All 3 Options + Deep Tabs)
// ---------------------------------------------------------------------------

const tabs = Array.from(document.querySelectorAll('.ws-tab[role="tab"]'));
const panels = Array.from(document.querySelectorAll('.ws-panel[role="tabpanel"]'));

function activateTab(tabId, focusTab = false) {
  const targetTab = document.getElementById(tabId);
  if (!targetTab) return;
  const targetPanelId = targetTab.dataset.panel;

  tabs.forEach(t => t.setAttribute('aria-selected', String(t === targetTab)));
  panels.forEach(p => {
    const active = p.id === targetPanelId;
    p.hidden = !active;
    if (active) p.setAttribute('tabindex', '0');
    else p.removeAttribute('tabindex');
  });

  targetTab.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  if (focusTab) targetTab.focus();
  try { localStorage.setItem('fsos_active_tab', tabId); } catch {}
}

tabs.forEach((tab, idx) => {
  tab.addEventListener('click', () => activateTab(tab.id));
  tab.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { e.preventDefault(); activateTab(tabs[(idx + 1) % tabs.length].id, true); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); activateTab(tabs[(idx - 1 + tabs.length) % tabs.length].id, true); }
    else if (e.key === 'Home') { e.preventDefault(); activateTab(tabs[0].id, true); }
    else if (e.key === 'End') { e.preventDefault(); activateTab(tabs[tabs.length - 1].id, true); }
  });
});

// Delegated jump links & document open buttons
document.addEventListener('click', e => {
  const docBtn = e.target.closest('[data-doc]');
  if (docBtn) {
    viewDoc(docBtn.dataset.doc);
    return;
  }
  const jumpBtn = e.target.closest('[data-jump]');
  if (jumpBtn) {
    activateTab(jumpBtn.dataset.jump);
    if (jumpBtn.dataset.pluginFilter) {
      const ps = document.getElementById('plugin-search');
      if (ps) { ps.value = jumpBtn.dataset.pluginFilter; renderPluginTable(); }
    }
  }
});

// Restore last active tab if saved
const savedTab = localStorage.getItem('fsos_active_tab');
if (savedTab && document.getElementById(savedTab)) activateTab(savedTab);

// ---------------------------------------------------------------------------
// 4. Theme & Operating Mode Persistence
// ---------------------------------------------------------------------------

function applyTheme(theme) {
  if (theme === 'light') document.documentElement.setAttribute('data-theme', 'light');
  else document.documentElement.removeAttribute('data-theme');
  localStorage.setItem('fsos_theme', theme);
}
applyTheme(localStorage.getItem('fsos_theme') || 'dark');

document.getElementById('btn-theme')?.addEventListener('click', () => {
  const next = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
  applyTheme(next);
});

const modeSelect = document.getElementById('studio-mode-select');
const chatModeBadge = document.getElementById('chat-mode-badge');
if (modeSelect) {
  const savedMode = localStorage.getItem('fsos_mode') || 'Studio Tech';
  modeSelect.value = savedMode;
  if (chatModeBadge) chatModeBadge.textContent = `Mode: ${savedMode}`;
  modeSelect.addEventListener('change', () => {
    localStorage.setItem('fsos_mode', modeSelect.value);
    if (chatModeBadge) chatModeBadge.textContent = `Mode: ${modeSelect.value}`;
  });
}

// ---------------------------------------------------------------------------
// 5. Hardened Document Viewer (<dialog>)
// ---------------------------------------------------------------------------

const docDialog = document.getElementById('doc-viewer-dialog');
const viewerTitle = document.getElementById('viewer-title');
const viewerContent = document.getElementById('viewer-content');

async function viewDoc(path) {
  if (!docDialog) return;
  viewerTitle.textContent = path;
  viewerContent.textContent = 'Loading...';
  if (!docDialog.open) docDialog.showModal();

  try {
    const resp = await fetch(`/api/document?path=${encodeURIComponent(path)}`);
    const data = await resp.json();
    if (!resp.ok || data.error) {
      viewerContent.textContent = data.error || 'Document unavailable';
    } else {
      safeSetHTML(viewerContent, data.html);
    }
  } catch (err) {
    viewerContent.textContent = `Failed to load document: ${err.message}`;
  }
}
window.viewDoc = viewDoc;

// ---------------------------------------------------------------------------
// 6. NeuralMix & Studio Plugin Matrix (Tab 4)
// ---------------------------------------------------------------------------

const pluginItems = INITIAL.plugins || [];
function renderPluginTable() {
  const tbody = document.getElementById('plugin-tbody');
  if (!tbody) return;
  const q = (document.getElementById('plugin-search')?.value || '').trim().toLowerCase();
  const src = document.getElementById('plugin-source-filter')?.value || 'all';
  const tier = document.getElementById('plugin-tier-filter')?.value || 'all';

  const rows = pluginItems.filter(p => {
    if (src !== 'all' && p.source !== src) return false;
    if (tier !== 'all' && p.cpu_tier !== tier) return false;
    if (q && !`${p.id} ${p.name} ${p.vendor} ${p.category} ${p.role} ${p.readiness}`.toLowerCase().includes(q)) return false;
    return true;
  });

  const countEl = document.getElementById('plugin-result-count');
  if (countEl) countEl.textContent = `Showing ${rows.length} of ${pluginItems.length} cataloged rows (plus 32 built-in NeuralMix DSP & 326 third-party inventory items)`;

  const tierMap = {
    green: ['dot-ok', 'Green · Live Safe'],
    yellow: ['dot-warn', 'Yellow · Studio'],
    red: ['dot-err', 'Red · Heavy / 3D'],
  };

  tbody.replaceChildren();
  rows.forEach(p => {
    const tr = document.createElement('tr');
    const [dotCls, tierTxt] = tierMap[p.cpu_tier] || ['dot-muted', p.cpu_tier];
    const cells = [
      ['ID', p.id, 'mono accent-text'],
      ['Plugin', p.name, ''],
      ['Vendor', p.vendor, 'muted'],
      ['Category', p.category, ''],
      ['Formats', p.formats, 'mono'],
      ['CPU Tier', tierTxt, ''],
      ['Readiness', p.readiness, ''],
      ['Role', p.role, 'muted'],
    ];
    cells.forEach(([label, val, cls], idx) => {
      const td = document.createElement('td');
      td.dataset.label = label;
      if (cls) td.className = cls;
      if (idx === 5) {
        const dot = document.createElement('span');
        dot.className = `dot ${dotCls}`;
        dot.style.display = 'inline-block';
        dot.style.marginRight = '6px';
        td.appendChild(dot);
        td.appendChild(document.createTextNode(val));
      } else {
        td.textContent = val;
      }
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
}

['plugin-search', 'plugin-source-filter', 'plugin-tier-filter'].forEach(id => {
  const el = document.getElementById(id);
  if (el) {
    el.addEventListener('input', renderPluginTable);
    el.addEventListener('change', renderPluginTable);
  }
});
renderPluginTable();

// ---------------------------------------------------------------------------
// 7. Option B: Universal Cmd+K Search & Interactive DAW Rig Builder
// ---------------------------------------------------------------------------

const cmdInput = document.getElementById('mission-cmd-input');
const cmdResults = document.getElementById('mission-cmd-results');

if (cmdInput && cmdResults) {
  cmdInput.addEventListener('input', () => {
    const q = cmdInput.value.trim().toLowerCase();
    if (!q) { cmdResults.classList.add('hidden'); return; }

    const hits = [];
    pluginItems
      .filter(p => `${p.id} ${p.name} ${p.category} ${p.role}`.toLowerCase().includes(q))
      .slice(0, 4)
      .forEach(p => hits.push({ label: `Plugin · ${p.id} ${p.name} (${p.formats})`, action: () => { activateTab('tab-plugins'); document.getElementById('plugin-search').value = p.id; renderPluginTable(); } }));

    (INITIAL.midi_channels || [])
      .filter(c => `${c.channel} ${c.assignment} ${c.bus}`.toLowerCase().includes(q))
      .slice(0, 3)
      .forEach(c => hits.push({ label: `MIDI Ch ${c.channel} · ${c.assignment} (${c.bus})`, action: () => activateTab('tab-gear') }));

    (mcpState.tools || [])
      .filter(t => `${t.name} ${t.description}`.toLowerCase().includes(q))
      .slice(0, 3)
      .forEach(t => hits.push({ label: `MCP Tool · ${t.name} [${t.server_id}]`, action: () => { selectMcpTool(t); activateTab('tab-mcp'); } }));

    (INITIAL.projects || [])
      .filter(p => p.artist.toLowerCase().includes(q))
      .slice(0, 3)
      .forEach(p => hits.push({ label: `Project · ${p.artist}`, action: () => p.context_path ? viewDoc(p.context_path) : activateTab('tab-projects') }));

    cmdResults.replaceChildren();
    if (!hits.length) {
      const empty = document.createElement('div');
      empty.className = 'muted';
      empty.style.padding = '0.45rem 0.65rem';
      empty.style.fontSize = '0.8rem';
      empty.textContent = 'No direct matches — press ⌘J to ask the Studio Assistant.';
      cmdResults.appendChild(empty);
    } else {
      hits.forEach(h => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'cmd-hit';
        b.textContent = h.label;
        b.addEventListener('click', () => { cmdResults.classList.add('hidden'); h.action(); });
        cmdResults.appendChild(b);
      });
    }
    cmdResults.classList.remove('hidden');
  });
}

// Interactive DAW Rig Builder chips
const rigSelection = new Set(['HW-009', 'HW-011', 'HW-013', 'HW-018']);
const rigGearList = (INITIAL.equipment || []).filter(e => !['HW-003', 'HW-004', 'HW-005', 'HW-006', 'HW-007', 'HW-008'].includes(e.ID));

function renderRigChips() {
  const wrap = document.getElementById('rig-gear-chips');
  if (!wrap) return;
  wrap.replaceChildren();
  rigGearList.forEach(item => {
    const id = item.ID;
    const on = rigSelection.has(id);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `chip ${on ? 'chip-active' : ''}`;
    btn.textContent = `${id} · ${item['Model / item']}`;
    btn.addEventListener('click', () => {
      if (rigSelection.has(id)) rigSelection.delete(id);
      else rigSelection.add(id);
      renderRigChips();
    });
    wrap.appendChild(btn);
  });

  const countEl = document.getElementById('rig-selected-count');
  if (countEl) countEl.textContent = `${rigSelection.size} device${rigSelection.size === 1 ? '' : 's'} selected`;
  const sumEl = document.getElementById('rig-channel-summary');
  if (sumEl) sumEl.textContent = rigSelection.size ? `Selected IDs: ${Array.from(rigSelection).sort().join(', ')}` : 'Select one or more HW-xxx devices above.';
}
renderRigChips();

const rigDialog = document.getElementById('rig-preview-dialog');
const rigContent = document.getElementById('rig-preview-content');

function showRigTab(which) {
  if (!lastRigPreview || !rigContent) return;
  const md = which === 'logic' ? lastRigPreview.logic_pro_md : lastRigPreview.studio_one_md;
  const pre = document.createElement('pre');
  pre.textContent = md;
  rigContent.replaceChildren(pre);
}

document.getElementById('btn-rig-tab-s1')?.addEventListener('click', () => showRigTab('s1'));
document.getElementById('btn-rig-tab-logic')?.addEventListener('click', () => showRigTab('logic'));

document.getElementById('btn-rig-preview')?.addEventListener('click', async () => {
  const rigName = document.getElementById('rig-name-input')?.value || 'Flyover Studio Session';
  try {
    const resp = await fetch('/api/rig/preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rig_name: rigName, include_ids: Array.from(rigSelection) }),
    });
    const data = await resp.json();
    if (!resp.ok || data.error) {
      alert(data.error || 'Failed to generate rig preview');
      return;
    }
    lastRigPreview = data;
    document.getElementById('rig-dialog-title').textContent = `${data.rig_name} (${data.track_count} MIDI tracks)`;
    showRigTab('s1');
    rigDialog?.showModal();
  } catch (err) {
    alert(`Rig preview error: ${err.message}`);
  }
});

// ---------------------------------------------------------------------------
// 8. Option C: Visual Patchbay Interactive Inspector
// ---------------------------------------------------------------------------

const PATCH_NODES = {
  fsos: {
    badge: 'CONTROL PLANE · :5050',
    title: 'fs-os Core MCP',
    status: ['Online', 'badge-ok'],
    desc: 'Canonical studio memory, safety rules, hardware/MIDI maps, and built-in executable MCP tools.',
    meta: [
      ['Built-In Tools', 'audit_studio_integrity, query_plugins, get_midi_route, generate_daw_rig, search_studio_docs'],
      ['Security', 'Hardened /api/document allowlist, .secrets/ blocked (Rule 09), sanitized HTML'],
      ['Documentation', 'docs/AUDIT_AND_DEVELOPMENT_MAP.md & Cursor Docs/'],
    ],
    actions: [
      { label: 'Run Integrity Audit', primary: true, fn: () => runToolDirect('fs-os', 'fsos.audit_studio_integrity', {}) },
      { label: 'Open Audit & Map', fn: () => viewDoc('docs/AUDIT_AND_DEVELOPMENT_MAP.md') },
    ],
  },
  maestro: {
    badge: 'EXTERNAL MCP SERVER',
    title: 'fs-maestro MCP',
    status: ['Configure', 'badge-warn'],
    desc: 'MCP client slot for fs-maestro supporting Streamable HTTP JSON-RPC 2.0 discovery (tools/list) and stdio configs with confirm_before_write safety.',
    meta: [
      ['Registry', 'Copy config/mcp-servers.example.json → config/mcp-servers.json'],
      ['Secrets', 'Use FS_MAESTRO_TOKEN env var (never commit tokens)'],
      ['Context Doc', 'Cursor Docs/context/fs-maestro-context.md'],
    ],
    actions: [
      { label: 'Open MCP Hub', primary: true, fn: () => activateTab('tab-mcp') },
      { label: 'View fs-maestro Context', fn: () => viewDoc('Cursor Docs/context/fs-maestro-context.md') },
    ],
  },
  neuralmix: {
    badge: 'FS-TECH DAW & LIVE ENGINE · :5001',
    title: 'NeuralMix Studio 2.8',
    status: ['Bridge Ready', 'badge-ok'],
    desc: 'AI DAW, Live Venue FOH Cockpit, Pro 4-Deck DJ Studio, Dual-Bus Video Wall / 60s Liquid Lightshow, DMX512, Ambi-Alice 3D Acoustics, and /api/mcp.',
    meta: [
      ['MCP Methods', 'ping, get_plugin_list, get_session_metadata, ai_inference, osc_route'],
      ['Hardware Bridges', 'FaderPort 16 CoreMIDI OLED · NI Kontrol S5/S2/F1 & Maschine libusb'],
      ['Interchange', '.dawproject · Traktor collection.nml · M32/Qu-16 OSC/MIDI'],
    ],
    actions: [
      { label: 'Ping NeuralMix :5001', primary: true, fn: () => probeMcpServers(true) },
      { label: 'Open NeuralMix Context', fn: () => viewDoc('Cursor Docs/context/neuralmix-context.md') },
    ],
  },
  nmplugins: {
    badge: '17 JUCE 8 NATIVE · 32 BUILT-IN DSP',
    title: 'NeuralMix Plugin Suite',
    status: ['34 Bundles', 'badge-ok'],
    desc: 'First-party C++20 JUCE 8 VST3/AU plugin suite (NMCS through NMDR) plus 32 Web Audio/AudioWorklet DSP processors and WAM2 host.',
    meta: [
      ['Console & Mastering', 'NMCS ChannelStrip, NMEQ, NMCP, NMGT, NMLM, NMOZ'],
      ['Analog & FX', 'NM73 1073, NMSL SSLBus, NM76 FET, NMTB Tube, NMVB, NMDL, NMTN, NMRG'],
      ['Instruments & Spatial', 'NMPL NeuralPlinky, NMDR NeuralDrummer (GM), NMAA AmbiAlice 3D'],
    ],
    actions: [
      { label: 'Open Plugin Matrix', primary: true, fn: () => activateTab('tab-plugins') },
      { label: 'View Inventory Doc', fn: () => viewDoc('Cursor Docs/inventories/neuralmix-plugins.md') },
    ],
  },
  daws: {
    badge: 'PRODUCTION HOSTS',
    title: 'Studio One & Maschine 3',
    status: ['Active', 'badge-ok'],
    desc: 'Primary recording/mixing DAW (SW-002) with Maschine 3 (SW-003) and FaderPort 16 (HW-010 HUI/MCU). Standardizes on VST3 Stereo.',
    meta: [
      ['Third-Party Catalog', '191 Effects · 30 Instruments · 105 NI Library products'],
      ['Default Mix Chain', 'Pro-Q · CLA-76 · Neutron · Raum · H-Delay (+ NeuralMix JUCE)'],
      ['Notation', 'Guitar Pro 8 (SW-001) → GM Drums Ch 10 MIDI export'],
    ],
    actions: [
      { label: 'Cleanup Strategy', primary: true, fn: () => viewDoc('FS-Plugin-List/Flyover_Studios_Plugin_Cleanup_Strategy.md') },
      { label: 'Open Equipment', fn: () => activateTab('tab-gear') },
    ],
  },
  rigtools: {
    badge: 'STUDIO PYTHON TOOLKIT',
    title: 'DAW Rig Generator & Traktor Toolkit',
    status: ['Ready', 'badge-ok'],
    desc: 'Generates Studio One & Logic Pro setup packs + named .mid skeletons from HW-xxx IDs, alongside non-destructive Traktor backups and BPM/key/duplicate analysis.',
    meta: [
      ['DAW Rig Generator', 'Live inside Mission Control tab & fsos.generate_daw_rig MCP tool'],
      ['Traktor Safety', 'Timestamped SHA-256 ZIP backups · Quarantine-only duplicate reports'],
    ],
    actions: [
      { label: 'Open Rig Builder', primary: true, fn: () => activateTab('tab-mission') },
      { label: 'DAW Template Workflow', fn: () => viewDoc('Cursor Docs/workflows/daw-template-from-inventory.md') },
    ],
  },
  synths: {
    badge: 'USB MELODIC SYNTHS',
    title: 'Poly D & MicroFreak',
    status: ['Active', 'badge-ok'],
    desc: 'Port-isolated USB hardware synths assigned to MIDI Channels 1 (Poly D) and 2 (MicroFreak).',
    meta: [
      ['HW-011 Poly D', 'USB MIDI Ch 1 · Global settings via Synthtool / SysEx'],
      ['HW-013 MicroFreak', 'USB MIDI Ch 2 · Hybrid digital osc + analog filter'],
    ],
    actions: [
      { label: 'View MIDI Map', primary: true, fn: () => activateTab('tab-gear') },
      { label: 'Manuals Reference', fn: () => viewDoc('Cursor Docs/inventories/manuals-reference.md') },
    ],
  },
  plinky: {
    badge: 'HARDWARE ↔ PLUGIN PARITY',
    title: 'Plinky (HW-018) ↔ NeuralPlinky',
    status: ['Active', 'badge-ok'],
    desc: 'Touch granular/wavetable synth on USB MIDI Ch 3 paired with NeuralMix’s 12-voice NeuralPlinky (NMPL) plugin and 11 studio wavetable folders.',
    meta: [
      ['Preset Packs', 'Deadriot, GrainBlanc, GrainBlanc2, LPZW, Meska, Meska2 (UF2 immutable)'],
      ['Plugin Twin', 'NMPL NeuralPlinky (VST3/AU, 12 voices, 2-pole LPG & Shimmer)'],
    ],
    actions: [
      { label: 'Inspect NMPL Plugin', primary: true, fn: () => { activateTab('tab-plugins'); document.getElementById('plugin-search').value = 'NMPL'; renderPluginTable(); } },
      { label: 'Plinky Context', fn: () => viewDoc('Cursor Docs/context/plinky-context.md') },
    ],
  },
  zynthian: {
    badge: 'MULTITIMBRAL JAM RIG',
    title: 'BeatStep Pro + Joué → Zynthian V4',
    status: ['Config Active', 'badge-warn'],
    desc: 'Arturia BeatStep Pro drives Zynthian V4 over 5-pin DIN on Ch 11–13; Joué Play Pro overlays map cleanly to Ch 4–8.',
    meta: [
      ['DIN Bus', 'BSP Seq1 Ch 11 · Seq2 Ch 12 · Drum Ch 13 → Zynthian MIDI In'],
      ['Joué Overlays', 'Keys Ch 4 · Piano Ch 5 · Guitar Ch 6 · Drum Ch 7 · Audio Ch 8'],
    ],
    actions: [
      { label: 'Zynthian + Joué Workflow', primary: true, fn: () => viewDoc('Cursor Docs/workflows/zynthian-joue-midi-setup.md') },
      { label: 'MIDI Channel Table', fn: () => activateTab('tab-gear') },
    ],
  },
  legacy: {
    badge: 'DIN ARCHIVE & AMP MODELER',
    title: 'Ensoniq VFX-SD & HeadRush Core',
    status: ['Active', 'badge-ok'],
    desc: 'Roland UM-1 bidirectional DIN link to Ensoniq VFX-SD (Ch 9, immutable Gotek HFE backups) plus Quantum DIN Out to HeadRush Core (Ch 15 PC/CC).',
    meta: [
      ['HW-017 VFX-SD', 'UM-1 DIN Ch 9 (9–12 multitimbral) · Immutable archives (Rule 07)'],
      ['HW-016 HeadRush', 'Quantum DIN Ch 15 PC/CC only · Companion: NeuralRigAmp (NMRG)'],
    ],
    actions: [
      { label: 'Ensoniq Context', primary: true, fn: () => viewDoc('Cursor Docs/context/ensoniq-context.md') },
      { label: 'HeadRush Context', fn: () => viewDoc('Cursor Docs/context/headrush-context.md') },
    ],
  },
};

function selectPatchNode(key) {
  const info = PATCH_NODES[key];
  if (!info) return;
  document.querySelectorAll('.patch-node').forEach(n => n.classList.toggle('selected', n.dataset.node === key));
  document.getElementById('insp-badge').textContent = info.badge;
  document.getElementById('insp-title').textContent = info.title;
  const st = document.getElementById('insp-status');
  st.textContent = info.status[0];
  st.className = `badge ${info.status[1]}`;
  document.getElementById('insp-desc').textContent = info.desc;

  const metaEl = document.getElementById('insp-meta');
  metaEl.replaceChildren();
  info.meta.forEach(([k, v]) => {
    const box = document.createElement('div');
    box.className = 'insp-kv';
    const kEl = document.createElement('div');
    kEl.className = 'insp-k';
    kEl.textContent = k;
    const vEl = document.createElement('div');
    vEl.textContent = v;
    box.append(kEl, vEl);
    metaEl.appendChild(box);
  });

  const actEl = document.getElementById('insp-actions');
  actEl.replaceChildren();
  info.actions.forEach(a => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `btn btn-sm ${a.primary ? 'btn-primary' : 'btn-outline'}`;
    b.textContent = a.label;
    b.addEventListener('click', a.fn);
    actEl.appendChild(b);
  });
}

document.querySelectorAll('.patch-node').forEach(node => {
  node.addEventListener('click', () => selectPatchNode(node.dataset.node));
  node.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectPatchNode(node.dataset.node); }
  });
});
selectPatchNode('fsos');

// ---------------------------------------------------------------------------
// 9. MCP & fs-maestro Hub (Live Server Probing & Tool Runner)
// ---------------------------------------------------------------------------

function updateHeaderTelemetry(state) {
  const byId = Object.fromEntries((state.servers || []).map(s => [s.id, s]));
  const applyPill = (id, dotId, txtId) => {
    const s = byId[id];
    const dot = document.getElementById(dotId);
    const txt = document.getElementById(txtId);
    if (!s || !dot || !txt) return;
    dot.className = `dot ${s.status === 'online' ? 'dot-ok' : (s.status === 'offline' ? 'dot-err' : 'dot-warn')}`;
    txt.textContent = s.status === 'online' ? (s.latency_ms != null ? `${s.latency_ms}ms` : 'online') : s.status;
  };
  applyPill('fs-maestro', 'dot-maestro', 'txt-maestro');
  applyPill('neuralmix', 'dot-neuralmix', 'txt-neuralmix');
  applyPill('fs-os', 'dot-fsos', 'txt-fsos');
}

function renderMcpHub() {
  updateHeaderTelemetry(mcpState);

  const cardsWrap = document.getElementById('mcp-server-cards');
  if (cardsWrap) {
    cardsWrap.replaceChildren();
    (mcpState.servers || []).forEach(s => {
      const card = document.createElement('div');
      card.className = 'card';
      const head = document.createElement('div');
      head.className = 'card-head';
      const h3 = document.createElement('h3');
      h3.textContent = s.name;
      const badge = document.createElement('span');
      badge.className = `badge ${s.status === 'online' ? 'badge-ok' : (s.status === 'offline' ? 'badge-err' : 'badge-warn')}`;
      badge.textContent = s.latency_ms != null && s.status === 'online' ? `${s.status} · ${s.latency_ms}ms` : s.status;
      head.append(h3, badge);

      const p = document.createElement('p');
      p.style.fontSize = '0.8rem';
      p.className = 'muted';
      p.textContent = s.status_detail || s.role;

      const meta = document.createElement('div');
      meta.className = 'mono muted';
      meta.style.fontSize = '0.73rem';
      meta.style.marginTop = '0.5rem';
      meta.textContent = `${s.transport} · ${s.url} · policy: ${s.safety_policy}`;

      card.append(head, p, meta);
      cardsWrap.appendChild(card);
    });
  }

  const tools = mcpState.tools || [];
  const countEl = document.getElementById('mcp-tool-count');
  if (countEl) countEl.textContent = `${tools.length} tools`;

  const listWrap = document.getElementById('mcp-tool-list');
  if (listWrap) {
    listWrap.replaceChildren();
    tools.forEach(t => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = `mcp-tool-btn ${selectedTool && selectedTool.name === t.name ? 'active' : ''}`;
      const top = document.createElement('div');
      top.style.display = 'flex';
      top.style.justifyContent = 'space-between';
      top.style.gap = '0.5rem';
      const name = document.createElement('span');
      name.className = 'mono';
      name.style.fontSize = '0.8rem';
      name.style.fontWeight = '600';
      name.textContent = t.name;
      const srv = document.createElement('span');
      srv.className = 'muted';
      srv.style.fontSize = '0.72rem';
      srv.textContent = t.server_id;
      top.append(name, srv);

      const desc = document.createElement('div');
      desc.className = 'muted';
      desc.style.fontSize = '0.74rem';
      desc.style.marginTop = '0.2rem';
      desc.textContent = t.description || '';

      b.append(top, desc);
      b.addEventListener('click', () => selectMcpTool(t));
      listWrap.appendChild(b);
    });
  }

  if (!selectedTool && tools.length) selectMcpTool(tools[0]);
}

function selectMcpTool(tool) {
  selectedTool = tool;
  document.getElementById('runner-tool-name').textContent = tool.name;
  document.getElementById('runner-tool-desc').textContent = `[${tool.server_id}] ${tool.description || ''}`;
  document.getElementById('runner-args-json').value = JSON.stringify(tool.default_args || {}, null, 2);
  document.getElementById('runner-output').textContent = '// Ready — click Execute Tool';
  renderMcpHub();
}

function appendMissionFeed(title, detail, ok = true) {
  const feed = document.getElementById('mission-mcp-feed');
  if (!feed) return;
  const item = document.createElement('div');
  item.className = `feed-item ${ok ? 'feed-ok' : 'feed-warn'}`;
  const top = document.createElement('div');
  top.className = 'feed-top';
  const tSpan = document.createElement('span');
  tSpan.className = 'mono';
  tSpan.textContent = title;
  const timeSpan = document.createElement('span');
  timeSpan.className = 'mono muted';
  timeSpan.textContent = new Date().toLocaleTimeString();
  top.append(tSpan, timeSpan);
  const sub = document.createElement('div');
  sub.className = 'feed-sub';
  sub.textContent = detail;
  item.append(top, sub);
  feed.prepend(item);
}

async function probeMcpServers(jumpToHub = false) {
  try {
    const resp = await fetch('/api/mcp/servers?probe=1');
    mcpState = await resp.json();
    renderMcpHub();
    appendMissionFeed('mcp.probe_all', `${mcpState.online_count}/${mcpState.total_count} servers online`, true);
    if (jumpToHub) activateTab('tab-mcp');
  } catch (err) {
    appendMissionFeed('mcp.probe_all', err.message, false);
  }
}

async function runToolDirect(serverId, toolName, argsObj) {
  const tool = (mcpState.tools || []).find(t => t.name === toolName) || { server_id: serverId, name: toolName, default_args: argsObj };
  selectMcpTool(tool);
  activateTab('tab-mcp');
  await executeSelectedTool();
}

async function executeSelectedTool() {
  if (!selectedTool) return;
  const outEl = document.getElementById('runner-output');
  const dryRun = document.getElementById('runner-dry-run')?.checked ?? true;
  let parsedArgs = {};
  try {
    parsedArgs = JSON.parse(document.getElementById('runner-args-json').value || '{}');
  } catch (err) {
    outEl.textContent = `Invalid JSON arguments: ${err.message}`;
    return;
  }

  outEl.textContent = 'Running...';
  try {
    const resp = await fetch('/api/mcp/invoke', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        server_id: selectedTool.server_id,
        tool: selectedTool.name,
        arguments: parsedArgs,
        dry_run: dryRun,
      }),
    });
    const data = await resp.json();
    outEl.textContent = JSON.stringify(data, null, 2);
    appendMissionFeed(selectedTool.name, data.ok ? 'Succeeded' : (data.error || 'Error'), Boolean(data.ok));
  } catch (err) {
    outEl.textContent = `Invocation error: ${err.message}`;
  }
}

document.getElementById('btn-mcp-refresh')?.addEventListener('click', () => probeMcpServers(false));
document.getElementById('btn-probe-mcp')?.addEventListener('click', () => probeMcpServers(false));
document.getElementById('btn-runner-exec')?.addEventListener('click', executeSelectedTool);
renderMcpHub();

// ---------------------------------------------------------------------------
// 10. Equipment, Software, MIDI & Document Filters (Fixes AUD-06!)
// ---------------------------------------------------------------------------

document.getElementById('gear-search')?.addEventListener('input', e => {
  const q = e.target.value.trim().toLowerCase();
  document.querySelectorAll('.gear-card[data-gear-search]').forEach(card => {
    const match = !q || card.dataset.gearSearch.toLowerCase().includes(q);
    card.classList.toggle('hidden', !match);
  });
});

document.querySelectorAll('.midi-bus-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.midi-bus-btn').forEach(b => b.classList.toggle('chip-active', b === btn));
    const bus = btn.dataset.bus;
    document.querySelectorAll('#midi-tbody tr').forEach(tr => {
      tr.classList.toggle('hidden', bus !== 'ALL' && tr.dataset.bus !== bus);
    });
  });
});

document.getElementById('doc-search')?.addEventListener('input', e => {
  const q = e.target.value.trim().toLowerCase();
  document.querySelectorAll('.doc-item[data-doc-search]').forEach(item => {
    const match = !q || item.dataset.docSearch.toLowerCase().includes(q);
    item.classList.toggle('hidden', !match);
  });
});

// ---------------------------------------------------------------------------
// 11. Settings (<dialog>) & Studio Assistant Drawer
// ---------------------------------------------------------------------------

const settingsDialog = document.getElementById('settings-dialog');
const providerSelect = document.getElementById('llm-provider');
const ollamaFields = document.getElementById('ollama-fields');

function syncOllamaVisibility() {
  if (ollamaFields && providerSelect) {
    ollamaFields.classList.toggle('hidden', providerSelect.value !== 'ollama');
  }
}

document.getElementById('btn-settings')?.addEventListener('click', () => {
  providerSelect.value = localStorage.getItem('flyover_provider') || 'openai';
  document.getElementById('api-key-input').value = localStorage.getItem('flyover_api_key') || '';
  document.getElementById('ollama-url-input').value = localStorage.getItem('flyover_ollama_url') || 'http://127.0.0.1:11434';
  document.getElementById('ollama-model-input').value = localStorage.getItem('flyover_ollama_model') || 'llama3.2';
  syncOllamaVisibility();
  settingsDialog?.showModal();
});

providerSelect?.addEventListener('change', syncOllamaVisibility);

document.getElementById('btn-save-settings')?.addEventListener('click', () => {
  const key = document.getElementById('api-key-input').value.trim();
  if (key) localStorage.setItem('flyover_api_key', key);
  else localStorage.removeItem('flyover_api_key');
  localStorage.setItem('flyover_provider', providerSelect.value);
  localStorage.setItem('flyover_ollama_url', document.getElementById('ollama-url-input').value.trim());
  localStorage.setItem('flyover_ollama_model', document.getElementById('ollama-model-input').value.trim());
  settingsDialog?.close();
});

document.getElementById('btn-reload-ctx')?.addEventListener('click', async () => {
  const st = document.getElementById('context-reload-status');
  st.textContent = 'Reloading...';
  try {
    const resp = await fetch('/api/reload-context', { method: 'POST' });
    const data = await resp.json();
    st.textContent = `Reloaded compact index (${data.length.toLocaleString()} chars · ~${data.approx_tokens.toLocaleString()} tokens).`;
  } catch (err) {
    st.textContent = `Reload error: ${err.message}`;
  }
});

// Slide-out Assistant
const chatPanel = document.getElementById('chat-panel');
function toggleChat() {
  chatPanel?.classList.toggle('hidden');
  if (chatPanel && !chatPanel.classList.contains('hidden')) {
    document.getElementById('chat-input')?.focus();
  }
}
document.getElementById('btn-chat')?.addEventListener('click', toggleChat);
document.getElementById('btn-chat-close')?.addEventListener('click', toggleChat);

function appendChatMessage(role, content) {
  const container = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;
  if (role === 'assistant') {
    safeSetHTML(div, `<div class="markdown-body">${simpleMarkdownToHtml(content)}</div>`);
  } else {
    div.textContent = content;
  }
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

document.getElementById('chat-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const input = document.getElementById('chat-input');
  const message = input.value.trim();
  if (!message) return;

  input.value = '';
  appendChatMessage('user', message);
  chatHistory.push({ role: 'user', content: message });

  try {
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        history: chatHistory,
        api_key: localStorage.getItem('flyover_api_key') || '',
        provider: localStorage.getItem('flyover_provider') || 'openai',
        ollama_url: localStorage.getItem('flyover_ollama_url') || 'http://127.0.0.1:11434',
        ollama_model: localStorage.getItem('flyover_ollama_model') || 'llama3.2',
        mode: modeSelect?.value || 'Studio Tech',
      }),
    });
    const data = await resp.json();
    if (!resp.ok || data.error) {
      appendChatMessage('error', data.error || 'Chat error');
      if (data.needs_key) settingsDialog?.showModal();
    } else {
      appendChatMessage('assistant', data.response);
      chatHistory.push({ role: 'assistant', content: data.response });
    }
  } catch (err) {
    appendChatMessage('error', `Connection error: ${err.message}`);
  }
});

// Keyboard shortcuts: Cmd/Ctrl+J (Assistant), Cmd/Ctrl+K (Mission Control Command Bar)
document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'j') {
    e.preventDefault();
    toggleChat();
  } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    activateTab('tab-mission');
    document.getElementById('mission-cmd-input')?.focus();
  }
});
