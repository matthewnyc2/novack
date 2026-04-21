import { useEffect, useState } from 'react';
import {
  DEFAULT_FOLLOWED_SYMBOLS,
  normalizeSymbol,
  normalizeSymbolList,
  readFollowedSymbols,
  toggleSymbol,
  writeFollowedSymbols,
} from '../state/watchlist';

export function useFollowedSymbols() {
  const [followedSymbols, setFollowedSymbols] = useState(() => readFollowedSymbols());

  useEffect(() => {
    writeFollowedSymbols(followedSymbols);
  }, [followedSymbols]);

  const follow = (symbol) => {
    const normalized = normalizeSymbol(symbol);
    if (!normalized) return;
    setFollowedSymbols((current) => normalizeSymbolList([...current, normalized]));
  };

  const unfollow = (symbol) => {
    const normalized = normalizeSymbol(symbol);
    if (!normalized) return;
    setFollowedSymbols((current) => {
      const next = normalizeSymbolList(current.filter((item) => item !== normalized));
      return next.length ? next : DEFAULT_FOLLOWED_SYMBOLS;
    });
  };

  const toggleFollow = (symbol) => {
    setFollowedSymbols((current) => toggleSymbol(current, symbol));
  };

  return {
    followedSymbols,
    setFollowedSymbols,
    follow,
    unfollow,
    toggleFollow,
  };
}
