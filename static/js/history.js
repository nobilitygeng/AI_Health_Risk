/* ==========================================================
   history.js
   ========================================================== */

const DISEASE_LABEL = { diabetes: 'Diabetes', heart: 'Jantung', obesity: 'Obesitas', hypertension: 'Hipertensi' };
const RISK_META = {
  low: { label: 'Rendah' }, medium: { label: 'Sedang' }, high: { label: 'Tinggi' }
};

let allHistory = [];

async function loadHistory() {
  const res = await fetch('/api/history');
  const body = await res.json().catch(() => ({}));
  if (!res.ok || body.success === false) {
    throw new Error(extractApiErrorMessage(body));
  }
  return body.history || [];
}

async function deleteHistoryItem(id) {
  const res = await fetch(`/api/history/${id}`, { method: 'DELETE' });
  const body = await res.json().catch(() => ({}));
  if (!res.ok || body.success === false) {
    throw new Error(extractApiErrorMessage(body));
  }
}

function renderHistory(items) {
  const body = document.getElementById('historyTableBody');
  const wrap = document.getElementById('historyTableWrap');
  const empty = document.getElementById('historyEmpty');

  if (items.length === 0) {
    wrap.style.display = 'none';
    empty.style.display = 'block';
    return;
  }
  wrap.style.display = 'block';
  empty.style.display = 'none';

  body.innerHTML = items.map(item => `
    <tr data-id="${item.id}">
      <td class="ps-4 small text-muted">${escapeHtml((item.created_at || '').slice(0, 10))}</td>
      <td class="fw-semibold small">${escapeHtml(DISEASE_LABEL[item.disease] || item.disease)}</td>
      <td class="small">${escapeHtml(item.label)}</td>
      <td class="small text-mono">${Math.round(item.probability * 100)}%</td>
      <td><span class="badge-risk ${item.risk_level}"><span class="dot"></span>${RISK_META[item.risk_level]?.label || item.risk_level}</span></td>
      <td class="pe-4 text-end">
        <button type="button" class="btn btn-sm btn-outline-secondary btn-delete-history" data-id="${item.id}" aria-label="Hapus">
          <i class="bi bi-trash3"></i>
        </button>
      </td>
    </tr>`).join('');

  body.querySelectorAll('.btn-delete-history').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const id = btn.dataset.id;
      if (!window.confirm('Hapus riwayat pemeriksaan ini?')) return;
      btn.disabled = true;
      try {
        await deleteHistoryItem(id);
        allHistory = allHistory.filter(h => String(h.id) !== String(id));
        const activeFilter = document.getElementById('filterDisease').value;
        renderHistory(activeFilter === 'all' ? allHistory : allHistory.filter(h => h.disease === activeFilter));
      } catch (err) {
        console.error(err);
        btn.disabled = false;
        window.alert('Gagal menghapus riwayat. Coba lagi.');
      }
    });
  });
}

document.addEventListener('DOMContentLoaded', async () => {
  try {
    allHistory = await loadHistory();
    document.getElementById('historyLoading').style.display = 'none';
    renderHistory(allHistory);
  } catch (err) {
    document.getElementById('historyLoading').style.display = 'none';
    document.getElementById('historyEmpty').style.display = 'block';
    console.error(err);
  }

  document.getElementById('filterDisease').addEventListener('change', (e) => {
    const val = e.target.value;
    const filtered = val === 'all' ? allHistory : allHistory.filter(h => h.disease === val);
    renderHistory(filtered);
  });
});
