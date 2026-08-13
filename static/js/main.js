/* ==========================================================
   main.js — shared shell behaviour + API helper used by all pages
   ========================================================== */

document.addEventListener('DOMContentLoaded', () => {
  const sidebar = document.getElementById('sidebar');
  const toggleBtn = document.getElementById('sidebarToggle');
  if (toggleBtn && sidebar) {
    let backdrop = document.querySelector('.sidebar-backdrop');
    if (!backdrop) {
      backdrop = document.createElement('div');
      backdrop.className = 'sidebar-backdrop';
      document.body.appendChild(backdrop);
    }
    const close = () => { sidebar.classList.remove('show'); backdrop.classList.remove('show'); };
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('show');
      backdrop.classList.toggle('show');
    });
    backdrop.addEventListener('click', close);
  }

  const logoutLink = document.getElementById('logoutLink');
  if (logoutLink) {
    logoutLink.addEventListener('click', async (e) => {
      e.preventDefault();
      try {
        await fetch('/api/auth/logout', { method: 'POST' });
      } catch (err) {
        console.error(err);
      }
      window.location.href = '/login';
    });
  }
});

/**
 * Generic POST-JSON helper used by every prediction form.
 * Never invents its own risk logic — always relays exactly what
 * the backend returns.
 *
 * @param {string} endpoint e.g. "/api/predict/diabetes"
 * @param {object} payload  request body, field names per Model Contract
 * @returns {Promise<object>} response body per Model Contract
 */
async function postPrediction(endpoint, payload) {
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });

  let body;
  try {
    body = await res.json();
  } catch (e) {
    throw new ApiError('Server mengembalikan respons yang tidak valid.', res.status);
  }

  if (!res.ok || body.success === false) {
    throw new ApiError(extractApiErrorMessage(body), res.status);
  }
  return body;
}

/**
 * Backend error shape is always { success: false, error: { code, message, fields } }.
 * This is the single place that unwraps it so every page shows a readable message
 * instead of raw error/stack trace details.
 */
function extractApiErrorMessage(body) {
  return (body && body.error && body.error.message) || 'Terjadi kesalahan pada server.';
}

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/** Small helper to escape user text before injecting into innerHTML */
function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str ?? '';
  return div.innerHTML;
}

/** Persist a prediction result into sessionStorage so result.html can render it */
function stashResult(resultBody, diseaseDisplayName) {
  sessionStorage.setItem('lastResult', JSON.stringify({
    ...resultBody,
    disease_display_name: diseaseDisplayName,
    timestamp: new Date().toISOString()
  }));
}

function readStashedResult() {
  const raw = sessionStorage.getItem('lastResult');
  return raw ? JSON.parse(raw) : null;
}
