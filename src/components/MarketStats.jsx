function formatNumber(value, maximumFractionDigits = 2, fallback = 'n/a') {
  if (value == null || Number.isNaN(Number(value))) return fallback;
  return new Intl.NumberFormat('en-US', {
    maximumFractionDigits,
  }).format(Number(value));
}

function formatSignedPercent(value) {
  if (value == null || Number.isNaN(Number(value))) return 'n/a';
  const parsed = Number(value);
  const prefix = parsed > 0 ? '+' : '';
  return `${prefix}${formatNumber(parsed, 2)}%`;
}

function formatUpdated(value) {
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

function getProviderLabel(ticker) {
  const provider = ticker?.provider;
  if (!provider) return 'Binance';
  return String(provider)
    .trim()
    .replace(/^[a-z]/, (character) => character.toUpperCase());
}

export function MarketStats({ ticker, symbol, isLoading = false, error = null }) {
  if (isLoading) {
    return (
      <section className="marketStats">
        <div className="marketStatsHeader">
          <div>
            <span>Selected</span>
            <strong>{symbol || 'Loading'}</strong>
          </div>
        </div>
        <div className="stateBlock">Loading market data...</div>
      </section>
    );
  }

  if (error) {
    return (
      <section className="marketStats">
        <div className="marketStatsHeader">
          <div>
            <span>Selected</span>
            <strong>{symbol || 'Unavailable'}</strong>
          </div>
        </div>
        <div className="stateBlock error">Unable to load market stats.</div>
      </section>
    );
  }

  const lastPrice = ticker?.last_price ?? ticker?.lastPrice;
  const change = ticker?.price_change_percent_24h ?? ticker?.change24h;
  const volume = ticker?.volume_24h ?? ticker?.volume24h ?? ticker?.quote_volume_24h ?? ticker?.quoteVolume24h;
  const bid = ticker?.bid ?? ticker?.bestBid;
  const ask = ticker?.ask ?? ticker?.bestAsk;
  const updatedAt = ticker?.updated_at ?? ticker?.updatedAt;
  const pricePrecision = Number(lastPrice) >= 1000 ? 2 : 6;
  const changeValue = Number(change);
  const changeTone = Number.isFinite(changeValue) ? (changeValue >= 0 ? 'positive' : 'negative') : '';

  return (
    <section className="marketStats">
      <div className="marketStatsHeader">
        <div>
          <span>Selected</span>
          <strong>{symbol || 'Unavailable'}</strong>
        </div>
        <div className="marketStatsBadge">{getProviderLabel(ticker)}</div>
      </div>

      <div className="marketStatsGrid">
        <div>
          <span>Last price</span>
          <strong>{formatNumber(lastPrice, pricePrecision)}</strong>
        </div>
        <div>
          <span>24h move</span>
          <strong className={changeTone}>
            {formatSignedPercent(change)}
          </strong>
        </div>
        <div>
          <span>Bid / ask</span>
          <strong>
            {formatNumber(bid, pricePrecision, 'n/a')} / {formatNumber(ask, pricePrecision, 'n/a')}
          </strong>
        </div>
        <div>
          <span>Volume</span>
          <strong>{formatNumber(volume, 0)}</strong>
        </div>
      </div>

      <div className="marketStatsFoot">
        <span>Updated {formatUpdated(updatedAt)}</span>
      </div>
    </section>
  );
}
