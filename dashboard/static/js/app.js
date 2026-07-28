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
// Settings
// ---------------------------------------------------------------------------

function openSettings() {
  const overlay = document.getElementById('settings-overlay');
  overlay.classList.remove('hidden');

  document.getElementById('api-key-input').value = localStorage.getItem('flyover_api_key') || '';
  document.getElementById('llm-provider').value = localStorage.getItem('flyover_provider') || 'openai';
}

function closeSettings() {
  document.getElementById('settings-overlay').classList.add('hidden');
}

function saveSettings() {
  const key = document.getElementById('api-key-input').value.trim();
  const provider = document.getElementById('llm-provider').value;

  if (key) localStorage.setItem('flyover_api_key', key);
  else localStorage.removeItem('flyover_api_key');

  localStorage.setItem('flyover_provider', provider);
  closeSettings();
}

document.getElementById('btn-settings').addEventListener('click', openSettings);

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
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
    e.preventDefault();
    navigateTo('documents');
    const search = document.getElementById('doc-search');
    if (search) search.focus();
  }
});
