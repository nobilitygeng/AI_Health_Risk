/* ==========================================================
   dashboard.js
   ========================================================== */

const RISK_META = {
  low:    { label: 'Rendah', color: '#14B8A6', bg: 'var(--c-secondary-soft)', icon: 'bi-shield-check' },
  medium: { label: 'Sedang', color: '#F59E0B', bg: 'var(--c-warning-soft)',  icon: 'bi-exclamation-diamond' },
  high:   { label: 'Tinggi', color: '#EF4444', bg: 'var(--c-danger-soft)',   icon: 'bi-exclamation-triangle' }
};
const DISEASE_LABEL = {
  diabetes: 'Diabetes', heart: 'Jantung', obesity: 'Obesitas', hypertension: 'Hipertensi'
};
const DISEASE_ICON = {
  diabetes: 'bi-droplet-half', heart: 'bi-heart-pulse', obesity: 'bi-person-arms-up', hypertension: 'bi-activity'
};

/**
 * There is no /api/dashboard/summary endpoint in the Model Contract, so the
 * dashboard is built entirely from the real GET /api/history response —
 * counts and the "recent" list are derived client-side from that data.
 */
async function loadDashboardData() {
  const res = await fetch('/api/history');
  const body = await res.json().catch(() => ({}));
  if (!res.ok || body.success === false) {
    throw new Error(extractApiErrorMessage(body));
  }
  const history = body.history || [];

  const counts = { low: 0, medium: 0, high: 0 };
  history.forEach((item) => {
    if (counts[item.risk_level] !== undefined) counts[item.risk_level] += 1;
  });

  const recent = [...history]
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 5)
    .map((item) => ({
      disease: item.disease,
      label: item.label,
      risk_level: item.risk_level,
      probability: item.probability,
      date: item.created_at ? item.created_at.slice(0, 10) : ''
    }));

  return { total: history.length, ...counts, recent };
}

function renderStats(data) {
  document.getElementById('statTotal').textContent = data.total;
  document.getElementById('statLow').textContent = data.low;
  document.getElementById('statMedium').textContent = data.medium;
  document.getElementById('statHigh').textContent = data.high;
}

function renderRecent(data) {
  const list = document.getElementById('recentList');
  const empty = document.getElementById('recentEmpty');
  if (!data.recent || data.recent.length === 0) {
    empty.style.display = 'block';
    return;
  }
  list.innerHTML = data.recent.map((item) => {
    const meta = RISK_META[item.risk_level] || RISK_META.low;
    return `
      <div class="history-mini-row">
        <div class="d-flex align-items-center gap-3">
          <div class="history-mini-icon" style="background:${meta.bg};color:${meta.color};">
            <i class="bi ${DISEASE_ICON[item.disease] || 'bi-clipboard2-pulse'}"></i>
          </div>
          <div>
            <div class="fw-semibold small">${escapeHtml(DISEASE_LABEL[item.disease] || item.disease)}</div>
            <div class="text-muted" style="font-size:.78rem;">${escapeHtml(item.date)} · ${escapeHtml(item.label)}</div>
          </div>
        </div>
        <span class="badge-risk ${item.risk_level}"><span class="dot"></span>${meta.label}</span>
      </div>`;
  }).join('');
}

function renderChart(data) {
  const ctx = document.getElementById('riskChart');
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Risiko Rendah', 'Risiko Sedang', 'Risiko Tinggi'],
      datasets: [{
        data: [data.low, data.medium, data.high],
        backgroundColor: ['#14B8A6', '#F59E0B', '#EF4444'],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '68%',
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 10, font: { size: 11 } } } }
    }
  });
}

function renderTips() {
  const tips = [
    { icon: 'bi-cup-straw', text: 'Minum air putih minimal 8 gelas sehari.' },
    { icon: 'bi-egg-fried', text: 'Kurangi konsumsi makanan tinggi garam dan gula.' },
    { icon: 'bi-bicycle', text: 'Lakukan aktivitas fisik minimal 30 menit per hari.' },
    { icon: 'bi-moon-stars', text: 'Jaga waktu tidur 7–8 jam setiap malam.' }
  ];
  document.getElementById('tipsList').innerHTML = tips.map(t => `
    <div class="tip-item">
      <i class="bi ${t.icon}" style="color:var(--c-primary);"></i>
      <span class="small">${escapeHtml(t.text)}</span>
    </div>`).join('');
}

document.addEventListener('DOMContentLoaded', async () => {
  renderTips();
  try {
    const data = await loadDashboardData();
    renderStats(data);
    renderRecent(data);
    renderChart(data);
  } catch (err) {
    console.error(err);
  }
});
