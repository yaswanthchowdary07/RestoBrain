// Customer Rating page interactions

function renderStars(container, rating) {
  container.innerHTML = '';
  for (let i = 1; i <= 5; i++) {
    const star = document.createElement('i');
    star.className = 'fa-star fas' + (i <= rating ? '' : ' text-muted');
    container.appendChild(star);
    if (i < 5) container.appendChild(document.createTextNode(' '));
  }
}

function renderRatingDistribution(ctx, rating) {
  const data = Array(5).fill(0).map((_, i) => (i + 1 === rating ? 60 : 10));
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['1', '2', '3', '4', '5'],
      datasets: [{
        label: 'Likelihood',
        data,
        backgroundColor: '#fca311'
      }]
    },
    options: { responsive: true, scales: { y: { beginAtZero: true, max: 100 } } }
  });
}

window.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('customerRatingForm');
  const resultCard = document.getElementById('predictionResults');
  const timestampEl = document.getElementById('resultTimestamp');
  const starContainer = document.getElementById('starRating');
  const ratingValueEl = document.getElementById('ratingValue');
  const chartCtx = document.getElementById('ratingDistributionChart');
  const recBox = document.getElementById('ratingRecommendations');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.checkValidity()) return;

    const formData = new FormData(form);

    const res = await fetch('/predict_customer_rating', {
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
    const rating = Number(data.prediction);

    renderStars(starContainer, rating);
    ratingValueEl.textContent = rating;
    renderRatingDistribution(chartCtx, rating);

    // Recommendations based on rating
    recBox.innerHTML = '';
    const ul = document.createElement('ul');
    ul.className = 'list-group';
    const recs = rating >= 4
      ? ['Offer loyalty rewards', 'Promote referral program', 'Ask for a review']
      : rating === 3
      ? ['Follow-up with satisfaction survey', 'Offer small coupon', 'Improve delivery speed']
      : ['Reach out to address issues', 'Offer significant discount', 'Improve service quality'];
    recs.forEach((r) => {
      const li = document.createElement('li');
      li.className = 'list-group-item';
      li.textContent = r;
      ul.appendChild(li);
    });
    recBox.appendChild(ul);
  });
});