import { useEffect, useMemo, useRef } from 'react';
import {
  CandlestickSeries,
  HistogramSeries,
  LineSeries,
  LineStyle,
  createChart,
} from 'lightweight-charts';
import { bollingerBands, ema, macd, rsi, sma } from '../lib/indicatorMath.js';

const CHART_OPTIONS = {
  layout: {
    background: { color: 'transparent' },
    textColor: '#dce8e1',
    fontFamily: 'Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
  },
  grid: {
    vertLines: { color: 'rgba(255, 255, 255, 0.05)' },
    horzLines: { color: 'rgba(255, 255, 255, 0.05)' },
  },
  rightPriceScale: {
    borderColor: 'rgba(255, 255, 255, 0.08)',
    scaleMargins: {
      top: 0.1,
      bottom: 0.1,
    },
  },
  timeScale: {
    borderColor: 'rgba(255, 255, 255, 0.08)',
    timeVisible: true,
    secondsVisible: false,
  },
  crosshair: {
    vertLine: { color: 'rgba(125, 245, 188, 0.36)' },
    horzLine: { color: 'rgba(125, 245, 188, 0.36)' },
  },
  handleScroll: true,
  handleScale: true,
  autoSize: true,
  localization: {
    locale: 'en-US',
  },
  panes: {
    enableResize: true,
    separatorColor: 'rgba(255, 255, 255, 0.08)',
    separatorHoverColor: 'rgba(125, 245, 188, 0.18)',
  },
};

function toSeriesData(candles, accessor) {
  return candles
    .map((candle, index) => {
      const value = accessor(candle, index);
      if (value == null) return null;
      return { time: candle.time, value };
    })
    .filter(Boolean);
}

function toCandlestickData(candles) {
  return candles.map((candle) => ({
    time: candle.time,
    open: candle.open,
    high: candle.high,
    low: candle.low,
    close: candle.close,
  }));
}

function toHistogramData(candles, values, colorResolver) {
  return candles
    .map((candle, index) => {
      const value = values[index];
      if (value == null) return null;
      return {
        time: candle.time,
        value,
        color: colorResolver?.(candle, value, index) ?? (value >= 0 ? 'rgba(82, 217, 146, 0.82)' : 'rgba(255, 125, 125, 0.82)'),
      };
    })
    .filter(Boolean);
}

function latestNonNull(values) {
  for (let index = values.length - 1; index >= 0; index -= 1) {
    if (values[index] != null) return values[index];
  }
  return null;
}

