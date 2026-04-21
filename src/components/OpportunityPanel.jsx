import { ArrowDown, ArrowUp, ArrowUpDown, ExternalLink } from 'lucide-react';
import { useMemo, useState } from 'react';

const PROVIDERS = ['all', 'polymarket', 'kalshi'];

const SORT_CONFIG = {
  provider: { label: 'Provider', direction: 'asc', type: 'text' },
  title: { label: 'Market title', direction: 'asc', type: 'text' },
  yesBid: { label: 'Yes bid', direction: 'desc', type: 'number' },
  yesAsk: { label: 'Yes ask', direction: 'desc', type: 'number' },
  midpoint: { label: 'Midpoint', direction: 'desc', type: 'number' },
  liquidity: { label: 'Liquidity', direction: 'desc', type: 'number' },
  closeTime: { label: 'Close time', direction: 'asc', type: 'date' },
  score: { label: 'Score', direction: 'desc', type: 'number' },
};

const SORT_KEYS = Object.keys(SORT_CONFIG);

function toNumber(value) {
  if (value == null || value === '') return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function formatPercent(value) {
  const parsed = toNumber(value);
  if (parsed == null) return 'n/a';
  const normalized = Math.abs(parsed) <= 1 ? parsed * 100 : parsed;
  return `${normalized.toFixed(1)}%`;
}

function formatCurrency(value) {
  const parsed = toNumber(value);
  if (parsed == null) return 'n/a';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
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
  return String(value)
    .trim()
    .replace(/^[a-z]/, (character) => character.toUpperCase());
}

function normalizeOpportunity(item) {
  if (!item) return null;

  const provider = String(item.provider ?? item.market_provider ?? '').toLowerCase();
  const title = item.title ?? item.market_title ?? item.marketTitle ?? item.name ?? 'Untitled market';
  const yesBid = toNumber(item.yesBid ?? item.yes_bid ?? item.bid ?? item.yesBidPrice);
  const yesAsk = toNumber(item.yesAsk ?? item.yes_ask ?? item.ask ?? item.yesAskPrice);
  const midpoint = toNumber(item.midpoint ?? item.mid_point ?? item.mid);
  const liquidity = toNumber(item.liquidity ?? item.volume ?? item.volume_24h ?? item.quote_volume);
  const closeTime = item.closeTime ?? item.close_time ?? item.endsAt ?? item.end_time ?? item.closesAt;
  const score = toNumber(item.score);
  const url = item.url ?? item.market_url ?? item.marketUrl ?? item.external_url ?? '#';
  const id = item.id ?? item.market_id ?? item.marketId ?? `${provider}-${title}`;

  return {
    ...item,
    id,
    provider: provider || 'unknown',
    title,
    yesBid,
    yesAsk,
    midpoint,
    liquidity,
    closeTime,
    score,
    url,
  };
}

function compareValues(a, b, sortKey, direction) {
  const left = a[sortKey];
  const right = b[sortKey];
  const multiplier = direction === 'asc' ? 1 : -1;

  if (left == null && right == null) return 0;
  if (left == null) return 1;
  if (right == null) return -1;

  if (sortKey === 'closeTime') {
    const leftTime = new Date(left).getTime();
    const rightTime = new Date(right).getTime();
    if (Number.isNaN(leftTime) && Number.isNaN(rightTime)) return 0;
    if (Number.isNaN(leftTime)) return 1;
    if (Number.isNaN(rightTime)) return -1;
    return (leftTime - rightTime) * multiplier;
  }

  if (SORT_CONFIG[sortKey]?.type === 'text') {
    return String(left ?? '').localeCompare(String(right ?? '')) * multiplier;
  }

  const leftValue = left == null ? Number.NEGATIVE_INFINITY : Number(left);
  const rightValue = right == null ? Number.NEGATIVE_INFINITY : Number(right);
  return (leftValue - rightValue) * multiplier;
}

function SortButton({ active, direction, label, onClick }) {
  const Icon = active ? (direction === 'asc' ? ArrowUp : ArrowDown) : ArrowUpDown;

  return (
    <button
      type="button"
      className={active ? 'sortButton active' : 'sortButton'}
      onClick={onClick}
      aria-pressed={active}
    >
      <span>{label}</span>
      <Icon size={14} />
    </button>
  );
}

export function OpportunityPanel({
  opportunities = [],
  isLoading = false,
  error = null,
}) {
  const [provider, setProvider] = useState('all');
  const [sortKey, setSortKey] = useState('score');
  const [sortDirection, setSortDirection] = useState('desc');

  const rows = useMemo(() => {
    const normalized = opportunities.map(normalizeOpportunity).filter(Boolean);
    const filtered = normalized.filter((item) => provider === 'all' || item.provider === provider);

    return [...filtered].sort((a, b) => compareValues(a, b, sortKey, sortDirection));
  }, [opportunities, provider, sortDirection, sortKey]);

  const visibleCount = rows.length;
  const providerCount = new Set(rows.map((item) => item.provider)).size;
  const activeSortLabel = SORT_CONFIG[sortKey]?.label ?? 'Score';

  const handleSort = (key) => {
    if (!SORT_KEYS.includes(key)) return;

    setSortDirection((currentDirection) => {
      if (sortKey === key) {
        return currentDirection === 'asc' ? 'desc' : 'asc';
      }
      return SORT_CONFIG[key]?.direction ?? 'desc';
    });

    setSortKey(key);
  };

  return (
    <section className="opportunityPanel">
      <div className="panelHeader opportunityHeader">
        <div>
          <h2>Prediction Markets</h2>
          <p>Read-only comparison across providers.</p>
        </div>
        <div className="opportunityMeta">
          <span>{visibleCount} visible</span>
          <span>{providerCount} providers</span>
          <span>Sorted by {activeSortLabel}</span>
        </div>
      </div>

      <div className="controlRow opportunityControls">
        <div className="segmented" aria-label="Provider filter">
          {PROVIDERS.map((item) => (
            <button
              key={item}
              type="button"
              className={provider === item ? 'active' : ''}
              onClick={() => setProvider(item)}
            >
              {item === 'all' ? 'All' : capitalize(item)}
            </button>
          ))}
        </div>
        <div className="sortHint">Click a column to sort</div>
      </div>

      {isLoading ? <div className="stateBlock">Loading prediction-market data...</div> : null}
      {error ? <div className="stateBlock error">Unable to load opportunities.</div> : null}
      {!isLoading && !error && rows.length === 0 ? (
        <div className="stateBlock">
          No matching opportunities for this filter.
        </div>
      ) : null}

      {!isLoading && !error && rows.length > 0 ? (
        <div className="opportunityTableWrap">
          <table className="opportunityTable">
            <thead>
              <tr>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'provider'}
                    direction={sortDirection}
                    label="Provider"
                    onClick={() => handleSort('provider')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'title'}
                    direction={sortDirection}
                    label="Market title"
                    onClick={() => handleSort('title')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'yesBid'}
                    direction={sortDirection}
                    label="Yes bid"
                    onClick={() => handleSort('yesBid')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'yesAsk'}
                    direction={sortDirection}
                    label="Yes ask"
                    onClick={() => handleSort('yesAsk')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'midpoint'}
                    direction={sortDirection}
                    label="Midpoint"
                    onClick={() => handleSort('midpoint')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'liquidity'}
                    direction={sortDirection}
                    label="Liquidity"
                    onClick={() => handleSort('liquidity')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'closeTime'}
                    direction={sortDirection}
                    label="Close time"
                    onClick={() => handleSort('closeTime')}
                  />
                </th>
                <th scope="col">
                  <SortButton
                    active={sortKey === 'score'}
                    direction={sortDirection}
                    label="Score"
                    onClick={() => handleSort('score')}
                  />
                </th>
              </tr>
            </thead>
            <tbody>
              {rows.map((item) => (
                <tr key={item.id}>
                  <td className="providerCell">{capitalize(item.provider)}</td>
                  <td>
                    <a href={item.url} target="_blank" rel="noreferrer" className="marketLink">
                      <span className="marketTitle">{item.title}</span>
                      <ExternalLink size={13} />
                    </a>
                  </td>
                  <td>{formatPercent(item.yesBid)}</td>
                  <td>{formatPercent(item.yesAsk)}</td>
                  <td>{formatPercent(item.midpoint)}</td>
                  <td>{formatCurrency(item.liquidity)}</td>
                  <td>{formatClose(item.closeTime)}</td>
                  <td>
                    <strong>{item.score == null ? 'n/a' : Math.round(item.score)}</strong>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      <p className="disclaimer">
        Informational comparison only. This app does not execute trades or orders.
      </p>
    </section>
  );
}
