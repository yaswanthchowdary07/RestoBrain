// Dashboard charts using Chart.js

async function loadAnalytics() {
  const res = await fetch('/api/analytics');
  return await res.json();
}

function renderDailyPredictions(ctx, data) {
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
      datasets: [{
        label: 'Predictions',
        data: data.daily_predictions,
        borderColor: '#0d6efd',
        backgroundColor: 'rgba(13,110,253,0.1)',
        tension: 0.3,
        fill: true,
      }]
    },
    options: { responsive: true, plugins: { legend: { display: false } } }
  });
}

function renderModelAccuracy(ctx, accuracy) {
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Menu Demand', 'Customer Rating', 'Customer Churn'],
      datasets: [{
        label: 'Accuracy',
        data: [accuracy.menu_demand * 100, accuracy.customer_rating * 100, accuracy.customer_churn * 100],
        backgroundColor: ['#0d6efd', '#fca311', '#dc3545']
      }]
    },
    options: {
      responsive: true,
      scales: { y: { beginAtZero: true, max: 100 } }
    }
  });
}

function renderPredictionDistribution(ctx) {
  new Chart(ctx, {
    type: 'pie',
    data: {
      labels: ['Menu Demand', 'Customer Rating', 'Customer Churn'],
      datasets: [{
        data: [45, 25, 30],
        backgroundColor: ['#0d6efd', '#fca311', '#dc3545']
      }]
    },
    options: { responsive: true }
  });
}

function renderResponseTime(ctx) {
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: Array.from({ length: 12 }, (_, i) => `T${i + 1}`),
      datasets: [{
        label: 'Response Time (s)',
        data: [0.9, 0.8, 0.85, 0.82, 0.75, 0.78, 0.76, 0.74, 0.73, 0.8, 0.78, 0.77],
        borderColor: '#20c997',
        backgroundColor: 'rgba(32,201,151,0.1)',
        tension: 0.3,
        fill: true,
      }]
    },
    options: { responsive: true, plugins: { legend: { display: false } } }
  });
}

window.addEventListener('DOMContentLoaded', async () => {
  const analytics = await loadAnalytics();
  const dailyCtx = document.getElementById('dailyPredictionsChart');
  const accCtx = document.getElementById('modelAccuracyChart');
  const distCtx = document.getElementById('predictionDistributionChart');
  const respCtx = document.getElementById('responseTimeChart');

  if (dailyCtx) renderDailyPredictions(dailyCtx, analytics);
  if (accCtx) renderModelAccuracy(accCtx, analytics.model_accuracy);
  if (distCtx) renderPredictionDistribution(distCtx);
  if (respCtx) renderResponseTime(respCtx);
});