export function IndicatorChart({
  candles,
  indicators,
  isReferenceVisible,
  symbol,
  interval,
}) {
  const containerRef = useRef(null);
  const chartRef = useRef(null);
  const seriesRef = useRef({});

  const derived = useMemo(() => {
    const closes = candles.map((candle) => candle.close);
    const volumes = candles.map((candle) => candle.volume);
    const ema20 = ema(closes, 20);
    const ema50 = ema(closes, 50);
    const ema200 = ema(closes, 200);
    const sma20 = sma(closes, 20);
    const sma50 = sma(closes, 50);
    const sma200 = sma(closes, 200);
    const bands = bollingerBands(closes, 20, 2);
    const rsiValues = rsi(closes, 14);
    const macdValues = macd(closes);
    const volumeAverage = sma(volumes, 20);

    return {
      ema20,
      ema50,
      ema200,
      sma20,
      sma50,
      sma200,
      bands,
      rsiValues,
      macdValues,
      volumeAverage,
      latest: {
        rsi: latestNonNull(rsiValues),
        macd: latestNonNull(macdValues.macdLine),
        signal: latestNonNull(macdValues.signalLine),
        histogram: latestNonNull(macdValues.histogram),
      },
    };
  }, [candles]);

  useEffect(() => {
    if (!containerRef.current) return undefined;

    const chart = createChart(containerRef.current, CHART_OPTIONS);
    chartRef.current = chart;

    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#52d992',
      downColor: '#ff7d7d',
      borderUpColor: '#52d992',
      borderDownColor: '#ff7d7d',
      wickUpColor: '#52d992',
      wickDownColor: '#ff7d7d',
    }, 0);

    const bollingerUpper = chart.addSeries(LineSeries, {
      color: 'rgba(93, 176, 255, 0.8)',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);
    const bollingerMiddle = chart.addSeries(LineSeries, {
      color: 'rgba(93, 176, 255, 0.35)',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);
    const bollingerLower = chart.addSeries(LineSeries, {
      color: 'rgba(93, 176, 255, 0.8)',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);

    const ema20Series = chart.addSeries(LineSeries, {
      color: 'rgba(125, 245, 188, 0.95)',
      lineWidth: 2,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);
    const ema50Series = chart.addSeries(LineSeries, {
      color: 'rgba(255, 199, 125, 0.95)',
      lineWidth: 2,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);
    const ema200Series = chart.addSeries(LineSeries, {
      color: 'rgba(255, 255, 255, 0.72)',
      lineWidth: 2,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);

    const sma20Series = chart.addSeries(LineSeries, {
      color: 'rgba(120, 190, 255, 0.92)',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);
    const sma50Series = chart.addSeries(LineSeries, {
      color: 'rgba(255, 170, 215, 0.9)',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);
    const sma200Series = chart.addSeries(LineSeries, {
      color: 'rgba(223, 223, 223, 0.9)',
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 0);

    const volumeSeries = chart.addSeries(HistogramSeries, {
      color: 'rgba(125, 245, 188, 0.42)',
      priceFormat: { type: 'volume' },
      priceLineVisible: false,
      lastValueVisible: false,
      base: 0,
    }, 1);

    const rsiSeries = chart.addSeries(LineSeries, {
      color: 'rgba(125, 245, 188, 0.96)',
      lineWidth: 2,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 2);
    const rsiUpper = chart.addSeries(LineSeries, {
      color: 'rgba(255, 125, 125, 0.55)',
      lineWidth: 1,
      lineStyle: LineStyle.Dashed,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 2);
    const rsiLower = chart.addSeries(LineSeries, {
      color: 'rgba(125, 245, 188, 0.45)',
      lineWidth: 1,
      lineStyle: LineStyle.Dashed,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 2);

    const macdLine = chart.addSeries(LineSeries, {
      color: 'rgba(120, 190, 255, 0.96)',
      lineWidth: 2,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 3);
    const macdSignal = chart.addSeries(LineSeries, {
      color: 'rgba(255, 199, 125, 0.92)',
      lineWidth: 2,
      priceLineVisible: false,
      lastValueVisible: false,
    }, 3);
    const macdHistogram = chart.addSeries(HistogramSeries, {
      priceFormat: { type: 'volume' },
      priceLineVisible: false,
      lastValueVisible: false,
      base: 0,
    }, 3);

    seriesRef.current = {
      candleSeries,
      bollingerUpper,
      bollingerMiddle,
      bollingerLower,
      ema20Series,
      ema50Series,
      ema200Series,
      sma20Series,
      sma50Series,
      sma200Series,
      volumeSeries,
      rsiSeries,
      rsiUpper,
      rsiLower,
      macdLine,
      macdSignal,
      macdHistogram,
    };

    const panes = chart.panes();
    if (panes[1]) panes[1].setHeight(108);
    if (panes[2]) panes[2].setHeight(132);
    if (panes[3]) panes[3].setHeight(132);

    const handleResize = () => {
      chart.timeScale().fitContent();
    };

    const resizeObserver = new ResizeObserver(handleResize);
    resizeObserver.observe(containerRef.current);

    return () => {
      resizeObserver.disconnect();
      chart.remove();
      chartRef.current = null;
      seriesRef.current = {};
    };
  }, []);

  useEffect(() => {
    const series = seriesRef.current;
    if (!series.candleSeries) return;

    const candleData = toCandlestickData(candles);
    series.candleSeries.setData(candleData);
    series.candleSeries.applyOptions({ visible: !isReferenceVisible });

    series.bollingerUpper.setData(
      indicators.bollingerBands ? toSeriesData(candles, (_, index) => derived.bands[index]?.upper) : [],
    );
    series.bollingerMiddle.setData(
      indicators.bollingerBands ? toSeriesData(candles, (_, index) => derived.bands[index]?.middle) : [],
    );
    series.bollingerLower.setData(
      indicators.bollingerBands ? toSeriesData(candles, (_, index) => derived.bands[index]?.lower) : [],
    );

    series.ema20Series.setData(indicators.ema20 ? toSeriesData(candles, (_, index) => derived.ema20[index]) : []);
    series.ema50Series.setData(indicators.ema50 ? toSeriesData(candles, (_, index) => derived.ema50[index]) : []);
    series.ema200Series.setData(indicators.ema200 ? toSeriesData(candles, (_, index) => derived.ema200[index]) : []);

    series.sma20Series.setData(indicators.sma20 ? toSeriesData(candles, (_, index) => derived.sma20[index]) : []);
    series.sma50Series.setData(indicators.sma50 ? toSeriesData(candles, (_, index) => derived.sma50[index]) : []);
    series.sma200Series.setData(indicators.sma200 ? toSeriesData(candles, (_, index) => derived.sma200[index]) : []);

    series.volumeSeries.setData(
      indicators.volume
        ? toHistogramData(candles, candles.map((candle) => candle.volume), (candle) =>
            candle.close >= candle.open ? 'rgba(82, 217, 146, 0.5)' : 'rgba(255, 125, 125, 0.5)')
        : [],
    );
    series.volumeSeries.applyOptions({ visible: indicators.volume });

    const rsiData = toSeriesData(candles, (_, index) => derived.rsiValues[index]);
    series.rsiSeries.setData(indicators.rsi ? rsiData : []);
    series.rsiUpper.setData(indicators.rsi ? candles.map((candle) => ({ time: candle.time, value: 70 })) : []);
    series.rsiLower.setData(indicators.rsi ? candles.map((candle) => ({ time: candle.time, value: 30 })) : []);
    series.rsiSeries.applyOptions({ visible: indicators.rsi });
    series.rsiUpper.applyOptions({ visible: indicators.rsi });
    series.rsiLower.applyOptions({ visible: indicators.rsi });

    const macdLineData = toSeriesData(candles, (_, index) => derived.macdValues.macdLine[index]);
    const macdSignalData = toSeriesData(candles, (_, index) => derived.macdValues.signalLine[index]);
    const macdHistogramData = toHistogramData(candles, derived.macdValues.histogram);
    series.macdLine.setData(indicators.macd ? macdLineData : []);
    series.macdSignal.setData(indicators.macd ? macdSignalData : []);
    series.macdHistogram.setData(indicators.macd ? macdHistogramData : []);
    series.macdLine.applyOptions({ visible: indicators.macd });
    series.macdSignal.applyOptions({ visible: indicators.macd });
    series.macdHistogram.applyOptions({ visible: indicators.macd });

    chartRef.current?.timeScale().fitContent();
  }, [candles, derived, indicators, isReferenceVisible]);

  return (
    <div className="indicatorChartShell">
      <div className="indicatorChartMeta">
        <div>
          <span>Symbol</span>
          <strong>{symbol}</strong>
        </div>
        <div>
          <span>Interval</span>
          <strong>{interval}</strong>
        </div>
        <div>
          <span>Active panes</span>
          <strong>{isReferenceVisible ? 'TradingView reference' : 'Price, volume, RSI, MACD'}</strong>
        </div>
      </div>
      <div ref={containerRef} className="indicatorChart" />
    </div>
  );
}
