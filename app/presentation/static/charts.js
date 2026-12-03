// SmartStudy диаграммалары (Chart.js 4). Деректер Flask-тан келеді (/analytics, /dashboard).
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = '#334155';
Chart.defaults.font.family = "'Segoe UI', Tahoma, sans-serif";

const COLORS = {
  completed: '#22c55e',
  pending: '#f59e0b',
  accent: '#38bdf8',
  low: '#64748b',
  medium: '#38bdf8',
  high: '#ef4444',
};

function statusChart(canvasId, data) {
  return new Chart(document.getElementById(canvasId), {
    type: 'doughnut',
    data: {
      labels: ['Орындалуда (Pending)', 'Аяқталды (Completed)'],
      datasets: [{
        data: [data.by_status.Pending, data.by_status.Completed],
        backgroundColor: [COLORS.pending, COLORS.completed],
        borderWidth: 0,
      }],
    },
    options: { plugins: { legend: { position: 'bottom' } }, cutout: '62%' },
  });
}

function subjectChart(canvasId, data) {
  return new Chart(document.getElementById(canvasId), {
    type: 'bar',
    data: {
      labels: data.by_subject.map(r => r.subject),
      datasets: [
        { label: 'Аяқталды', data: data.by_subject.map(r => r.completed), backgroundColor: COLORS.completed },
        { label: 'Орындалуда', data: data.by_subject.map(r => r.pending), backgroundColor: COLORS.pending },
      ],
    },
    options: {
      indexAxis: 'y',
      scales: {
        x: { stacked: true, beginAtZero: true, ticks: { precision: 0 } },
        y: { stacked: true },
      },
      plugins: { legend: { position: 'bottom' } },
    },
  });
}

function priorityChart(canvasId, data) {
  return new Chart(document.getElementById(canvasId), {
    type: 'bar',
    data: {
      labels: ['Low', 'Medium', 'High'],
      datasets: [{
        label: 'Тапсырма саны',
        data: [data.by_priority.Low, data.by_priority.Medium, data.by_priority.High],
        backgroundColor: [COLORS.low, COLORS.medium, COLORS.high],
      }],
    },
    options: {
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
      plugins: { legend: { display: false } },
    },
  });
}

function timelineChart(canvasId, data) {
  return new Chart(document.getElementById(canvasId), {
    type: 'line',
    data: {
      labels: data.timeline.map(r => r.date),
      datasets: [{
        label: 'Мерзімі осы күнге келетін тапсырмалар',
        data: data.timeline.map(r => r.count),
        borderColor: COLORS.accent,
        backgroundColor: 'rgba(56,189,248,0.15)',
        fill: true,
        tension: 0.3,
      }],
    },
    options: {
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
      plugins: { legend: { display: false } },
    },
  });
}
