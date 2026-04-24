import { API_BASE_URL } from './marketData.js';

function buildUrl(path, params = {}) {
  const url = new URL(path, API_BASE_URL);
  Object.entries(params).forEach(([key, value]) => {
    if (value == null || value === '') return;
    url.searchParams.set(key, String(value));
  });
  return url;
}

async function requestJson(path, options = {}) {
  const response = await fetch(buildUrl(path, options.params), {
    method: options.method || 'GET',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });

  const payload = response.headers.get('content-type')?.includes('application/json')
    ? await response.json()
    : await response.text();
  if (!response.ok) {
    const message = payload?.detail || payload?.error || String(payload || response.statusText);
    throw new Error(message);
  }
  return payload;
}

export function getPatterns() {
  return requestJson('/api/v1/patterns');
}

export function createPattern(body) {
  return requestJson('/api/v1/patterns', { method: 'POST', body });
}

export function getPatternMatches({ patternId, symbol, interval }) {
  return requestJson(`/api/v1/patterns/${patternId}/matches`, {
    params: { symbol, interval },
  });
}

export function runPatternBacktest({ patternId, symbol, interval }) {
  return requestJson(`/api/v1/patterns/${patternId}/backtest`, {
    method: 'POST',
    body: { pattern_id: patternId, symbol, interval },
  });
}
