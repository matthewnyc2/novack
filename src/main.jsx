import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import {
  Activity,
  BarChart3,
  Bell,
  BookOpen,
  Bot,
  CandlestickChart,
  Check,
  CircleDollarSign,
  Clock3,
  Crosshair,
  Database,
  GitCompare,
  Layers3,
  LineChart,
  ListChecks,
  Play,
  Plus,
  Search,
  Settings2,
  ShieldCheck,
  SlidersHorizontal,
  Target,
  Zap,
} from 'lucide-react';
import { IndicatorChart } from './components/IndicatorChart.jsx';
import { MarketStats } from './components/MarketStats.jsx';
import { OpportunityPanel } from './components/OpportunityPanel.jsx';
import { PatternStudio } from './components/PatternStudio.jsx';
import {
  CrossPlatformMarketMatch,
  CryptoPredictionMarketBrowser,
  PredictionMarketBrowser,
  PredictionMarketPlanCard,
} from './components/PredictionMarketBrowser.jsx';
import { TradingViewReference } from './components/TradingViewReference.jsx';
import { getCandles, getOpportunities, getPredictionMarkets, getSymbols, getTickers } from './api/marketData.js';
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
const TABS = [
  { id: 'dashboard', label: 'Dashboard', icon: Activity, copy: 'Live command center' },
  { id: 'polymarket', label: 'Polymarket', icon: Layers3, copy: 'Polymarket market view' },
  { id: 'kalshi', label: 'Kalshi', icon: CircleDollarSign, copy: 'Kalshi market view' },
  { id: 'prediction', label: 'Market Search', icon: Search, copy: 'Search all prediction markets' },
  { id: 'sameBet', label: 'Same Bet', icon: GitCompare, copy: 'Polymarket and Kalshi overlap' },
  { id: 'cryptoBets', label: 'Crypto Bets', icon: Zap, copy: 'Prediction markets about crypto' },
  { id: 'markets', label: 'Crypto Markets', icon: CandlestickChart, copy: 'Symbols and raw chart data' },
  { id: 'patterns', label: 'Patterns', icon: Target, copy: 'Pattern creation and matching' },
  { id: 'backtests', label: 'Backtests', icon: LineChart, copy: 'Strategy performance' },
  { id: 'comparison', label: 'Pattern vs Odds', icon: Crosshair, copy: 'Pattern divergence vs odds' },
  { id: 'arbitrage', label: 'Arbitrage', icon: Zap, copy: 'Cross-market mismatch' },
  { id: 'paper', label: 'Paper Trading', icon: Play, copy: 'Read-only simulation ledger' },
  { id: 'sources', label: 'Data Sources', icon: Database, copy: 'Provider health' },
  { id: 'settings', label: 'Settings', icon: Settings2, copy: 'Defaults and controls' },
];

