import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import {
  Activity,
  Bell,
  CandlestickChart,
  ChevronDown,
  Clock3,
  Crosshair,
  LayoutDashboard,
  LoaderCircle,
  Play,
  Check,
  Plus,
  Search,
  Settings2,
  ShieldCheck,
  Zap,
} from 'lucide-react';
import { IndicatorChart } from './components/IndicatorChart.jsx';
import { MarketStats } from './components/MarketStats.jsx';
import { OpportunityPanel } from './components/OpportunityPanel.jsx';
import { PatternStudio } from './components/PatternStudio.jsx';
import { TradingViewReference } from './components/TradingViewReference.jsx';
import { getCandles, getOpportunities, getSymbols, getTickers } from './api/marketData.js';
import { useFollowedSymbols } from './hooks/useFollowedSymbols.js';
import { isFollowed, normalizeSymbol } from './state/watchlist.js';
import './styles.css';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 15000,
    },
  },
});

const STORAGE_KEY = 'novack.chart.preferences';

const INTERVALS = ['1m', '5m', '15m', '1h', '4h', '1d', '1w'];

const DEFAULT_INDICATORS = {
  bollingerBands: true,
  ema20: true,
  ema50: false,
  ema200: true,
  sma20: false,
  sma50: false,
  sma200: false,
  volume: true,
  rsi: true,
  macd: true,
};

function readPreferences() {
  if (typeof window === 'undefined') {
    return {
      symbol: 'BTCUSDT',
      interval: '1h',
      mode: 'chart',
      indicators: DEFAULT_INDICATORS,
    };
  }

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      return {
        symbol: 'BTCUSDT',
        interval: '1h',
        mode: 'chart',
        indicators: DEFAULT_INDICATORS,
      };
    }

    const parsed = JSON.parse(raw);
    return {
      symbol: normalizeSymbol(parsed.symbol || 'BTCUSDT'),
      interval: INTERVALS.includes(parsed.interval) ? parsed.interval : '1h',
      mode: parsed.mode === 'reference' ? 'reference' : 'chart',
      indicators: { ...DEFAULT_INDICATORS, ...(parsed.indicators || {}) },
    };
  } catch {
    return {
      symbol: 'BTCUSDT',
      interval: '1h',
      mode: 'chart',
      indicators: DEFAULT_INDICATORS,
    };
  }
}

function writePreferences(preferences) {
  if (typeof window === 'undefined') return;
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(preferences));
}

function formatNumber(value, maximumFractionDigits = 2) {
  if (value == null || Number.isNaN(Number(value))) return 'Loading';
  return new Intl.NumberFormat('en-US', { maximumFractionDigits }).format(Number(value));
}

function formatPercent(value) {
  if (value == null || Number.isNaN(Number(value))) return 'Loading';
  return `${new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 }).format(Number(value))}%`;
}

function formatSymbolName(item, fallbackSymbol) {
  if (!item) return fallbackSymbol;

  const displayName = item.display_name ?? item.displayName;
  if (displayName) return displayName;

  const baseAsset = item.base_asset ?? item.baseAsset;
  const quoteAsset = item.quote_asset ?? item.quoteAsset;
  if (baseAsset && quoteAsset) return `${baseAsset} / ${quoteAsset}`;

  return item.symbol ?? fallbackSymbol;
}

function getTickerValue(ticker, key, fallbackKeys = []) {
  for (const candidate of [key, ...fallbackKeys]) {
    if (ticker?.[candidate] != null) return ticker[candidate];
  }
  return null;
}

function getTickerLabel(ticker) {
  const price = getTickerValue(ticker, 'last_price', ['lastPrice']);
  if (price == null) return 'Loading';
  return formatNumber(price, Number(price) >= 1000 ? 2 : 6);
}

