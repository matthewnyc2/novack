const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000';
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL).replace(/\/$/, '');

function toArray(value) {
  if (Array.isArray(value)) return value;
  if (value == null) return [];
  return [value];
}

function unwrapCollection(payload) {
  if (Array.isArray(payload)) return payload;
  if (payload && Array.isArray(payload.data)) return payload.data;
  if (payload && Array.isArray(payload.items)) return payload.items;
  if (payload && Array.isArray(payload.markets)) return payload.markets;
  if (payload && Array.isArray(payload.opportunities)) return payload.opportunities;
  return [];
}

function normalizeStringList(value) {
  return toArray(value)
    .flatMap((item) => String(item ?? '').split(','))
    .map((item) => item.trim().toUpperCase())
    .filter(Boolean);
}

function toUtcTimestamp(value) {
  if (value == null) return null;
  const numeric = Number(value);
  if (Number.isFinite(numeric)) {
    return numeric > 1e12 ? Math.floor(numeric / 1000) : Math.floor(numeric);
  }

  const parsed = new Date(value).getTime();
  return Number.isFinite(parsed) ? Math.floor(parsed / 1000) : null;
}

function normalizeCandle(item) {
  if (Array.isArray(item)) {
    const [openTime, open, high, low, close, volume, closeTime] = item;
    const time = toUtcTimestamp(openTime);
    if (time == null) return null;

    return {
      time,
      open: Number(open),
      high: Number(high),
      low: Number(low),
      close: Number(close),
      volume: Number(volume ?? 0),
      closeTime: toUtcTimestamp(closeTime) ?? time,
    };
  }

  const time = toUtcTimestamp(item.open_time ?? item.openTime ?? item.time ?? item.timestamp ?? item.t);
  if (time == null) return null;

  return {
    time,
    open: Number(item.open),
    high: Number(item.high),
    low: Number(item.low),
    close: Number(item.close),
    volume: Number(item.volume ?? item.quote_volume ?? item.volume_24h ?? 0),
    closeTime: toUtcTimestamp(item.close_time ?? item.closeTime ?? item.end_time) ?? time,
  };
}

function buildUrl(path, params = {}) {
  const url = new URL(path, API_BASE_URL);

  Object.entries(params).forEach(([key, value]) => {
    if (value == null || value === '') return;
    if (Array.isArray(value)) {
      const normalized = value
        .map((item) => String(item ?? '').trim())
        .filter(Boolean)
        .join(',');
      if (normalized) url.searchParams.set(key, normalized);
      return;
    }
    url.searchParams.set(key, String(value));
  });

  return url;
}

async function requestJson(path, { params, signal } = {}) {
  const response = await fetch(buildUrl(path, params), {
    signal,
    headers: {
      Accept: 'application/json',
    },
  });

  const contentType = response.headers.get('content-type') || '';
  const payload = contentType.includes('application/json')
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message =
      (payload && typeof payload === 'object' && (payload.detail || payload.error)) ||
      (typeof payload === 'string' && payload) ||
      `${response.status} ${response.statusText}`;
    const error = new Error(message);
    error.status = response.status;
    error.payload = payload;
    throw error;
  }

  return payload;
}

export function getSymbols(options = {}) {
  return requestJson('/api/v1/symbols', options).then(unwrapCollection);
}

export async function getTickers(symbols, options = {}) {
  const normalizedSymbols = normalizeStringList(symbols);
  if (!normalizedSymbols.length) return [];

  const payload = await requestJson('/api/v1/tickers', {
    ...options,
    params: {
      ...(options.params || {}),
      symbols: normalizedSymbols,
    },
  });

  return unwrapCollection(payload);
}

export async function getCandles(params = {}, options = {}) {
  const payload = await requestJson('/api/v1/candles', {
    ...options,
    params,
  });

  return unwrapCollection(payload)
    .map(normalizeCandle)
    .filter(Boolean)
    .sort((left, right) => left.time - right.time);
}

export async function getPredictionMarkets(params = {}, options = {}) {
  const payload = await requestJson('/api/v1/prediction-markets', {
    ...options,
    params: {
      ...params,
      providers: params.providers ? normalizeStringList(params.providers) : undefined,
    },
  });

  return unwrapCollection(payload);
}

export async function getOpportunities(params = {}, options = {}) {
  const payload = await requestJson('/api/v1/opportunities', {
    ...options,
    params: {
      ...params,
      symbols: params.symbols ? normalizeStringList(params.symbols) : undefined,
      providers: params.providers ? normalizeStringList(params.providers) : undefined,
    },
  });

  return unwrapCollection(payload);
}

export { API_BASE_URL };