function readPreferences() {
  const fallback = { symbol: 'BTCUSDT', interval: '1h', mode: 'chart', indicators: DEFAULT_INDICATORS };
  if (typeof window === 'undefined') return fallback;
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    return {
      symbol: normalizeSymbol(parsed.symbol || fallback.symbol),
      interval: INTERVALS.includes(parsed.interval) ? parsed.interval : fallback.interval,
      mode: parsed.mode === 'reference' ? 'reference' : 'chart',
      indicators: { ...DEFAULT_INDICATORS, ...(parsed.indicators || {}) },
    };
  } catch {
    return fallback;
  }
}
function writePreferences(preferences) {
  if (typeof window !== 'undefined') window.localStorage.setItem(STORAGE_KEY, JSON.stringify(preferences));
}
function formatNumber(value, maximumFractionDigits = 2, fallback = 'Loading') {
  if (value == null || Number.isNaN(Number(value))) return fallback;
  return new Intl.NumberFormat('en-US', { maximumFractionDigits }).format(Number(value));
}
function formatPercent(value, fallback = 'Loading') {
  if (value == null || Number.isNaN(Number(value))) return fallback;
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
  for (const candidate of [key, ...fallbackKeys]) if (ticker?.[candidate] != null) return ticker[candidate];
  return null;
}
function getTickerLabel(ticker) {
  const price = getTickerValue(ticker, 'last_price', ['lastPrice']);
  return price == null ? 'Loading' : formatNumber(price, Number(price) >= 1000 ? 2 : 6);
}
function getSelectedSummary(candles) {
  if (!candles?.length) return null;
  const first = candles[0];
  const last = candles[candles.length - 1];
  const previous = candles[candles.length - 2] || first;
  return {
    lastPrice: last.close,
    sessionChange: first?.open ? ((last.close - first.open) / first.open) * 100 : 0,
    lastCandleChange: previous?.close ? ((last.close - previous.close) / previous.close) * 100 : 0,
    high: Math.max(...candles.map((item) => item.high)),
    low: Math.min(...candles.map((item) => item.low)),
    volume: last.volume,
  };
}
function SectionTitle({ eyebrow, title, copy, action }) {
  return (
    <div className="sectionTitle">
      <div>
        <p className="eyebrow">{eyebrow}</p>
        <h1>{title}</h1>
        {copy ? <p>{copy}</p> : null}
      </div>
      {action ? <div className="sectionAction">{action}</div> : null}
    </div>
  );
}
function CardHeader({ title, copy, icon: Icon }) {
  return (
    <div className="cardHeader">
      <div>
        <h2>{title}</h2>
        {copy ? <p>{copy}</p> : null}
      </div>
      {Icon ? <Icon size={18} /> : null}
    </div>
  );
}
function MetricCard({ label, value, detail, tone = '' }) {
  return (
    <article className="metricCard">
      <span>{label}</span>
      <strong className={tone}>{value}</strong>
      {detail ? <small>{detail}</small> : null}
    </article>
  );
}
function DataPill({ label, value, tone = '' }) {
  return (
    <span className={`dataPill ${tone}`.trim()}>
      <span>{label}</span>
      <strong>{value}</strong>
    </span>
  );
}
function numberOrZero(value) {
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric : 0;
}
function marketNumber(market, ...keys) {
  for (const key of keys) {
    if (market?.[key] != null) return numberOrZero(market[key]);
  }
  return 0;
}
function summarizePredictionProvider(markets, provider) {
  const providerKey = String(provider).toLowerCase();
  const rows = (markets ?? []).filter((market) => String(market.provider ?? '').toLowerCase() === providerKey);
  const activeRows = rows.filter((market) => market.is_active ?? market.isActive ?? String(market.status ?? '').toLowerCase() === 'active');
  const pricedRows = rows.filter((market) => (
    marketNumber(market, 'yes_bid', 'yesBid') > 0 ||
    marketNumber(market, 'yes_ask', 'yesAsk') > 0 ||
    marketNumber(market, 'midpoint', 'mid') > 0
  ));
  const totalLiquidity = rows.reduce((sum, market) => sum + marketNumber(market, 'liquidity'), 0);
  return {
    rows: rows.length,
    activeRows: activeRows.length,
    pricedRows: pricedRows.length,
    totalLiquidity,
  };
}
function sourceStatus(query, loadedRows = 0) {
  if (query.isError) return { label: 'Error', tone: 'danger' };
  if (query.isLoading) return { label: 'Loading', tone: 'warning' };
  if (!loadedRows) return { label: 'No rows', tone: 'warning' };
  return { label: 'Ready', tone: 'success' };
}
function ProviderSourceCard({ title, copy, icon: Icon, children, warning }) {
  return (
    <div className="card padded sourceCard">
      <div className="sourceCardTop">
        <Icon size={24} />
        <div>
          <h2>{title}</h2>
          <p>{copy}</p>
        </div>
      </div>
      <div className="sourceMetrics">{children}</div>
      {warning ? <div className="sourceWarning">{warning}</div> : null}
    </div>
  );
}
function GuidePanel({ title = 'How to use this section', items = [], assistant = 'AI assistant planned for this tab.' }) {
  return (
    <div className="card padded guidePanel">
      <CardHeader title={title} copy="Short workflow guide." icon={BookOpen} />
      <ol>
        {items.map((item) => <li key={item}>{item}</li>)}
      </ol>
      {assistant ? (
        <div className="assistantNote">
          <Bot size={16} />
          <span>{assistant}</span>
        </div>
      ) : null}
    </div>
  );
}
function IndicatorToggle({ label, checked, onChange, hint }) {
  return (
    <label className="indicatorToggle">
      <span>
        <strong>{label}</strong>
        <small>{hint}</small>
      </span>
      <input type="checkbox" checked={checked} onChange={(event) => onChange(event.target.checked)} />
    </label>
  );
}
function IndicatorControls({ indicators, updateIndicator }) {
  const items = [
    ['bollingerBands', 'Bollinger Bands', '20 period band envelope'],
    ['ema20', 'EMA 20', 'Short trend overlay'],
    ['ema50', 'EMA 50', 'Medium trend overlay'],
    ['ema200', 'EMA 200', 'Long trend overlay'],
    ['sma20', 'SMA 20', 'Short simple average'],
    ['sma50', 'SMA 50', 'Mid simple average'],
    ['sma200', 'SMA 200', 'Long simple average'],
    ['volume', 'Volume', 'Histogram under price'],
    ['rsi', 'RSI', 'Momentum oscillator pane'],
    ['macd', 'MACD', 'Momentum and histogram pane'],
  ];
  return (
    <div className="indicatorControls">
      {items.map(([key, label, hint]) => (
        <IndicatorToggle key={key} label={label} hint={hint} checked={indicators[key]} onChange={(checked) => updateIndicator(key, checked)} />
      ))}
    </div>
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
        <span className="asset"><strong>{formatSymbolName(item, symbol)}</strong><small>{symbol}</small></span>
        <span className="rowMetrics"><strong>{price == null ? 'Loading' : getTickerLabel(ticker)}</strong><span className={Number(change) >= 0 ? 'up' : 'down'}>{change == null ? 'Loading' : formatPercent(change)}</span></span>
      </button>
      <button type="button" className={following ? 'symbolAction active' : 'symbolAction'} onClick={(event) => { event.stopPropagation(); onToggleFollow(symbol); }}>
        {following ? <Check size={14} /> : <Plus size={14} />}
      </button>
    </div>
  );
}
function SymbolSelector({ context }) {
  const { symbolRailProps } = context;
  const { query, setQuery, symbolsQuery, searchResults, followedRows, selectedSymbol, followedSymbols, tickerLookup, changeSymbol, toggleFollow } = symbolRailProps;
  return (
    <aside className="card symbolSelector">
      <CardHeader title="Market selector" copy="Choose the active asset for the entire workstation." icon={Search} />
      <label className="searchBox"><Search size={16} /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search BTC, ETH, SOL..." /></label>
      <div className="selectorBlock"><div className="miniHeader"><span>Followed</span><strong>{followedRows.length}</strong></div><div className="symbolList">{followedRows.map(({ symbol, item, ticker }) => <SymbolRow key={symbol} item={item} ticker={ticker} selected={symbol === selectedSymbol} following={isFollowed(followedSymbols, symbol)} onSelect={changeSymbol} onToggleFollow={toggleFollow} />)}</div></div>
      <div className="selectorBlock"><div className="miniHeader"><span>Search results</span><strong>{searchResults.length}</strong></div>{symbolsQuery.isLoading ? <div className="stateBlock">Loading symbol universe...</div> : null}{symbolsQuery.isError ? <div className="stateBlock error">Unable to load symbols.</div> : null}<div className="symbolList">{searchResults.map((item) => { const symbol = normalizeSymbol(item.symbol); return <SymbolRow key={symbol} item={item} ticker={tickerLookup.get(symbol)} selected={symbol === selectedSymbol} following={isFollowed(followedSymbols, symbol)} onSelect={changeSymbol} onToggleFollow={toggleFollow} />; })}</div></div>
    </aside>
  );
}
function ChartCard({ context, compact = false }) {
  const { candlesQuery, preferences, setPreferences, selectedSymbol, indicatorCount } = context;
  return (
    <section className="card chartCard">
      <div className="chartTopbar">
        <div><strong>{selectedSymbol}</strong><span>{candlesQuery.isLoading ? 'Loading candles' : `${candlesQuery.data?.length ?? 0} candles`} · {indicatorCount} indicators</span></div>
        <div className="segmented"><button type="button" className={preferences.mode === 'chart' ? 'active' : ''} onClick={() => setPreferences((current) => ({ ...current, mode: 'chart' }))}>NOVACK chart</button><button type="button" className={preferences.mode === 'reference' ? 'active' : ''} onClick={() => setPreferences((current) => ({ ...current, mode: 'reference' }))}>TradingView</button></div>
      </div>
      <div className="intervalStrip">{INTERVALS.map((item) => <button key={item} type="button" className={item === preferences.interval ? 'active' : ''} onClick={() => setPreferences((current) => ({ ...current, interval: item }))}>{item}</button>)}</div>
      <div className={compact ? 'chartFrame compactChart' : 'chartFrame'}>
        {preferences.mode === 'chart' ? (
          candlesQuery.isError ? <div className="emptyState"><strong>Unable to load candles</strong><span>Use a different symbol or interval.</span></div>
            : candlesQuery.data?.length ? <IndicatorChart candles={candlesQuery.data} indicators={preferences.indicators} isReferenceVisible={false} symbol={selectedSymbol} interval={preferences.interval} />
              : <div className="emptyState"><strong>No candle data</strong><span>{candlesQuery.isLoading ? 'Loading chart data.' : 'The current selection returned no candles.'}</span></div>
        ) : <TradingViewReference symbol={selectedSymbol} interval={preferences.interval} />}
      </div>
    </section>
  );
}
function DashboardTab({ context }) {
  const { selectedSymbol, selectedSymbolInfo, selectedTicker, summary, opportunitiesQuery, predictionMarketsQuery, preferences, updateIndicator } = context;
  const opportunities = opportunitiesQuery.data ?? [];
  const predictionMarkets = predictionMarketsQuery.data ?? [];
  return (
    <section className="tabPage">
      <SectionTitle eyebrow="Live command center" title={formatSymbolName(selectedSymbolInfo, selectedSymbol)} copy="A chart-first view for live crypto context, active indicators, current opportunities, and quick decision support." action={<button className="primaryAction"><Play size={16} />Run scan</button>} />
      <div className="metricGrid">
        <MetricCard label="Latest close" value={summary ? formatNumber(summary.lastPrice, 6) : 'Loading'} />
        <MetricCard label="Session move" value={summary ? formatPercent(summary.sessionChange) : 'Loading'} tone={summary?.sessionChange >= 0 ? 'up' : 'down'} />
        <MetricCard label="Range" value={summary ? `${formatNumber(summary.low, 6)} - ${formatNumber(summary.high, 6)}` : 'Loading'} />
        <MetricCard label="Prediction markets" value={predictionMarkets.length} detail="loaded rows" />
      </div>
      <div className="dashboardGrid">
        <ChartCard context={context} />
        <aside className="rightStack">
          <div className="card padded"><CardHeader title="Selected market" copy="Live ticker state." icon={Activity} /><MarketStats ticker={selectedTicker} symbol={selectedSymbol} isLoading={context.tickersQuery.isLoading} error={context.tickersQuery.error} /></div>
          <div className="card padded"><CardHeader title="Signal summary" copy="Clean top-level operating signals." icon={Bell} /><div className="statusList"><DataPill label="Pattern engine" value="Ready" /><DataPill label="Prediction rows" value={predictionMarkets.length} /><DataPill label="Crypto matches" value={opportunities.length} /><DataPill label="Arbitrage candidates" value={opportunities.filter((item) => String(item.type || '').toLowerCase().includes('arbitrage')).length} /></div></div>
          <GuidePanel items={['Use Dashboard only for operating state.', 'Go to platform tabs for prediction-market browsing.', 'Go to Patterns when defining or backtesting a named setup.']} assistant="Later, the dashboard AI should summarize current risk, top divergences, and next tabs to inspect." />
          <div className="card padded"><CardHeader title="Quick indicators" copy="Full defaults live in Settings." icon={SlidersHorizontal} /><IndicatorControls indicators={preferences.indicators} updateIndicator={updateIndicator} /></div>
        </aside>
      </div>
    </section>
  );
}
function MarketsTab({ context }) {
  return <section className="tabPage"><SectionTitle eyebrow="Crypto market explorer" title="Crypto Markets" copy="Search symbols, inspect raw chart behavior, and keep crypto chart work separate from prediction-market browsing." /><div className="marketGrid"><SymbolSelector context={context} /><ChartCard context={context} /></div><GuidePanel items={['Search or follow a crypto symbol.', 'Choose the interval that matches your pattern horizon.', 'Use TradingView mode only as reference; NOVACK chart state drives pattern work.']} assistant="Later, the market AI should summarize price action, indicator state, and likely prediction-market links." /></section>;
}
function PatternsTab({ context }) {
  return <section className="tabPage"><SectionTitle eyebrow="Rule builder" title="Patterns" copy="Create a pattern, attach meaning, find historical matches, and run the first-pass backtest without dashboard clutter." /><div className="workspaceGrid"><div className="card padded featureCard"><PatternStudio symbol={context.selectedSymbol} interval={context.preferences.interval} /></div><aside className="rightStack"><div className="card padded"><CardHeader title="Pattern workflow" copy="Current implementation status." icon={ListChecks} /><div className="checkList"><span>1. Define ordered events</span><span>2. Save and name pattern</span><span>3. Find historical matches</span><span>4. Run backtest</span></div></div><GuidePanel items={['Each event is one condition in the sequence.', 'Offset controls how many candles back that event must occur from the trigger.', 'Save the pattern before running matches or backtests.']} assistant="Later, the pattern AI should translate plain-English strategies into ordered indicator rules for review before saving." /><div className="card padded"><CardHeader title="Next expansion" copy="Planned UI depth." icon={Target} /><p className="muted">Add richer indicator pickers, historical result tables, AI assistance, and isolated match detail pages.</p></div></aside></div></section>;
}
function BacktestsTab({ context }) {
  return <section className="tabPage"><SectionTitle eyebrow="Performance lab" title="Backtests" copy="This section should become the home for saved backtest runs, equity curves, trade tables, and strategy comparisons." /><div className="analysisGrid"><div className="card placeholder"><LineChart size={36} /><h2>Backtest results will render here</h2><p>Run a pattern backtest from the Patterns tab. The saved-runs table and equity curve are the next UI layer.</p></div><div className="rightStack"><div className="card padded"><CardHeader title="Current assumptions" icon={Settings2} /><div className="statusList"><DataPill label="Symbol" value={context.selectedSymbol} /><DataPill label="Interval" value={context.preferences.interval} /><DataPill label="Output" value="PnL + percent" /><DataPill label="Mode" value="Pattern-triggered" /></div></div><GuidePanel items={['Create or load a pattern in Patterns.', 'Run its backtest there first.', 'Use this tab later to compare saved runs and trade history.']} assistant="Later, the backtest AI should explain edge quality, weak assumptions, and where the test may be misleading." /></div></div></section>;
}
function PolymarketTab() {
  return (
    <PredictionMarketBrowser
      title="Polymarket"
      copy="Browse Polymarket-style cards with clear Yes/No odds, volume, liquidity, close time, and a selected market detail panel."
      fixedProvider="polymarket"
      initialQuery=""
    />
  );
}
function KalshiTab() {
  return (
    <PredictionMarketBrowser
      title="Kalshi"
      copy="Isolate Kalshi markets so its pricing, liquidity, and active state can be reviewed without Polymarket rows mixed in."
      fixedProvider="kalshi"
      initialQuery=""
    />
  );
}
function PredictionMarketsTab() {
  return (
    <PredictionMarketBrowser
      title="Market Search"
      copy="Search across Polymarket and Kalshi for a specific bet, event, threshold, team, or crypto market."
      fixedProvider="all"
      initialQuery=""
    />
  );
}
function SameBetTab() {
  return <CrossPlatformMarketMatch initialQuery="bitcoin" />;
}
function CryptoBetsTab() {
  return <CryptoPredictionMarketBrowser />;
}
function ComparisonTab({ context }) {
  return <section className="tabPage"><SectionTitle eyebrow="Pattern divergence" title="Pattern vs Odds" copy="Compare saved crypto patterns against prediction-market pricing and highlight when the two views diverge." /><div className="comparisonGrid"><ChartCard context={context} compact /><div className="rightStack"><div className="card padded"><CardHeader title="Divergence model" copy="Scoring surface for pattern and prediction-market alignment." icon={GitCompare} /><div className="scoreBlock"><strong>Pending</strong><span>Next layer: select a saved pattern, align its match window with a crypto prediction market, and score agreement or divergence.</span></div><div className="statusList"><DataPill label="Crypto source" value="Binance" /><DataPill label="Prediction sources" value="Polymarket + Kalshi" /><DataPill label="Pattern source" value="Saved patterns" /><DataPill label="Status" value="Not scored" /></div></div><GuidePanel items={['Choose a saved crypto pattern.', 'Choose a related prediction-market bet.', 'Review whether pattern direction and market odds agree or diverge.']} assistant="Later, this tab AI should explain why the pattern and odds disagree and what data is missing." /></div></div><PredictionMarketPlanCard /></section>;
}
function ArbitrageTab({ context }) {
  const rows = context.opportunitiesQuery.data ?? [];
  const arbitrageRows = rows.filter((item) => String(item.type || '').toLowerCase().includes('arbitrage'));
  return <section className="tabPage"><SectionTitle eyebrow="Mismatch monitor" title="Arbitrage" copy="Separate cross-market mismatch candidates from general prediction-market browsing." /><div className="metricGrid"><MetricCard label="Arbitrage candidates" value={arbitrageRows.length} /><MetricCard label="All opportunities" value={rows.length} /><MetricCard label="Cost model" value="Fees + slippage" /><MetricCard label="Execution" value="Read-only" /></div><div className="card tableCard"><OpportunityPanel opportunities={arbitrageRows} isLoading={context.opportunitiesQuery.isLoading} error={context.opportunitiesQuery.error} /></div><GuidePanel items={['Treat candidates as research leads, not executable trades.', 'Check liquidity, spread, close time, and provider rules before trusting the edge.', 'Keep this tab separate from general market-interest scoring.']} assistant="Later, arbitrage AI should flag rule mismatch, settlement risk, liquidity risk, and whether a candidate needs manual review." /></section>;
}
function PaperTradingTab({ context }) {
  return <section className="tabPage"><SectionTitle eyebrow="Read-only simulation" title="Paper Trading" copy="NOVACK should remain read-only for real markets while allowing simulated positions against crypto patterns and prediction-market odds." /><div className="analysisGrid"><div className="card placeholder"><Play size={36} /><h2>Paper ledger is planned</h2><p>This should store simulated entries, exits, thesis, linked pattern, linked market, and result without connecting to real trade execution.</p></div><div className="rightStack"><div className="card padded"><CardHeader title="Simulation defaults" icon={CircleDollarSign} /><div className="statusList"><DataPill label="Selected symbol" value={context.selectedSymbol} /><DataPill label="Real trading" value="Disabled" /><DataPill label="Order routing" value="Not connected" /><DataPill label="Mode" value="Paper only" /></div></div><GuidePanel items={['Use this only for simulated thesis tracking.', 'Link each paper trade to a pattern and prediction market.', 'Review outcome later without touching real accounts.']} assistant="Later, paper-trading AI should critique the thesis and summarize what would have changed the decision." /></div></div></section>;
}
function SourcesTab({ context }) {
  const predictionMarkets = context.predictionMarketsQuery.data ?? [];
  const polymarket = summarizePredictionProvider(predictionMarkets, 'polymarket');
  const kalshi = summarizePredictionProvider(predictionMarkets, 'kalshi');
  const polymarketStatus = sourceStatus(context.predictionMarketsQuery, polymarket.rows);
  const kalshiStatus = sourceStatus(context.predictionMarketsQuery, kalshi.rows);
  const candleStatus = sourceStatus(context.candlesQuery, context.candlesQuery.data?.length ?? 0);
  const tickerStatus = sourceStatus(context.tickersQuery, context.tickersQuery.data?.length ?? 0);
  return (
    <section className="tabPage">
      <SectionTitle eyebrow="Data trust" title="Data Sources" copy="Provider status, route-level data counts, and missing freshness signals belong here instead of being buried inside market tabs." />
      <div className="sourceGrid">
        <ProviderSourceCard title="Binance" copy="Primary source for crypto candles and tickers." icon={Database}>
          <DataPill label="Candles" value={candleStatus.label} tone={candleStatus.tone} />
          <DataPill label="Loaded candles" value={formatNumber(context.candlesQuery.data?.length ?? 0, 0)} />
          <DataPill label="Tickers" value={tickerStatus.label} tone={tickerStatus.tone} />
          <DataPill label="Loaded tickers" value={formatNumber(context.tickersQuery.data?.length ?? 0, 0)} />
        </ProviderSourceCard>
        <ProviderSourceCard
          title="Polymarket"
          copy="Prediction-market provider for event cards, odds, liquidity, and market URLs."
          icon={Layers3}
          warning={polymarket.rows && !polymarket.activeRows ? 'Rows loaded, but none are marked active in the current response.' : ''}
        >
          <DataPill label="Status" value={polymarketStatus.label} tone={polymarketStatus.tone} />
          <DataPill label="Rows" value={formatNumber(polymarket.rows, 0)} />
          <DataPill label="Active rows" value={formatNumber(polymarket.activeRows, 0)} />
          <DataPill label="Priced odds" value={formatNumber(polymarket.pricedRows, 0)} />
          <DataPill label="Liquidity" value={`$${formatNumber(polymarket.totalLiquidity, 0)}`} />
          <DataPill label="Freshness" value="Not tracked yet" tone="warning" />
        </ProviderSourceCard>
        <ProviderSourceCard
          title="Kalshi"
          copy="Prediction-market provider isolated from Polymarket so sparse or inactive rows are visible."
          icon={Layers3}
          warning={kalshi.rows && !kalshi.activeRows ? 'Rows loaded, but current Kalshi rows are inactive or settlement-like records.' : ''}
        >
          <DataPill label="Status" value={kalshiStatus.label} tone={kalshiStatus.tone} />
          <DataPill label="Rows" value={formatNumber(kalshi.rows, 0)} />
          <DataPill label="Active rows" value={formatNumber(kalshi.activeRows, 0)} />
          <DataPill label="Priced odds" value={formatNumber(kalshi.pricedRows, 0)} />
          <DataPill label="Liquidity" value={`$${formatNumber(kalshi.totalLiquidity, 0)}`} />
          <DataPill label="Freshness" value="Not tracked yet" tone="warning" />
        </ProviderSourceCard>
        <ProviderSourceCard title="FreeCryptoAPI" copy="Planned secondary crypto source for cross-checking ticker and candle availability." icon={Database} warning="Not connected. Keep it backend-owned so API keys never move into frontend code.">
          <DataPill label="Status" value="Not connected" tone="warning" />
          <DataPill label="Data type" value="Crypto prices" />
          <DataPill label="Purpose" value="Provider comparison" />
          <DataPill label="Freshness" value="Not tracked yet" tone="warning" />
        </ProviderSourceCard>
        <ProviderSourceCard title="Unified Prediction API" copy="Placeholder for normalized market matching and odds history across providers." icon={Layers3} warning="Candidates to evaluate later: PAPI, PredictorSDK, Tess Radar, and Propheseer.">
          <DataPill label="Status" value="Not connected" tone="warning" />
          <DataPill label="Potential providers" value="PAPI + peers" />
          <DataPill label="Purpose" value="Same-event matching" />
          <DataPill label="Freshness" value="Not tracked yet" tone="warning" />
        </ProviderSourceCard>
        <ProviderSourceCard title="Historical Odds Store" copy="Planned storage layer for prediction-market backtests and pattern-vs-odds replay." icon={Database} warning="Needed before historical prediction-market backtesting is trustworthy.">
          <DataPill label="Status" value="Not connected" tone="warning" />
          <DataPill label="Storage" value="Planned" />
          <DataPill label="Backtest support" value="Pending" />
          <DataPill label="Freshness" value="Not tracked yet" tone="warning" />
        </ProviderSourceCard>
      </div>
      <GuidePanel items={['Check row counts first when a platform tab looks empty.', 'Rows can be loaded but still inactive, unpriced, or low-liquidity.', 'Historical odds storage is required before prediction-market backtests are meaningful.']} assistant="Later, source-health AI should explain provider errors and whether a blank tab means no data, an inactive feed, or a broken source." />
    </section>
  );
}
function SettingsTab({ context }) {
  return <section className="tabPage"><SectionTitle eyebrow="Configuration" title="Settings" copy="Keep global defaults here instead of burying them in trading screens." /><div className="settingsGrid"><div className="card padded"><CardHeader title="Chart defaults" icon={Settings2} /><div className="statusList"><DataPill label="Symbol" value={context.selectedSymbol} /><DataPill label="Interval" value={context.preferences.interval} /><DataPill label="Chart mode" value={context.preferences.mode} /><DataPill label="Active indicators" value={context.indicatorCount} /></div></div><div className="card padded"><CardHeader title="Indicator controls" icon={SlidersHorizontal} /><IndicatorControls indicators={context.preferences.indicators} updateIndicator={context.updateIndicator} /></div></div><GuidePanel items={['Set chart defaults here, not inside research tabs.', 'Keep provider/API settings backend-owned so secrets never enter frontend code.', 'Future AI settings should connect through a backend job runner.']} assistant="Later, settings AI should help configure safe defaults without exposing keys or enabling real trade execution." /></section>;
}
function App() {
  const { followedSymbols, toggleFollow } = useFollowedSymbols();
  const [activeTab, setActiveTab] = useState('dashboard');
  const [preferences, setPreferences] = useState(() => readPreferences());
  const [query, setQuery] = useState('');
  useEffect(() => writePreferences(preferences), [preferences]);
  const selectedSymbol = normalizeSymbol(preferences.symbol);
  const tickerSymbols = useMemo(() => Array.from(new Set([...followedSymbols, selectedSymbol].map(normalizeSymbol).filter(Boolean))), [followedSymbols, selectedSymbol]);
  const symbolsQuery = useQuery({ queryKey: ['symbols'], queryFn: getSymbols });
  const tickersQuery = useQuery({ queryKey: ['tickers', tickerSymbols], queryFn: () => getTickers(tickerSymbols), enabled: tickerSymbols.length > 0, refetchInterval: 15000 });
  const candlesQuery = useQuery({ queryKey: ['candles', selectedSymbol, preferences.interval], queryFn: () => getCandles({ symbol: selectedSymbol, interval: preferences.interval, limit: 320 }), enabled: Boolean(selectedSymbol), refetchInterval: 20000 });
  const predictionMarketsQuery = useQuery({ queryKey: ['predictionMarkets'], queryFn: () => getPredictionMarkets({ providers: ['polymarket', 'kalshi'] }), refetchInterval: 30000 });
  const opportunitiesQuery = useQuery({ queryKey: ['opportunities', tickerSymbols], queryFn: () => getOpportunities({ symbols: tickerSymbols, providers: ['polymarket', 'kalshi'] }), enabled: tickerSymbols.length > 0, refetchInterval: 30000 });
  const symbolLookup = useMemo(() => new Map((symbolsQuery.data ?? []).map((item) => [normalizeSymbol(item.symbol), item])), [symbolsQuery.data]);
  const tickerLookup = useMemo(() => new Map((tickersQuery.data ?? []).map((item) => [normalizeSymbol(item.symbol), item])), [tickersQuery.data]);
  const selectedSymbolInfo = symbolLookup.get(selectedSymbol) ?? { symbol: selectedSymbol };
  const selectedTicker = tickerLookup.get(selectedSymbol);
  const summary = getSelectedSummary(candlesQuery.data);
  const indicatorCount = Object.values(preferences.indicators).filter(Boolean).length;
  const searchResults = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) return [];
    return (symbolsQuery.data ?? []).filter((item) => [item.symbol, item.display_name ?? item.displayName ?? '', item.base_asset ?? item.baseAsset ?? '', item.quote_asset ?? item.quoteAsset ?? '', item.provider ?? ''].join(' ').toLowerCase().includes(normalized)).slice(0, 14);
  }, [query, symbolsQuery.data]);
  const followedRows = useMemo(() => followedSymbols.map((symbol) => { const normalized = normalizeSymbol(symbol); return { symbol: normalized, item: symbolLookup.get(normalized) ?? { symbol: normalized }, ticker: tickerLookup.get(normalized) }; }), [followedSymbols, symbolLookup, tickerLookup]);
  const updateIndicator = (key, value) => setPreferences((current) => ({ ...current, indicators: { ...current.indicators, [key]: value } }));
  const changeSymbol = (symbol) => setPreferences((current) => ({ ...current, symbol: normalizeSymbol(symbol) }));
  const context = { selectedSymbol, selectedSymbolInfo, selectedTicker, summary, preferences, setPreferences, indicatorCount, updateIndicator, symbolsQuery, tickersQuery, candlesQuery, predictionMarketsQuery, opportunitiesQuery, symbolRailProps: { query, setQuery, symbolsQuery, searchResults, followedRows, selectedSymbol, followedSymbols, tickerLookup, changeSymbol, toggleFollow } };
  const tabMap = {
    dashboard: DashboardTab,
    polymarket: PolymarketTab,
    kalshi: KalshiTab,
    prediction: PredictionMarketsTab,
    sameBet: SameBetTab,
    cryptoBets: CryptoBetsTab,
    markets: MarketsTab,
    patterns: PatternsTab,
    backtests: BacktestsTab,
    comparison: ComparisonTab,
    arbitrage: ArbitrageTab,
    paper: PaperTradingTab,
    sources: SourcesTab,
    settings: SettingsTab,
  };
  const ActivePage = tabMap[activeTab] ?? DashboardTab;
  return (
    <main className="appShell">
      <header className="appHeader">
        <div className="brandBlock"><div className="brandMark"><CandlestickChart size={22} /></div><div><strong>NOVACK</strong><span>Crypto + prediction market workstation</span></div></div>
        <nav className="topTabs" aria-label="Dashboard sections">{TABS.map((tab) => { const Icon = tab.icon; return <button key={tab.id} type="button" className={activeTab === tab.id ? 'active' : ''} onClick={() => setActiveTab(tab.id)} aria-label={tab.label} title={tab.copy}><Icon size={16} /><span>{tab.label}</span></button>; })}</nav>
        <div className="headerStatus"><ShieldCheck size={16} /><span>{selectedSymbol}</span><strong>{preferences.interval}</strong></div>
      </header>
      <section className="appContent"><ActivePage context={context} /></section>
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
