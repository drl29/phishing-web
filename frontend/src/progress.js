const KEY = 'phishing-app.progress.v1';

const EMPTY = {
  version: 1,
  answered: [],
  correct_by_signal: {},
  last_visit: null, // not used yet
  achievements: [], // not used yet
};

export function loadProgress() {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY));
    if (saved && saved.version === 1) {
      return { ...EMPTY, ...saved };
    }
  } catch {
  }
  return { ...EMPTY };
}

export function saveProgress(progress) {
  try {
    localStorage.setItem(KEY, JSON.stringify(progress));
  } catch {
  }
}

export function recordAnswer(progress, emailId, wasCorrect, signalIds) {
  const next = {
    ...progress,
    answered: progress.answered.includes(emailId) ? progress.answered : [...progress.answered, emailId],
    correct_by_signal: { ...progress.correct_by_signal },
    last_visit: new Date().toISOString().slice(0, 10),
  };
  if (wasCorrect) {
    for (const id of signalIds) {
      next.correct_by_signal[id] = (next.correct_by_signal[id] ?? 0) + 1;
    }
  }
  saveProgress(next);
  return next;
}

export function startNewRound(progress) {
  const next = { ...progress, answered: [] };
  saveProgress(next);
  return next;
}
