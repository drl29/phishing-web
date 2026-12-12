const API_URL = import.meta.env.VITE_API_URL ?? '';

export const MAX_LENGTH = 10000;

const TIMEOUT_MS = 45000;

export function wakeUpApi() {
  fetch(`${API_URL}/api/health`).catch(() => {});
}

export async function analyzeEmail(text) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(`${API_URL}/api/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
      signal: controller.signal,
    });
    if (!response.ok) {
      throw new Error(`The API answered ${response.status}`);
    }
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}
