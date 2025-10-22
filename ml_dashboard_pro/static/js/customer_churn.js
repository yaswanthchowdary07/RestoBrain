// Customer Churn page interactions

function renderChurnChart(ctx, probability) {
  const base = [0.2, 0.25, 0.3, 0.35, probability, probability * 0.9, probability * 0.95];
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: Array.from({ length: base.length }, (_, i) => `T${i + 1}`),
      datasets: [{
        label: 'Churn Probability',
        data: base.map(v => Math.round(v * 100)),
        borderColor: '#dc3545',
        backgroundColor: 'rgba(220,53,69,0.1)',
        tension: 0.3,
        fill: true,
      }]
    },
    options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, max: 100 } } }
  });
}

window.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('customerChurnForm');
  const resultCard = document.getElementById('predictionResults');
  const timestampEl = document.getElementById('resultTimestamp');
  const progressEl = document.getElementById('churnProgress');
  const statusEl = document.getElementById('churnStatus');
  const recEl = document.getElementById('churnRecommendations');
  const chartCtx = document.getElementById('churnChart');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.checkValidity()) return;

    const formData = new FormData(form);

    const res = await fetch('/predict_customer_churn', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();
    if (data.error) {
      alert(data.error);
      return;
    }

    timestampEl.textContent = `Prediction made on: ${data.timestamp}`;
    resultCard.classList.remove('d-none');

    const pct = Math.round(data.probability * 100);
    progressEl.style.width = pct + '%';
    progressEl.textContent = pct + '%';
    statusEl.textContent = data.churn_status;

    recEl.innerHTML = '';
    const li = document.createElement('li');
    li.className = 'list-group-item';
    li.textContent = data.recommendation;
    recEl.appendChild(li);

    renderChurnChart(chartCtx, data.probability);
  });
});