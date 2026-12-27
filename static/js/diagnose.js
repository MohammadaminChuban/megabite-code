let currentCategory = null;
let chosen = [];
let allCategories = [];

function toast(msg, type='') {
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  el.textContent = msg;
  document.getElementById('toast-root').appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

function goStep(n) {
  document.querySelectorAll('.step').forEach(el => {
    el.classList.toggle('active', Number(el.dataset.step) === n);
  });
  document.getElementById('step1').style.display = n === 1 ? '' : 'none';
  document.getElementById('step2').style.display = n === 2 ? '' : 'none';
  document.getElementById('step3').style.display = n === 3 ? '' : 'none';
}

async function loadCategories() {
  const r = await fetch('/api/categories/');
  const d = await r.json();
  allCategories = d.categories;
  renderCategories(allCategories);
}

function renderCategories(list) {
  document.getElementById('cat-grid').innerHTML = list.map(c => `
    <button class="cat-card" onclick="pickCategory('${c.name.replace(/'/g, "\\'")}')">
      <b>${c.name}</b>
      <span>${c.count} علامت</span>
    </button>
  `).join('');
}

document.getElementById('cat-search').addEventListener('input', e => {
  const q = e.target.value.trim().toLowerCase();
  const filtered = q
    ? allCategories.filter(c => c.name.toLowerCase().includes(q))
    : allCategories;
  renderCategories(filtered);
});

async function pickCategory(name) {
  currentCategory = name;
  document.getElementById('cat-title').textContent = name;
  const r = await fetch(`/api/category-symptoms/?name=${encodeURIComponent(name)}`);
  const d = await r.json();
  renderSymptoms(d.symptoms);
  goStep(2);
}

function renderSymptoms(list) {
  document.getElementById('sym-grid').innerHTML = list.map(s => `
    <label class="sym-item">
      <input type="checkbox" value="${s.uuid}" data-name="${s.name}" data-fa="${s.persian_name}" onchange="toggleSymptom(this)">
      <span>${s.persian_name}</span>
    </label>
  `).join('');
}

document.getElementById('sym-search').addEventListener('input', async e => {
  const q = e.target.value.trim();
  if (!q) {
    const r = await fetch(`/api/category-symptoms/?name=${encodeURIComponent(currentCategory)}`);
    const d = await r.json();
    renderSymptoms(d.symptoms);
    return;
  }
  const r = await fetch(`/api/symptoms/?q=${encodeURIComponent(q)}`);
  const d = await r.json();
  renderSymptoms(d.results);
});

function toggleSymptom(cb) {
  const uuid = cb.value;
  const name = cb.dataset.fa;
  if (cb.checked) {
    if (!chosen.find(s => s.uuid === uuid)) chosen.push({uuid, name});
  } else {
    chosen = chosen.filter(s => s.uuid !== uuid);
  }
  renderChosen();
}

function renderChosen() {
  document.getElementById('chosen-chips').innerHTML = chosen.map((s, i) =>
    `<span class="chip">${s.name} <button onclick="removeChosen(${i})">×</button></span>`
  ).join('');
}

function removeChosen(i) {
  chosen.splice(i, 1);
  renderChosen();
}

async function compute() {
  if (chosen.length === 0) { toast('حداقل یک علامت انتخاب کن', 'error'); return; }
  const out = document.getElementById('result');
  out.innerHTML = '<div class="skeleton"></div>';
  goStep(3);

  const r = await fetch('/api/score/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({symptom_uuids: chosen.map(s => s.uuid)})
  });
  const d = await r.json();
  if (d.error) { out.innerHTML = `<p style="color:var(--danger)">خطا: ${d.error}</p>`; return; }

  out.innerHTML = d.candidates.map(c => `
    <div class="cand">
      <div class="cand-head">
        <b>${c.condition_name}</b>
        <span class="badge">${c.percentage.toFixed(1)}%</span>
      </div>
      <details>
        <summary>چرا این نتیجه؟</summary>
        <p style="font-size:13px; color:var(--text-2);">
          بر اساس علائم انتخابی تو:
          ${c.matched_symptoms.map(m => `${m.symptom_persian} (${m.likelihood})`).join('، ')}
        </p>
      </details>
    </div>
  `).join('');
}

loadCategories();