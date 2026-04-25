import { useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Activity,
  BookOpen,
  Clock3,
  ExternalLink,
  Grid3X3,
  GitCompare,
  List,
  Search,
  SlidersHorizontal,
  Target,
} from 'lucide-react';
import { getPredictionMarkets } from '../api/marketData.js';

const PROVIDERS = ['all', 'polymarket', 'kalshi'];

const BROWSE_MODES = [
  { id: 'all', label: 'All' },
  { id: 'crypto', label: 'Crypto' },
  { id: 'active', label: 'Active' },
  { id: 'liquid', label: 'Liquid' },
  { id: 'ending', label: 'Ending Soon' },
];

const SORT_OPTIONS = [
  { id: 'volume', label: 'Popular' },
  { id: 'liquidity', label: 'Liquid' },
  { id: 'closeTime', label: 'Ending Soon' },
  { id: 'midpoint', label: 'Highest Odds' },
];

const CRYPTO_SEARCHES = [
  { symbol: 'BTCUSDT', label: 'BTC', query: 'bitcoin' },
  { symbol: 'ETHUSDT', label: 'ETH', query: 'ethereum' },
  { symbol: 'SOLUSDT', label: 'SOL', query: 'solana' },
  { symbol: 'XRPUSDT', label: 'XRP', query: 'xrp' },
  { symbol: 'DOGEUSDT', label: 'DOGE', query: 'dogecoin' },
  { symbol: 'BNBUSDT', label: 'BNB', query: 'bnb' },
  { symbol: 'AVAXUSDT', label: 'AVAX', query: 'avalanche' },
];

const CRYPTO_KEYWORDS = [
  'bitcoin',
  'btc',
  'ethereum',
  'ether',
  'eth',
  'solana',
  'sol',
  'xrp',
  'doge',
  'dogecoin',
  'bnb',
  'avalanche',
  'avax',
  'crypto',
  'token',
];

function toNumber(value) {
  if (value == null || value === '') return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function formatPercent(value) {
  const parsed = toNumber(value);
  if (parsed == null) return 'n/a';
  const normalized = Math.abs(parsed) <= 1 ? parsed * 100 : parsed;
  return `${normalized.toFixed(normalized >= 10 ? 0 : 1)}%`;
}

function formatCurrency(value) {
  const parsed = toNumber(value);
  if (parsed == null) return 'n/a';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    notation: parsed >= 1000000 ? 'compact' : 'standard',
    maximumFractionDigits: parsed >= 1000 ? 0 : 2,
  }).format(parsed);
}

function formatClose(value) {
  if (!value) return 'n/a';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return 'n/a';
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  }).format(date);
}

function capitalize(value) {
  if (!value) return 'n/a';
  return String(value).replace(/^[a-z]/, (character) => character.toUpperCase());
}

