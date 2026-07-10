/* ============================================================
   main.js  —  Smart Farming Agent (Kiranmai Kandhari)
   Global JavaScript — dark mode, navbar, toast, utilities
   ============================================================ */

'use strict';

// ─────────────────────────────────────────────────────────────────────────────
// 1. DARK MODE
// ─────────────────────────────────────────────────────────────────────────────
(function initDarkMode() {
  const html      = document.documentElement;
  const btn       = document.getElementById('darkModeToggle');
  const icon      = document.getElementById('darkModeIcon');
  const STORAGE   = 'krishi_theme';

  function applyTheme(theme) {
    html.setAttribute('data-bs-theme', theme);
    if (icon) {
      icon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    }
    localStorage.setItem(STORAGE, theme);
  }

  // Restore saved theme or detect system preference
  const saved = localStorage.getItem(STORAGE);
  const pref  = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  applyTheme(saved || pref);

  if (btn) {
    btn.addEventListener('click', () => {
      const current = html.getAttribute('data-bs-theme');
      applyTheme(current === 'dark' ? 'light' : 'dark');
    });
  }
})();

// ─────────────────────────────────────────────────────────────────────────────
// 2. TOAST NOTIFICATION
// ─────────────────────────────────────────────────────────────────────────────
function showToast(message, type = 'success', duration = 3000) {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const bgMap = {
    success: '#198754',
    danger:  '#dc3545',
    warning: '#fd7e14',
    info:    '#0dcaf0',
  };

  const toast = document.createElement('div');
  toast.className   = 'toast-msg';
  toast.textContent = message;
  toast.style.background = bgMap[type] || bgMap.success;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity   = '0';
    toast.style.transform = 'translateY(20px)';
    toast.style.transition = '.3s ease';
    setTimeout(() => toast.remove(), 350);
  }, duration);
}

// ─────────────────────────────────────────────────────────────────────────────
// 3. AUTO-RESIZE TEXTAREA
// ─────────────────────────────────────────────────────────────────────────────
function autoResizeTextarea(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 120) + 'px';
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('textarea').forEach(ta => {
    ta.addEventListener('input', () => autoResizeTextarea(ta));
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 4. ACTIVE NAV LINK HIGHLIGHT (fallback for Jinja active check)
// ─────────────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const path  = window.location.pathname;
  const links = document.querySelectorAll('.navbar-main .nav-link');
  links.forEach(link => {
    const href = link.getAttribute('href');
    if (href && href !== '/' && path.startsWith(href)) {
      link.classList.add('active');
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 5. RENDER MARKDOWN in .rendered-md elements (on page load for history)
// ─────────────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  if (typeof marked === 'undefined') return;
  document.querySelectorAll('.rendered-md').forEach(el => {
    if (el.dataset.rendered) return;
    el.innerHTML = marked.parse(el.textContent || '');
    el.dataset.rendered = '1';
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 6. SCROLL TO BOTTOM HELPER (used by chat.js)
// ─────────────────────────────────────────────────────────────────────────────
function scrollToBottom(el, smooth = true) {
  if (!el) return;
  el.scrollTo({ top: el.scrollHeight, behavior: smooth ? 'smooth' : 'instant' });
}

// ─────────────────────────────────────────────────────────────────────────────
// 7. URL QUERY PARAM HELPER
// ─────────────────────────────────────────────────────────────────────────────
function getQueryParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}
