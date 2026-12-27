function toggleTheme() {
  const root = document.documentElement;
  const cur = root.getAttribute('data-theme');
  root.setAttribute('data-theme', cur === 'dark' ? '' : 'dark');
}

function toast(message, type = '') {
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  el.textContent = message;
  document.getElementById('toast-root').appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

const symptomInput = document.getElementById('symptom');
const datalist = document.getElementById('symptoms');
const symptomMap = {};

symptomInput.addEventListener('input', async () => {
  const q = symptomInput.value.trim();
  if (q.length < 2) return;
  const r = await fetch(`/api/symptoms/?q=${encodeURIComponent(q)}`);
  const d = await r.json();
  datalist.innerHTML = d.results.map(s => {
    symptomMap[s.name] = s.uuid;
    return `<option value="${s.name}"></option>`;
  }).join('');
});

function renderPath(path) {
  if (!path) return '<p>مسیری یافت نشد.</p>';
  const items = path.map(node => {
    const label = node.startsWith('C:') ? `بیماری ${node.slice(2)}` : `علامت ${node.slice(2)}`;
    return `<li>${label}</li>`;
  }).join('');
  return `<ul class="timeline">${items}</ul>`;
}

function renderResult(d, algorithm) {
  if (d.error) return `<p style="color:var(--danger)">خطا: ${d.error}</p>`;
  return `
    <p><b>الگوریتم:</b> ${algorithm}</p>
    ${renderPath(d.path)}
    <div class="metrics">
      <div class="metric"><div class="label">هزینه</div><div class="value">${d.cost ?? '—'}</div></div>
      <div class="metric"><div class="label">گره بسط‌یافته</div><div class="value">${d.expanded ?? '—'}</div></div>
      <div class="metric"><div class="label">زمان (ms)</div><div class="value">${d.elapsed_ms != null ? d.elapsed_ms.toFixed(1) : '—'}</div></div>
    </div>`;
}

async function run() {
  const name = symptomInput.value.trim();
  const uuid = symptomMap[name];
  const algorithm = document.getElementById('algo').value;
  if (!uuid) { toast('علامت را از لیست انتخاب کن', 'error'); return; }

  const resultEl = document.getElementById('result');
  resultEl.innerHTML = '<div class="skeleton"></div>';

  try {
    const r = await fetch('/api/diagnose/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({symptom_uuid: uuid, algorithm})
    });
    const d = await r.json();
    resultEl.innerHTML = renderResult(d, algorithm);
  } catch (e) {
    resultEl.innerHTML = `<p style="color:var(--danger)">خطای شبکه: ${e.message}</p>`;
    toast('اجرای الگوریتم ناموفق بود', 'error');
  }
}

let compareChart = null;

async function compare() {
  const name = symptomInput.value.trim();
  const uuid = symptomMap[name];
  if (!uuid) { toast('علامت را از لیست انتخاب کن', 'error'); return; }

  const tableEl = document.getElementById('compare-table');
  tableEl.innerHTML = '<div class="skeleton"></div>';

  try {
    const r = await fetch(`/api/compare/?symptom_uuid=${encodeURIComponent(uuid)}`);
    const d = await r.json();

    const rows = Object.entries(d).map(([alg, res]) => `
      <tr>
        <td>${alg}</td>
        <td>${res.cost ?? '—'}</td>
        <td>${res.expanded ?? '—'}</td>
        <td>${res.elapsed_ms != null ? res.elapsed_ms.toFixed(1) : '—'}</td>
        <td>${res.error ?? ''}</td>
      </tr>`).join('');

    tableEl.innerHTML = `
      <table>
        <tr><th>الگوریتم</th><th>هزینه</th><th>بسط</th><th>زمان (ms)</th><th>خطا</th></tr>
        ${rows}
      </table>`;

    const labels = Object.keys(d);
    const costs = labels.map(a => d[a].cost ?? 0);
    const expanded = labels.map(a => d[a].expanded ?? 0);

    if (compareChart) compareChart.destroy();
    const ctx = document.getElementById('compare-chart').getContext('2d');
    compareChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          { label: 'هزینه', data: costs, backgroundColor: '#0F766E' },
          { label: 'گره بسط‌یافته', data: expanded, backgroundColor: '#ADB5BD' }
        ]
      },
      options: {
        responsive: true,
        plugins: { legend: { position: 'bottom' } },
        scales: { y: { beginAtZero: true } }
      }
    });
  } catch (e) {
    tableEl.innerHTML = `<p style="color:var(--danger)">خطا: ${e.message}</p>`;
    toast('مقایسه ناموفق بود', 'error');
  }
}

const wizardSymptoms = [];

document.getElementById('wizard-symptom').addEventListener('input', async (e) => {
  const q = e.target.value.trim();
  if (q.length < 2) return;
  const r = await fetch(`/api/symptoms/?q=${encodeURIComponent(q)}`);
  const d = await r.json();
  datalist.innerHTML = d.results.map(s => {
    symptomMap[s.name] = s.uuid;
    return `<option value="${s.name}"></option>`;
  }).join('');
});

function addWizardSymptom() {
  const name = document.getElementById('wizard-symptom').value.trim();
  const uuid = symptomMap[name];
  if (!uuid) { toast('علامت را از لیست انتخاب کن', 'error'); return; }
  if (wizardSymptoms.find(s => s.uuid === uuid)) { toast('این علامت قبلاً اضافه شده'); return; }
  wizardSymptoms.push({ uuid, name });
  document.getElementById('wizard-symptom').value = '';
  renderWizardChips();
}

function renderWizardChips() {
  document.getElementById('wizard-chips').innerHTML = wizardSymptoms.map((s, i) => `
    <span class="chip">${s.name} <button onclick="removeWizardSymptom(${i})">×</button></span>
  `).join('');
}

function removeWizardSymptom(i) {
  wizardSymptoms.splice(i, 1);
  renderWizardChips();
}

document.getElementById('wizard-symptom').addEventListener('change', addWizardSymptom);

async function wizardNext() {
  if (wizardSymptoms.length === 0) { toast('حداقل یک علامت اضافه کن', 'error'); return; }
  const resultEl = document.getElementById('wizard-result');
  resultEl.innerHTML = '<div class="skeleton"></div>';

  try {
    const r = await fetch('/api/score/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({symptom_uuids: wizardSymptoms.map(s => s.uuid)})
    });
    const d = await r.json();
    if (d.error) { resultEl.innerHTML = `<p style="color:var(--danger)">${d.error}</p>`; return; }

    resultEl.innerHTML = `
      <table>
        <tr><th>بیماری</th><th>درصد امتیاز</th></tr>
        ${d.candidates.map(c => `
          <tr>
            <td>${c.condition_name}</td>
            <td>${c.percentage.toFixed(1)}%</td>
          </tr>`).join('')}
      </table>
      <p style="font-size:12px; color:var(--text-2); margin-top:8px;">
        درصدها امتیاز heuristic نرمال‌شده هستند، نه احتمال کالیبره‌شده پزشکی.
      </p>`;
  } catch (e) {
    resultEl.innerHTML = `<p style="color:var(--danger)">خطا: ${e.message}</p>`;
  }
}