function getSelectedSummary(candles) {
  if (!candles?.length) return null;
  const first = candles[0];
  const last = candles[candles.length - 1];
  const previous = candles[candles.length - 2] || first;
  const change = previous?.close ? ((last.close - previous.close) / previous.close) * 100 : 0;
  const sessionChange = first?.open ? ((last.close - first.open) / first.open) * 100 : 0;

  return {
    lastPrice: last.close,
    change,
    sessionChange,
    high: Math.max(...candles.map((item) => item.high)),
    low: Math.min(...candles.map((item) => item.low)),
    volume: last.volume,
  };
}

function IndicatorToggle({ label, checked, onChange, hint }) {
  return (
    <label className="indicatorToggle">
      <span className="indicatorToggleCopy">
        <strong>{label}</strong>
        <small>{hint}</small>
      </span>
      <input type="checkbox" checked={checked} onChange={(event) => onChange(event.target.checked)} />
    </label>
  );
}

function SymbolRow({ item, ticker, selected, following, onSelect, onToggleFollow }) {
  const symbol = normalizeSymbol(item.symbol);
  const price = getTickerValue(ticker, 'last_price', ['lastPrice']);
  const change = getTickerValue(ticker, 'price_change_percent_24h', ['change24h']);

  return (
    <div className={selected ? 'symbolRow active' : 'symbolRow'}>
      <button type="button" className="symbolRowSelect" onClick={() => onSelect(symbol)}>
        <span className="ticker">{(item.base_asset ?? item.baseAsset ?? symbol).slice(0, 4)}</span>
        <span className="asset">
          <strong>{formatSymbolName(item, symbol)}</strong>
          <small>{symbol}</small>
        </span>
        <span className="rowMetrics">
          <strong>{price == null ? 'Loading' : getTickerLabel(ticker)}</strong>
          <span className={Number(change) >= 0 ? 'up' : 'down'}>
            {change == null ? 'Loading' : formatPercent(change)}
          </span>
        </span>
      </button>
      <button
        type="button"
        className={following ? 'symbolAction active' : 'symbolAction'}
        onClick={(event) => {
          event.stopPropagation();
          onToggleFollow(symbol);
        }}
        aria-label={following ? `Unfollow ${symbol}` : `Follow ${symbol}`}
      >
        {following ? <Check size={14} /> : <Plus size={14} />}
      </button>
    </div>
  );
}

