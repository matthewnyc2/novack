import { useEffect, useRef } from 'react';

const TV_INTERVAL_MAP = {
  '1m': '1',
  '5m': '5',
  '15m': '15',
  '1h': '60',
  '4h': '240',
  '1d': 'D',
  '1w': 'W',
};

export function TradingViewReference({ symbol, interval }) {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) return undefined;

    const chartSymbol = symbol.includes(':') ? symbol : `BINANCE:${symbol}`;

    containerRef.current.innerHTML = '';
    const widgetRoot = document.createElement('div');
    widgetRoot.className = 'tradingview-widget-container__widget';

    const script = document.createElement('script');
    script.src = 'https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';
    script.type = 'text/javascript';
    script.async = true;
    script.innerHTML = JSON.stringify({
      autosize: true,
      symbol: chartSymbol,
      interval: TV_INTERVAL_MAP[interval] ?? '60',
      timezone: 'Etc/UTC',
      theme: 'dark',
      style: '1',
      locale: 'en',
      enable_publishing: false,
      allow_symbol_change: false,
      hide_side_toolbar: false,
      support_host: 'https://www.tradingview.com',
      studies: ['STD;EMA', 'STD;RSI'],
    });

    containerRef.current.appendChild(widgetRoot);
    containerRef.current.appendChild(script);

    return () => {
      if (containerRef.current) {
        containerRef.current.innerHTML = '';
      }
    };
  }, [symbol, interval]);

  return <div ref={containerRef} className="tradingview-widget-container referenceChart" />;
}
