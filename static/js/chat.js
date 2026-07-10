/* ============================================================
   chat.js  —  Smart Farming Agent
   AI Chat page JavaScript: send messages, render replies,
   typing indicator, inject prompts, clear chat, char counter.
   ============================================================ */

'use strict';

// ─────────────────────────────────────────────────────────────────────────────
// DOM references (assigned after DOMContentLoaded)
// ─────────────────────────────────────────────────────────────────────────────
let chatMessages;
let chatForm;
let chatInput;
let sendBtn;
let typingIndicator;
let charCount;
let langSelect;

// ─────────────────────────────────────────────────────────────────────────────
// Initialise
// ─────────────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  chatMessages     = document.getElementById('chatMessages');
  chatForm         = document.getElementById('chatForm');
  chatInput        = document.getElementById('chatInput');
  sendBtn          = document.getElementById('sendBtn');
  typingIndicator  = document.getElementById('typingIndicator');
  charCount        = document.getElementById('charCount');
  langSelect       = document.getElementById('langSelect');

  // Scroll to bottom of existing history
  scrollToBottom(chatMessages, false);

  // Character counter
  chatInput.addEventListener('input', () => {
    const len = chatInput.value.length;
    charCount.textContent = len + ' / 2000';
    autoResizeTextarea(chatInput);
  });

  // Enter to send (Shift+Enter = new line)
  chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      chatForm.dispatchEvent(new Event('submit'));
    }
  });

  // Form submit
  chatForm.addEventListener('submit', handleSubmit);
});

// ─────────────────────────────────────────────────────────────────────────────
// Handle form submit
// ─────────────────────────────────────────────────────────────────────────────
async function handleSubmit(e) {
  e.preventDefault();

  const message = chatInput.value.trim();
  if (!message) return;

  // Read optional context fields
  const context = {};
  const ctxState = document.getElementById('ctxState');
  const ctxCrop  = document.getElementById('ctxCrop');
  const ctxCity  = document.getElementById('ctxCity');
  if (ctxState && ctxState.value.trim()) context.state = ctxState.value.trim();
  if (ctxCrop  && ctxCrop.value.trim())  context.crop  = ctxCrop.value.trim();
  if (ctxCity  && ctxCity.value.trim())  context.city  = ctxCity.value.trim();
  if (langSelect && langSelect.value)    context.language = langSelect.value;

  // Append user bubble
  appendUserMessage(message);

  // Clear input
  chatInput.value = '';
  charCount.textContent = '0 / 2000';
  autoResizeTextarea(chatInput);

  // Disable send while waiting
  setInputEnabled(false);
  showTyping(true);

  try {
    const res  = await fetch('/api/chat', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ message, context }),
    });

    const data = await res.json();

    if (res.ok && data.reply) {
      appendAiMessage(data.reply);
    } else {
      appendAiMessage(
        '⚠️ Sorry, something went wrong. Please try again.\n\n' +
        (data.error || '')
      );
    }
  } catch (err) {
    console.error('Chat error:', err);
    appendAiMessage('⚠️ Network error. Please check your connection and try again.');
  } finally {
    showTyping(false);
    setInputEnabled(true);
    chatInput.focus();
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// Append message bubbles
// ─────────────────────────────────────────────────────────────────────────────
function appendUserMessage(text) {
  const row = document.createElement('div');
  row.className = 'msg-row msg-row-user';
  row.innerHTML = `
    <div class="msg-bubble msg-bubble-user">
      <div class="msg-content">${escapeHtml(text)}</div>
    </div>
    <div class="user-avatar"><i class="bi bi-person"></i></div>
  `;
  chatMessages.appendChild(row);
  scrollToBottom(chatMessages);
}

function appendAiMessage(markdown) {
  const row = document.createElement('div');
  row.className = 'msg-row msg-row-ai';

  const now  = new Date();
  const time = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  // Render markdown if marked.js is available, otherwise plain text
  const html = (typeof marked !== 'undefined')
    ? marked.parse(markdown)
    : escapeHtml(markdown).replace(/\n/g, '<br>');

  row.innerHTML = `
    <div class="ai-avatar-xs"><i class="bi bi-robot"></i></div>
    <div class="msg-bubble msg-bubble-ai">
      <div class="msg-content rendered-md">${html}</div>
      <div class="msg-time">${time} · IBM Granite AI</div>
    </div>
  `;
  chatMessages.appendChild(row);
  scrollToBottom(chatMessages);
}

// ─────────────────────────────────────────────────────────────────────────────
// Inject a quick-topic prompt into the input
// ─────────────────────────────────────────────────────────────────────────────
function injectPrompt(text) {
  chatInput.value = text;
  charCount.textContent = text.length + ' / 2000';
  autoResizeTextarea(chatInput);
  chatInput.focus();
}

// ─────────────────────────────────────────────────────────────────────────────
// Clear conversation
// ─────────────────────────────────────────────────────────────────────────────
async function clearChat() {
  try {
    await fetch('/api/clear-chat', { method: 'POST' });
  } catch (_) { /* best-effort */ }

  // Remove all messages except the first welcome bubble
  const rows = chatMessages.querySelectorAll('.msg-row');
  rows.forEach((row, i) => { if (i > 0) row.remove(); });

  chatInput.value = '';
  charCount.textContent = '0 / 2000';
  autoResizeTextarea(chatInput);
  showToast('Conversation cleared.', 'success');
}

// ─────────────────────────────────────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────────────────────────────────────
function showTyping(visible) {
  if (!typingIndicator) return;
  typingIndicator.classList.toggle('d-none', !visible);
  if (visible) scrollToBottom(chatMessages);
}

function setInputEnabled(enabled) {
  chatInput.disabled = !enabled;
  sendBtn.disabled   = !enabled;
}

function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}
