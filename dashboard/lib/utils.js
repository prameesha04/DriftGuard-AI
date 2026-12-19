export function formatDate(value) {
  if (!value) {
    return 'N/A';
  }

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return 'N/A';
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short'
  }).format(date);
}

export function formatDriftScore(value) {
  if (value === null || value === undefined || value === '') {
    return 'N/A';
  }

  const score = Number(value);
  return Number.isFinite(score) ? score.toFixed(4) : 'N/A';
}

export function formatPercent(value) {
  if (value === null || value === undefined || value === '') {
    return 'N/A';
  }

  const accuracy = Number(value);
  if (!Number.isFinite(accuracy)) {
    return 'N/A';
  }

  const percentage = accuracy > 1 ? accuracy : accuracy * 100;
  return `${percentage.toFixed(1)}%`;
}

export function getAccuracyColor(value) {
  if (value === null || value === undefined || value === '') {
    return 'text-[#a1a1aa]';
  }

  const accuracy = Number(value);
  if (!Number.isFinite(accuracy)) {
    return 'text-[#a1a1aa]';
  }

  const percentage = accuracy > 1 ? accuracy : accuracy * 100;
  if (percentage >= 90) {
    return 'text-[#3fb950]';
  }
  if (percentage >= 75) {
    return 'text-[#d29922]';
  }
  return 'text-[#f85149]';
}

export function getStatusColor(status) {
  const colors = {
    healthy: 'text-[#3fb950] bg-[#238636]/10 border-[#238636]/30',
    completed: 'text-[#3fb950] bg-[#238636]/10 border-[#238636]/30',
    degraded: 'text-[#d29922] bg-[#d29922]/10 border-[#d29922]/30',
    retraining: 'text-[#58a6ff] bg-[#1f6feb]/10 border-[#1f6feb]/30',
    running: 'text-[#58a6ff] bg-[#1f6feb]/10 border-[#1f6feb]/30',
    candidate: 'text-[#a371f7] bg-[#a371f7]/10 border-[#a371f7]/30',
    failed: 'text-[#f85149] bg-[#f85149]/10 border-[#f85149]/30',
    archived: 'text-[#a1a1aa] bg-[#a1a1aa]/10 border-[#a1a1aa]/30'
  };

  return colors[String(status || '').toLowerCase()]
    || 'text-[#a1a1aa] bg-[#a1a1aa]/10 border-[#a1a1aa]/30';
}
