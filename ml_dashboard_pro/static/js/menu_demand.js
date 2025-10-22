// Menu Demand page interactions

function renderDemandChart(ctx, labels, values) {
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Demand Score',
        data: values,
        backgroundColor: '#0d6efd'
      }]
    },
    options: { responsive: true, scales: { y: { beginAtZero: true } } }
  });
}

window.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('menuDemandForm');
  const resultCard = document.getElementById('predictionResults');
  const timestampEl = document.getElementById('resultTimestamp');
  const listEl = document.getElementById('topItemsList');
  const chartCtx = document.getElementById('demandChart');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.checkValidity()) return;

    const formData = new FormData(form);

    const res = await fetch('/predict_menu_demand', {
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

    const entries = Object.entries(data.prediction).sort((a,b) => b[1] - a[1]);
    listEl.innerHTML = '';
    entries.slice(0, 5).forEach(([item, score]) => {
      const li = document.createElement('a');
      li.className = 'list-group-item list-group-item-action d-flex justify-content-between align-items-center';
      li.innerHTML = `<span>${item}</span><span class="badge bg-primary rounded-pill">${score.toFixed(2)}</span>`;
      listEl.appendChild(li);
    });

    const labels = entries.map(([item]) => item);
    const values = entries.map(([,score]) => score);
    renderDemandChart(chartCtx, labels, values);
  });
});