function App() {
  const { followedSymbols, toggleFollow } = useFollowedSymbols();
  const [preferences, setPreferences] = useState(() => readPreferences());
  const [query, setQuery] = useState('');

  useEffect(() => {
    writePreferences(preferences);
  }, [preferences]);

  const selectedSymbol = normalizeSymbol(preferences.symbol);
  const tickerSymbols = useMemo(() => {
    return Array.from(new Set([...followedSymbols, selectedSymbol].map(normalizeSymbol).filter(Boolean)));
  }, [followedSymbols, selectedSymbol]);

  const symbolsQuery = useQuery({
    queryKey: ['symbols'],
    queryFn: getSymbols,
  });

  const tickersQuery = useQuery({
    queryKey: ['tickers', tickerSymbols],
    queryFn: () => getTickers(tickerSymbols),
    enabled: tickerSymbols.length > 0,
    refetchInterval: 15000,
  });

  const candlesQuery = useQuery({
    queryKey: ['candles', selectedSymbol, preferences.interval],
    queryFn: () => getCandles({ symbol: selectedSymbol, interval: preferences.interval, limit: 320 }),
    enabled: Boolean(selectedSymbol),
    refetchInterval: 20000,
  });

  const opportunitiesQuery = useQuery({
    queryKey: ['opportunities', tickerSymbols],
    queryFn: () => getOpportunities({ symbols: tickerSymbols, providers: ['polymarket', 'kalshi'] }),
    enabled: tickerSymbols.length > 0,
    refetchInterval: 30000,
  });

  const symbolLookup = useMemo(() => {
    return new Map((symbolsQuery.data ?? []).map((item) => [normalizeSymbol(item.symbol), item]));
  }, [symbolsQuery.data]);

  const tickerLookup = useMemo(() => {
    return new Map((tickersQuery.data ?? []).map((item) => [normalizeSymbol(item.symbol), item]));
  }, [tickersQuery.data]);

  const selectedSymbolInfo = symbolLookup.get(selectedSymbol) ?? { symbol: selectedSymbol };
  const selectedTicker = tickerLookup.get(selectedSymbol);
  const summary = getSelectedSummary(candlesQuery.data);
  const indicatorCount = Object.values(preferences.indicators).filter(Boolean).length;

  const searchResults = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) return [];

    return (symbolsQuery.data ?? [])
      .filter((item) => {
        const haystack = [
          item.symbol,
          item.display_name ?? item.displayName ?? '',
          item.base_asset ?? item.baseAsset ?? '',
          item.quote_asset ?? item.quoteAsset ?? '',
          item.provider ?? '',
        ]
          .join(' ')
          .toLowerCase();
        return haystack.includes(normalized);
      })
      .slice(0, 12);
  }, [query, symbolsQuery.data]);

  const followedRows = useMemo(() => {
    return followedSymbols.map((symbol) => {
      const normalized = normalizeSymbol(symbol);
      return {
        symbol: normalized,
        item: symbolLookup.get(normalized) ?? { symbol: normalized },
        ticker: tickerLookup.get(normalized),
      };
    });
  }, [followedSymbols, symbolLookup, tickerLookup]);

  const updateIndicator = (key, value) => {
    setPreferences((current) => ({
      ...current,
      indicators: {
        ...current.indicators,
        [key]: value,
      },
    }));
  };

  const changeSymbol = (symbol) => {
    setPreferences((current) => ({
      ...current,
      symbol: normalizeSymbol(symbol),
    }));
  };

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brandMark">
            <CandlestickChart size={22} />
          </div>
          <div>
            <strong>NOVACK</strong>
            <span>Pattern Analyzer</span>
          </div>
        </div>

        <label className="search">
          <Search size={16} />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search symbols"
            aria-label="Search symbols"
          />
        </label>

        <section className="sidebarSection">
          <div className="sectionHeader">
            <h2>Followed</h2>
            <span>{followedSymbols.length}</span>
          </div>

          {tickersQuery.isLoading ? <div className="stateBlock">Loading watchlist data...</div> : null}
          {tickersQuery.isError ? <div className="stateBlock error">Unable to load watchlist prices.</div> : null}

          <nav className="watchlist" aria-label="Followed symbols">
            {followedRows.map(({ symbol, item, ticker }) => (
              <SymbolRow
                key={symbol}
                item={item}
                ticker={ticker}
                selected={symbol === selectedSymbol}
                following={isFollowed(followedSymbols, symbol)}
                onSelect={changeSymbol}
                onToggleFollow={toggleFollow}
              />
            ))}
          </nav>
        </section>

        <section className="sidebarSection">
          <div className="sectionHeader">
            <h2>Search results</h2>
            {symbolsQuery.isFetching ? <LoaderCircle size={14} className="spinner" /> : null}
          </div>

          {symbolsQuery.isLoading ? <div className="stateBlock">Loading symbol universe...</div> : null}
          {symbolsQuery.isError ? <div className="stateBlock error">Unable to load symbols.</div> : null}
          {!symbolsQuery.isLoading && !symbolsQuery.isError && query.trim() && searchResults.length === 0 ? (
            <div className="stateBlock">No matching symbols.</div>
          ) : null}

          <nav className="symbolResults" aria-label="Symbol search results">
            {searchResults.map((item) => {
              const symbol = normalizeSymbol(item.symbol);
              return (
                <SymbolRow
                  key={symbol}
                  item={item}
                  ticker={tickerLookup.get(symbol)}
                  selected={symbol === selectedSymbol}
                  following={isFollowed(followedSymbols, symbol)}
                  onSelect={changeSymbol}
                  onToggleFollow={toggleFollow}
                />
              );
            })}
          </nav>
        </section>

        <div className="agentStatus">
          <div>
            <ShieldCheck size={16} /> Symbols: {symbolsQuery.isError ? 'Error' : symbolsQuery.isLoading ? 'Loading' : 'Ready'}
          </div>
          <div>
            <Bell size={16} /> Tickers: {tickersQuery.isError ? 'Error' : tickersQuery.isLoading ? 'Loading' : 'Ready'}
          </div>
          <div>
            <LayoutDashboard size={16} /> {indicatorCount} indicators active
          </div>
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Custom chart and indicator surface</p>
            <h1>{formatSymbolName(selectedSymbolInfo, selectedSymbol)}</h1>
          </div>
          <div className="actions">
            <button type="button" className="iconButton" aria-label="Chart settings">
              <Settings2 size={18} />
            </button>
            <button type="button" className="primaryAction">
              <Play size={16} /> Run scan
            </button>
          </div>
        </header>

        <section className="chartArea">
          <div className="chartToolbar">
            <div className="symbolSelect">
              <Crosshair size={17} />
              {selectedSymbol}
              <ChevronDown size={16} />
            </div>

            <div className="toolbarMeta">
              <span>{candlesQuery.isLoading ? 'Loading candles' : `${candlesQuery.data?.length ?? 0} candles`}</span>
              <span>{indicatorCount} active</span>
            </div>

            <div className="chartMode">
              <button
                type="button"
                className={preferences.mode === 'chart' ? 'active' : ''}
                onClick={() => setPreferences((current) => ({ ...current, mode: 'chart' }))}
              >
                Chart
              </button>
              <button
                type="button"
                className={preferences.mode === 'reference' ? 'active' : ''}
                onClick={() => setPreferences((current) => ({ ...current, mode: 'reference' }))}
              >
                Reference
              </button>
            </div>
          </div>

          <div className="intervalStrip" aria-label="Chart interval selector">
            {INTERVALS.map((item) => (
              <button
                key={item}
                type="button"
                className={item === preferences.interval ? 'active' : ''}
                onClick={() => setPreferences((current) => ({ ...current, interval: item }))}
              >
                {item}
              </button>
            ))}
          </div>

          <div className="chartFrame">
            {preferences.mode === 'chart' ? (
              candlesQuery.isError ? (
                <div className="emptyState">
                  <strong>Unable to load candles</strong>
                  <span>Use a different symbol or interval.</span>
                </div>
              ) : candlesQuery.data && candlesQuery.data.length > 0 ? (
                <IndicatorChart
                  candles={candlesQuery.data}
                  indicators={preferences.indicators}
                  isReferenceVisible={false}
                  symbol={selectedSymbol}
                  interval={preferences.interval}
                />
              ) : (
                <div className="emptyState">
                  <strong>No candle data</strong>
                  <span>{candlesQuery.isLoading ? 'Loading chart data.' : 'The current selection returned an empty candle set.'}</span>
                </div>
              )
            ) : (
              <TradingViewReference symbol={selectedSymbol} interval={preferences.interval} />
            )}
          </div>

          <div className="chartSummary">
            <div>
              <span>Selected</span>
              <strong>{selectedSymbol}</strong>
            </div>
            <div>
              <span>Latest close</span>
              <strong>{summary ? formatNumber(summary.lastPrice, 6) : 'Loading'}</strong>
            </div>
            <div>
              <span>Range</span>
              <strong>
                {summary ? `${formatNumber(summary.low, 6)} - ${formatNumber(summary.high, 6)}` : 'Loading'}
              </strong>
            </div>
            <div>
              <span>Volume</span>
              <strong>{summary ? formatNumber(summary.volume, 0) : 'Loading'}</strong>
            </div>
          </div>
        </section>
      </section>

      <aside className="inspector">
        <section className="panel">
          <div className="panelHeader">
            <div>
              <h2>Selected market</h2>
              <p>Live ticker data for the active symbol.</p>
            </div>
            <Activity size={18} />
          </div>
          <MarketStats
            ticker={selectedTicker}
            symbol={selectedSymbol}
            isLoading={tickersQuery.isLoading}
            error={tickersQuery.error}
          />
        </section>

        <section className="panel">
          <div className="panelHeader">
            <h2>Opportunity board</h2>
            <Zap size={18} />
          </div>
          <OpportunityPanel
            opportunities={opportunitiesQuery.data ?? []}
            isLoading={opportunitiesQuery.isLoading}
            error={opportunitiesQuery.error}
          />
        </section>

        <section className="panel">
          <PatternStudio symbol={selectedSymbol} interval={preferences.interval} />
        </section>

        <section className="panel">
          <div className="panelHeader">
            <h2>Indicator Controls</h2>
            <Zap size={18} />
          </div>
          <div className="indicatorControls">
            <IndicatorToggle
              label="Bollinger Bands"
              hint="20 period band envelope"
              checked={preferences.indicators.bollingerBands}
              onChange={(checked) => updateIndicator('bollingerBands', checked)}
            />
            <IndicatorToggle
              label="EMA 20"
              hint="Short trend overlay"
              checked={preferences.indicators.ema20}
              onChange={(checked) => updateIndicator('ema20', checked)}
            />
            <IndicatorToggle
              label="EMA 50"
              hint="Medium trend overlay"
              checked={preferences.indicators.ema50}
              onChange={(checked) => updateIndicator('ema50', checked)}
            />
            <IndicatorToggle
              label="EMA 200"
              hint="Long trend overlay"
              checked={preferences.indicators.ema200}
              onChange={(checked) => updateIndicator('ema200', checked)}
            />
            <IndicatorToggle
              label="SMA 20"
              hint="Short simple moving average"
              checked={preferences.indicators.sma20}
              onChange={(checked) => updateIndicator('sma20', checked)}
            />
            <IndicatorToggle
              label="SMA 50"
              hint="Mid simple moving average"
              checked={preferences.indicators.sma50}
              onChange={(checked) => updateIndicator('sma50', checked)}
            />
            <IndicatorToggle
              label="SMA 200"
              hint="Long simple moving average"
              checked={preferences.indicators.sma200}
              onChange={(checked) => updateIndicator('sma200', checked)}
            />
            <IndicatorToggle
              label="Volume"
              hint="Histogram under price"
              checked={preferences.indicators.volume}
              onChange={(checked) => updateIndicator('volume', checked)}
            />
            <IndicatorToggle
              label="RSI"
              hint="Momentum oscillator pane"
              checked={preferences.indicators.rsi}
              onChange={(checked) => updateIndicator('rsi', checked)}
            />
            <IndicatorToggle
              label="MACD"
              hint="Momentum and histogram pane"
              checked={preferences.indicators.macd}
              onChange={(checked) => updateIndicator('macd', checked)}
            />
          </div>
        </section>

        <section className="panel">
          <div className="panelHeader">
            <h2>Data status</h2>
            <Clock3 size={18} />
          </div>
          <ol className="queue">
            <li><Clock3 size={15} /> Candles: {candlesQuery.isError ? 'Error' : candlesQuery.isLoading ? 'Loading' : 'Ready'}</li>
            <li><Bell size={15} /> Opportunities: {opportunitiesQuery.isError ? 'Error' : opportunitiesQuery.isLoading ? 'Loading' : 'Ready'}</li>
            <li><ShieldCheck size={15} /> Followed symbols: {followedSymbols.length}</li>
          </ol>
        </section>
      </aside>
    </main>
  );
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </React.StrictMode>,
);
