const form = document.getElementById('fitnessForm');
if (form) {
  const submit = form.querySelector('button[type="submit"]');
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const data = Object.fromEntries(new FormData(form).entries());
    ['age','height_cm','weight_kg','duration','frequency','sleep_hours','experience_months'].forEach(k => data[k] = Number(data[k]));
    submit.disabled = true;
    submit.querySelector('span').textContent = 'Creating your personalized session…';
    try {
      const response = await fetch('/api/generate', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Unable to generate a plan.');
      sessionStorage.setItem('fitnessLatestResult', JSON.stringify(result));
      window.location.href = '/workout';
    } catch (error) { alert(error.message); }
    finally { submit.disabled = false; submit.querySelector('span').textContent = 'Generate my workout'; }
  });
}

function displayWorkout() {
  const resultBox = document.getElementById('results');
  if (!resultBox) return;
  const saved = sessionStorage.getItem('fitnessLatestResult');
  if (!saved) return;
  try {
    const result = JSON.parse(saved);
    document.getElementById('emptyWorkout')?.classList.add('hidden');
    resultBox.classList.remove('hidden');
    document.getElementById('bmiValue').textContent = result.bmi;
    document.getElementById('bmiNote').textContent = result.bmi_note || 'Screening measure only';
    document.getElementById('categoryValue').textContent = result.predictions.workout_category;
    document.getElementById('intensityValue').textContent = result.predictions.intensity;
    document.getElementById('planText').textContent = result.plan;
    document.getElementById('aiBadge').textContent = result.ai_used ? 'GENERATED WITH AI API' : 'LOCAL DEMO PLAN';
  } catch { sessionStorage.removeItem('fitnessLatestResult'); }
}

document.getElementById('completeBtn')?.addEventListener('click', async () => {
  await fetch('/api/complete', {method:'POST'});
  const msg = document.getElementById('completionMessage');
  msg.textContent = '✓ Session marked complete for this visit. Great work showing up!';
});

async function loadHistory() {
  const list = document.getElementById('historyList');
  if (!list) return;
  try {
    const response = await fetch('/api/history');
    const items = await response.json();
    const count = document.getElementById('planCount');
    if (count) count.textContent = items.length;
    if (items[0]) {
      document.getElementById('lastGoal').textContent = items[0].goal;
      document.getElementById('lastCategory').textContent = items[0].category;
    }
    if (!items.length) { list.innerHTML = '<div class="empty-history">No plans yet. Build your first workout to see it here.</div>'; return; }
    list.innerHTML = items.map(item => `<article class="history-item"><div class="history-icon">✦</div><div class="history-main"><strong>${escapeHtml(item.goal)} · ${escapeHtml(item.category)}</strong><small>${escapeHtml(item.created_at)} · ${item.duration} minutes · ${escapeHtml(item.intensity)} intensity</small></div><span class="history-tag">SAVED PLAN</span></article>`).join('');
  } catch { list.innerHTML = '<div class="empty-history">Could not load history right now.</div>'; }
}
function escapeHtml(value) { return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[c])); }
document.getElementById('refreshHistory')?.addEventListener('click', loadHistory);
displayWorkout();
loadHistory();
