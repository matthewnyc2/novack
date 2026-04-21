export const DEFAULT_FOLLOWED_SYMBOLS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT'];
const STORAGE_KEY = 'novack.followedSymbols';

export function normalizeSymbol(symbol) {
  const raw = String(symbol ?? '').trim().toUpperCase();
  if (!raw) return '';
  return raw.includes(':') ? raw.split(':').pop() : raw;
}

export function normalizeSymbolList(symbols) {
  return Array.from(
    new Set(
      (Array.isArray(symbols) ? symbols : [symbols])
        .map(normalizeSymbol)
        .filter(Boolean),
    ),
  );
}

export function readFollowedSymbols() {
  if (typeof window === 'undefined') return DEFAULT_FOLLOWED_SYMBOLS;

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_FOLLOWED_SYMBOLS;

    const parsed = JSON.parse(raw);
    const normalized = normalizeSymbolList(parsed);
    return normalized.length ? normalized : DEFAULT_FOLLOWED_SYMBOLS;
  } catch {
    return DEFAULT_FOLLOWED_SYMBOLS;
  }
}

export function writeFollowedSymbols(symbols) {
  if (typeof window === 'undefined') return;
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(normalizeSymbolList(symbols)));
}

export function toggleSymbol(symbols, symbol) {
  const normalized = normalizeSymbol(symbol);
  if (!normalized) return normalizeSymbolList(symbols);

  const current = normalizeSymbolList(symbols);
  const next = current.includes(normalized)
    ? current.filter((item) => item !== normalized)
    : [...current, normalized];

  return next.length ? next : DEFAULT_FOLLOWED_SYMBOLS;
}

export function isFollowed(symbols, symbol) {
  const normalized = normalizeSymbol(symbol);
  return normalizeSymbolList(symbols).includes(normalized);
}