function normalizeText(value) {
  return String(value ?? '')
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function normalizeMarket(item) {
  if (!item) return null;
  const provider = String(item.provider ?? item.market_provider ?? '').toLowerCase() || 'unknown';
  const title = item.title ?? item.market_title ?? item.marketTitle ?? item.name ?? 'Untitled market';
  const yesBid = toNumber(item.yesBid ?? item.yes_bid ?? item.bid ?? item.yesBidPrice);
  const yesAsk = toNumber(item.yesAsk ?? item.yes_ask ?? item.ask ?? item.yesAskPrice);
  const midpoint = toNumber(item.midpoint ?? item.mid_point ?? item.mid);
  const liquidity = toNumber(item.liquidity);
  const volume = toNumber(item.volume ?? item.volume_24h ?? item.quote_volume);
  const closeTime = item.closeTime ?? item.close_time ?? item.endsAt ?? item.end_time ?? item.closesAt;
  const relatedSymbols = (item.relatedSymbols ?? item.related_symbols ?? []).map((symbol) => String(symbol).toUpperCase());
  const status = item.isActive ?? item.is_active ?? true;
  const url = item.url ?? item.market_url ?? item.marketUrl ?? item.external_url ?? '';
  const id = item.id ?? item.market_id ?? item.marketId ?? `${provider}-${title}`;
  const spread = yesBid == null || yesAsk == null ? null : Math.max(0, yesAsk - yesBid);

  return {
    ...item,
    id,
    provider,
    title,
    yesBid,
    yesAsk,
    midpoint,
    noMidpoint: midpoint == null ? null : Math.max(0, 1 - midpoint),
    liquidity,
    volume,
    closeTime,
    relatedSymbols,
    isActive: Boolean(status),
    url,
    spread,
    normalizedTitle: normalizeText(title),
  };
}

function isCryptoMarket(market) {
  if (!market) return false;
  if (market.relatedSymbols?.length) return true;
  return CRYPTO_KEYWORDS.some((keyword) => market.normalizedTitle.includes(keyword));
}

function filterByBrowseMode(market, mode) {
  if (mode === 'all') return true;
  if (mode === 'crypto') return isCryptoMarket(market);
  if (mode === 'active') return market.isActive;
  if (mode === 'liquid') return (market.liquidity ?? 0) >= 10000 || (market.volume ?? 0) >= 10000;
  if (mode === 'ending') {
    const closeTime = new Date(market.closeTime).getTime();
    if (!Number.isFinite(closeTime)) return false;
    const hours = (closeTime - Date.now()) / 36e5;
    return hours >= 0 && hours <= 72;
  }
  return true;
}

function compareMarkets(left, right, sortMode) {
  if (sortMode === 'closeTime') {
    const leftTime = new Date(left.closeTime).getTime();
    const rightTime = new Date(right.closeTime).getTime();
    if (!Number.isFinite(leftTime)) return 1;
    if (!Number.isFinite(rightTime)) return -1;
    return leftTime - rightTime;
  }
  const leftValue = left[sortMode] ?? 0;
  const rightValue = right[sortMode] ?? 0;
  return rightValue - leftValue;
}

function marketMatchesQuery(market, query) {
  const normalized = normalizeText(query);
  if (!normalized) return true;
  const haystack = normalizeText([
    market.title,
    market.provider,
    market.relatedSymbols?.join(' '),
    market.closeTime,
    market.market_id,
  ].join(' '));
  return normalized.split(' ').every((token) => haystack.includes(token));
}

function OddsBar({ value }) {
  const parsed = toNumber(value);
  const pct = parsed == null ? 0 : Math.max(0, Math.min(100, parsed <= 1 ? parsed * 100 : parsed));
  return (
    <div className="oddsBar" aria-hidden="true">
      <span style={{ width: `${pct}%` }} />
    </div>
  );
}

function MarketOddsCard({ market, selected, onSelect }) {
  return (
    <button type="button" className={selected ? 'marketOddsCard selected' : 'marketOddsCard'} onClick={() => onSelect(market.id)}>
      <span className={`providerBadge ${market.provider}`}>{capitalize(market.provider)}</span>
      <strong>{market.title}</strong>
      <div className="oddsHero">
        <span>
          <small>Yes</small>
          <b>{formatPercent(market.midpoint ?? market.yesAsk ?? market.yesBid)}</b>
        </span>
        <span>
          <small>No</small>
          <b>{formatPercent(market.noMidpoint)}</b>
        </span>
      </div>
      <OddsBar value={market.midpoint ?? market.yesAsk ?? market.yesBid} />
      <div className="marketOddsMeta">
        <span>Bid {formatPercent(market.yesBid)}</span>
        <span>Ask {formatPercent(market.yesAsk)}</span>
        <span>{formatCurrency(market.volume)} vol</span>
      </div>
    </button>
  );
}

function MarketDetail({ market }) {
  if (!market) {
    return (
      <aside className="marketDetailPanel">
        <div className="emptyState">
          <strong>No market selected</strong>
          <span>Search or select a row to inspect odds.</span>
        </div>
      </aside>
    );
  }

  return (
    <aside className="marketDetailPanel">
      <div className="panelHeader">
        <div>
          <span className={`providerBadge ${market.provider}`}>{capitalize(market.provider)}</span>
          <h2>{market.title}</h2>
        </div>
        {market.url ? (
          <a className="iconLink" href={market.url} target="_blank" rel="noreferrer" aria-label="Open external market">
            <ExternalLink size={16} />
          </a>
        ) : null}
      </div>

      <div className="detailOdds">
        <div>
          <span>Yes midpoint</span>
          <strong>{formatPercent(market.midpoint)}</strong>
        </div>
        <div>
          <span>No midpoint</span>
          <strong>{formatPercent(market.noMidpoint)}</strong>
        </div>
      </div>

      <div className="detailList">
        <span><small>Yes bid</small><strong>{formatPercent(market.yesBid)}</strong></span>
        <span><small>Yes ask</small><strong>{formatPercent(market.yesAsk)}</strong></span>
        <span><small>Spread</small><strong>{formatPercent(market.spread)}</strong></span>
        <span><small>Volume</small><strong>{formatCurrency(market.volume)}</strong></span>
        <span><small>Liquidity</small><strong>{formatCurrency(market.liquidity)}</strong></span>
        <span><small>Close time</small><strong>{formatClose(market.closeTime)}</strong></span>
        <span><small>Status</small><strong>{market.isActive ? 'Active' : 'Inactive'}</strong></span>
        <span><small>Symbols</small><strong>{market.relatedSymbols?.length ? market.relatedSymbols.join(', ') : 'Not tagged'}</strong></span>
      </div>

      <div className="analysisNote">
        <Target size={16} />
        <span>Read-only analysis. No trade execution is connected.</span>
      </div>
    </aside>
  );
}

function MarketTable({ markets, selectedId, onSelect }) {
  return (
    <div className="opportunityTableWrap">
      <table className="opportunityTable marketBrowserTable">
        <thead>
          <tr>
            <th scope="col">Provider</th>
            <th scope="col">Market</th>
            <th scope="col">Yes</th>
            <th scope="col">No</th>
            <th scope="col">Bid/Ask</th>
            <th scope="col">Volume</th>
            <th scope="col">Liquidity</th>
            <th scope="col">Close</th>
          </tr>
        </thead>
        <tbody>
          {markets.map((market) => (
            <tr key={market.id} className={market.id === selectedId ? 'selectedRow' : ''} onClick={() => onSelect(market.id)}>
              <td><span className={`providerBadge ${market.provider}`}>{capitalize(market.provider)}</span></td>
              <td>
                <span className="marketTitleCell">{market.title}</span>
                {market.relatedSymbols?.length ? <small>{market.relatedSymbols.join(', ')}</small> : null}
              </td>
              <td><strong>{formatPercent(market.midpoint)}</strong></td>
              <td>{formatPercent(market.noMidpoint)}</td>
              <td>{formatPercent(market.yesBid)} / {formatPercent(market.yesAsk)}</td>
              <td>{formatCurrency(market.volume)}</td>
              <td>{formatCurrency(market.liquidity)}</td>
              <td>{formatClose(market.closeTime)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function BrowserGuide({ mode = 'markets' }) {
  const items = mode === 'same-bet'
    ? [
      'Search the exact event or threshold you care about.',
      'Review Polymarket and Kalshi candidates side by side.',
      'Treat semantic candidates as unverified until AI or manual review confirms resolution rules match.',
    ]
    : [
      'Use search for a specific bet, event, symbol, or close date.',
      'Switch card/table view depending on whether you want scanning or detailed comparison.',
      'Select one market to inspect Yes/No odds, spread, liquidity, close time, and external link.',
    ];

  return (
    <div className="card padded browserGuide">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Tutorial</p>
          <h2>How to use this tab</h2>
        </div>
        <BookOpen size={18} />
      </div>
      <ol>
        {items.map((item) => <li key={item}>{item}</li>)}
      </ol>
    </div>
  );
}

export function PredictionMarketBrowser({
  title,
  copy,
  fixedProvider = 'all',
  initialQuery = '',
  cryptoOnly = false,
}) {
  const [draftQuery, setDraftQuery] = useState(initialQuery);
  const [submittedQuery, setSubmittedQuery] = useState(initialQuery);
  const [provider, setProvider] = useState(fixedProvider === 'all' ? 'all' : fixedProvider);
  const [browseMode, setBrowseMode] = useState(cryptoOnly ? 'crypto' : 'all');
  const [sortMode, setSortMode] = useState('volume');
  const [viewMode, setViewMode] = useState('cards');
  const [selectedId, setSelectedId] = useState('');

  const providerParam = fixedProvider === 'all' ? provider : fixedProvider;
  const query = useQuery({
    queryKey: ['predictionMarketBrowser', providerParam, submittedQuery],
    queryFn: () => getPredictionMarkets({
      providers: providerParam === 'all' ? ['polymarket', 'kalshi'] : [providerParam],
      query: submittedQuery,
    }),
    refetchInterval: 30000,
  });

  const markets = useMemo(() => {
    const normalized = (query.data ?? []).map(normalizeMarket).filter(Boolean);
    return normalized
      .filter((market) => providerParam === 'all' || market.provider === providerParam)
      .filter((market) => !cryptoOnly || isCryptoMarket(market))
      .filter((market) => filterByBrowseMode(market, browseMode))
      .filter((market) => marketMatchesQuery(market, draftQuery))
      .sort((left, right) => compareMarkets(left, right, sortMode));
  }, [browseMode, cryptoOnly, draftQuery, providerParam, query.data, sortMode]);

  const selectedMarket = markets.find((market) => market.id === selectedId) ?? markets[0] ?? null;
  const providersVisible = new Set(markets.map((market) => market.provider)).size;
  const averageMidpoint = markets.length
    ? markets.reduce((sum, market) => sum + (market.midpoint ?? 0), 0) / markets.length
    : null;
  const totalVolume = markets.reduce((sum, market) => sum + (market.volume ?? 0), 0);

  const submitSearch = (event) => {
    event.preventDefault();
    setSubmittedQuery(draftQuery.trim());
    setSelectedId('');
  };

  const pickCryptoSearch = (item) => {
    setDraftQuery(item.query);
    setSubmittedQuery(item.query);
    setSelectedId('');
  };

  return (
    <section className="predictionBrowser">
      <div className="browserHero card">
        <div>
          <p className="eyebrow">{fixedProvider === 'all' ? 'Prediction markets' : `${capitalize(fixedProvider)} markets`}</p>
          <h1>{title}</h1>
          {copy ? <p>{copy}</p> : null}
        </div>
        <div className="browserStats">
          <span><strong>{markets.length}</strong><small>markets</small></span>
          <span><strong>{providersVisible}</strong><small>providers</small></span>
          <span><strong>{formatPercent(averageMidpoint)}</strong><small>avg yes</small></span>
          <span><strong>{formatCurrency(totalVolume)}</strong><small>volume</small></span>
        </div>
      </div>

      <div className="browserControls card">
        <form className="browserSearch" onSubmit={submitSearch}>
          <Search size={16} />
          <input
            value={draftQuery}
            onChange={(event) => setDraftQuery(event.target.value)}
            placeholder="Search a bet, event, crypto symbol, or close date"
          />
          <button type="submit">Search</button>
        </form>

        <div className="controlCluster">
          {fixedProvider === 'all' ? (
            <div className="segmented" aria-label="Provider">
              {PROVIDERS.map((item) => (
                <button key={item} type="button" className={provider === item ? 'active' : ''} onClick={() => setProvider(item)}>
                  {item === 'all' ? 'All' : capitalize(item)}
                </button>
              ))}
            </div>
          ) : null}

          <div className="segmented" aria-label="View mode">
            <button type="button" className={viewMode === 'cards' ? 'active' : ''} onClick={() => setViewMode('cards')} aria-label="Card view"><Grid3X3 size={15} /></button>
            <button type="button" className={viewMode === 'table' ? 'active' : ''} onClick={() => setViewMode('table')} aria-label="Table view"><List size={15} /></button>
          </div>
        </div>

        <div className="browseStrip">
          {BROWSE_MODES.map((mode) => (
            <button key={mode.id} type="button" className={browseMode === mode.id ? 'active' : ''} onClick={() => setBrowseMode(mode.id)}>
              {mode.label}
            </button>
          ))}
        </div>

        <div className="browseStrip sortStrip">
          <span><SlidersHorizontal size={14} /> Sort</span>
          {SORT_OPTIONS.map((option) => (
            <button key={option.id} type="button" className={sortMode === option.id ? 'active' : ''} onClick={() => setSortMode(option.id)}>
              {option.label}
            </button>
          ))}
        </div>

        {cryptoOnly ? (
          <div className="browseStrip cryptoStrip">
            <span>Popular crypto</span>
            {CRYPTO_SEARCHES.map((item) => (
              <button key={item.symbol} type="button" onClick={() => pickCryptoSearch(item)}>
                {item.label}
              </button>
            ))}
          </div>
        ) : null}
      </div>

      <BrowserGuide />

      {query.isLoading ? <div className="stateBlock">Loading prediction markets...</div> : null}
      {query.isError ? <div className="stateBlock error">Unable to load prediction markets.</div> : null}

      {!query.isLoading && !query.isError && markets.length === 0 ? (
        <div className="card padded emptyBrowser">
          <Search size={22} />
          <strong>No matching prediction markets</strong>
          <span>Try a broader search term, switch providers, or check Data Sources for provider health.</span>
        </div>
      ) : null}

      {markets.length > 0 ? (
        <div className="browserLayout">
          <section className="card browserResults">
            <div className="miniHeader">
              <span>{submittedQuery ? `Search: ${submittedQuery}` : 'Current market feed'}</span>
              <strong>{viewMode === 'cards' ? 'Card view' : 'Table view'}</strong>
            </div>
            {viewMode === 'cards' ? (
              <div className="marketCardGrid">
                {markets.map((market) => (
                  <MarketOddsCard key={market.id} market={market} selected={selectedMarket?.id === market.id} onSelect={setSelectedId} />
                ))}
              </div>
            ) : (
              <MarketTable markets={markets} selectedId={selectedMarket?.id} onSelect={setSelectedId} />
            )}
          </section>
          <MarketDetail market={selectedMarket} />
        </div>
      ) : null}
    </section>
  );
}

function extractThresholds(text) {
  return normalizeText(text).match(/\d+(?:\.\d+)?/g) ?? [];
}

function directionFromText(text) {
  const normalized = ` ${normalizeText(text)} `;
  const up = [' up ', ' above ', ' over ', ' higher ', ' exceed ', ' reaches ', ' hits '].some((token) => normalized.includes(token));
  const down = [' down ', ' below ', ' under ', ' lower ', ' falls ', 'drops '].some((token) => normalized.includes(token));
  if (up && !down) return 'up';
  if (down && !up) return 'down';
  return 'neutral';
}

function matchScore(left, right) {
  if (left.normalizedTitle === right.normalizedTitle) return 100;
  const leftTokens = new Set(left.normalizedTitle.split(' ').filter((token) => token.length > 2));
  const rightTokens = new Set(right.normalizedTitle.split(' ').filter((token) => token.length > 2));
  const shared = [...leftTokens].filter((token) => rightTokens.has(token)).length;
  const tokenScore = Math.min(60, shared * 8);
  const leftThresholds = extractThresholds(left.title);
  const rightThresholds = extractThresholds(right.title);
  const thresholdScore = leftThresholds.some((value) => rightThresholds.includes(value)) ? 20 : 0;
  const directionScore = directionFromText(left.title) === directionFromText(right.title) ? 10 : 0;
  const symbolScore = left.relatedSymbols?.some((symbol) => right.relatedSymbols?.includes(symbol)) ? 10 : 0;
  return tokenScore + thresholdScore + directionScore + symbolScore;
}

function buildCrossPlatformMatches(markets) {
  const polymarket = markets.filter((market) => market.provider === 'polymarket');
  const kalshi = markets.filter((market) => market.provider === 'kalshi');
  const matches = [];

  polymarket.forEach((left) => {
    kalshi.forEach((right) => {
      const score = matchScore(left, right);
      if (score >= 70) {
        matches.push({
          id: `${left.id}-${right.id}`,
          left,
          right,
          score,
          type: score === 100 ? 'Exact title' : 'Semantic candidate',
        });
      }
    });
  });

  return matches.sort((left, right) => right.score - left.score).slice(0, 25);
}

export function CrossPlatformMarketMatch({ initialQuery = 'bitcoin' }) {
  const [draftQuery, setDraftQuery] = useState(initialQuery);
  const [submittedQuery, setSubmittedQuery] = useState(initialQuery);

  const query = useQuery({
    queryKey: ['crossPlatformMarkets', submittedQuery],
    queryFn: () => getPredictionMarkets({ providers: ['polymarket', 'kalshi'], query: submittedQuery }),
    refetchInterval: 30000,
  });

  const markets = useMemo(() => (query.data ?? []).map(normalizeMarket).filter(Boolean), [query.data]);
  const matches = useMemo(() => buildCrossPlatformMatches(markets), [markets]);
  const polymarketCount = markets.filter((market) => market.provider === 'polymarket').length;
  const kalshiCount = markets.filter((market) => market.provider === 'kalshi').length;

  const submitSearch = (event) => {
    event.preventDefault();
    setSubmittedQuery(draftQuery.trim());
  };

  return (
    <section className="predictionBrowser">
      <div className="browserHero card">
        <div>
          <p className="eyebrow">Cross-platform search</p>
          <h1>Same Bet Finder</h1>
          <p>Search once, review Polymarket and Kalshi side by side, and only promote exact or high-confidence same-event candidates.</p>
        </div>
        <div className="browserStats">
          <span><strong>{matches.length}</strong><small>matches</small></span>
          <span><strong>{polymarketCount}</strong><small>Polymarket</small></span>
          <span><strong>{kalshiCount}</strong><small>Kalshi</small></span>
        </div>
      </div>

      <div className="browserControls card">
        <form className="browserSearch" onSubmit={submitSearch}>
          <Search size={16} />
          <input value={draftQuery} onChange={(event) => setDraftQuery(event.target.value)} placeholder="Search exact event, title, threshold, team, or crypto bet" />
          <button type="submit">Search both</button>
        </form>
        <div className="analysisNote compact">
          <GitCompare size={16} />
          <span>Semantic candidates are marked for AI verification. NOVACK does not assume they are the same event until verified.</span>
        </div>
      </div>

      <BrowserGuide mode="same-bet" />

      {query.isLoading ? <div className="stateBlock">Loading cross-platform markets...</div> : null}
      {query.isError ? <div className="stateBlock error">Unable to load cross-platform search.</div> : null}

      {!query.isLoading && !query.isError && matches.length === 0 ? (
        <div className="card padded emptyBrowser">
          <GitCompare size={22} />
          <strong>No same-event matches found</strong>
          <span>Search results are available from each platform, but this pass found no exact or high-confidence same-bet pair.</span>
        </div>
      ) : null}

      {matches.length > 0 ? (
        <div className="matchGrid">
          {matches.map((match) => (
            <article key={match.id} className="card matchCard">
              <div className="matchHeader">
                <span>{match.type}</span>
                <strong>{match.score}%</strong>
              </div>
              <div className="matchPair">
                <div>
                  <span className="providerBadge polymarket">Polymarket</span>
                  <h2>{match.left.title}</h2>
                  <p>{formatPercent(match.left.midpoint)} yes | {formatCurrency(match.left.volume)} vol</p>
                </div>
                <div>
                  <span className="providerBadge kalshi">Kalshi</span>
                  <h2>{match.right.title}</h2>
                  <p>{formatPercent(match.right.midpoint)} yes | {formatCurrency(match.right.volume)} vol</p>
                </div>
              </div>
              <div className="detailList twoCol">
                <span><small>Polymarket close</small><strong>{formatClose(match.left.closeTime)}</strong></span>
                <span><small>Kalshi close</small><strong>{formatClose(match.right.closeTime)}</strong></span>
                <span><small>Odds gap</small><strong>{formatPercent(Math.abs((match.left.midpoint ?? 0) - (match.right.midpoint ?? 0)))}</strong></span>
                <span><small>Review</small><strong>{match.score === 100 ? 'Exact title' : 'AI required'}</strong></span>
              </div>
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}

export function CryptoPredictionMarketBrowser() {
  return (
    <PredictionMarketBrowser
      title="Crypto Bets"
      copy="Find markets tied to BTC, ETH, SOL, XRP, DOGE, BNB, AVAX, and other popular day-trading symbols."
      fixedProvider="all"
      initialQuery="bitcoin"
      cryptoOnly
    />
  );
}

export function PredictionMarketPlanCard() {
  return (
    <div className="card padded planCard">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Next backend layer</p>
          <h2>AI verified event matching</h2>
        </div>
        <Activity size={18} />
      </div>
      <p>
        Same-event matching should be exact first, then AI-reviewed for semantic closeness,
        resolution criteria, close time, threshold, and outcome direction.
      </p>
      <div className="statusList">
        <span className="dataPill"><span>Exact title matching</span><strong>Started</strong></span>
        <span className="dataPill"><span>Semantic AI matcher</span><strong>Planned</strong></span>
        <span className="dataPill"><span>Historical odds storage</span><strong>Planned</strong></span>
        <span className="dataPill"><span>Paper trading bridge</span><strong>Planned</strong></span>
      </div>
    </div>
  );
}
