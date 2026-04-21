const DEFAULT_RSI_PERIOD = 14;
const DEFAULT_MACD_FAST = 12;
const DEFAULT_MACD_SLOW = 26;
const DEFAULT_MACD_SIGNAL = 9;

function toNumber(value) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function average(values) {
  if (values.length === 0) return null;
  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

export function sma(values, period) {
  return values.map((_, index) => {
    if (index + 1 < period) return null;
    const window = values.slice(index - period + 1, index + 1).map(toNumber);
    if (window.some((value) => value == null)) return null;
    return average(window);
  });
}

export function ema(values, period) {
  const results = [];
  const multiplier = 2 / (period + 1);
  let previous = null;

  values.forEach((value, index) => {
    const numeric = toNumber(value);
    if (numeric == null) {
      results.push(null);
      return;
    }

    if (index + 1 < period) {
      results.push(null);
      previous = previous ?? numeric;
      return;
    }

    if (previous == null) {
      const seed = values.slice(index - period + 1, index + 1).map(toNumber);
      previous = average(seed.filter((item) => item != null));
    }

    previous = numeric * multiplier + previous * (1 - multiplier);
    results.push(previous);
  });

  return results;
}

export function standardDeviation(values) {
  if (values.length === 0) return null;
  const mean = average(values);
  const variance = average(values.map((value) => (value - mean) ** 2));
  return variance == null ? null : Math.sqrt(variance);
}

export function bollingerBands(values, period = 20, multiplier = 2) {
  return values.map((_, index) => {
    if (index + 1 < period) return { middle: null, upper: null, lower: null };
    const window = values.slice(index - period + 1, index + 1).map(toNumber);
    if (window.some((value) => value == null)) return { middle: null, upper: null, lower: null };

    const middle = average(window);
    const deviation = standardDeviation(window);
    if (middle == null || deviation == null) return { middle: null, upper: null, lower: null };

    return {
      middle,
      upper: middle + multiplier * deviation,
      lower: middle - multiplier * deviation,
    };
  });
}

export function rsi(values, period = DEFAULT_RSI_PERIOD) {
  const output = Array(values.length).fill(null);
  let averageGain = null;
  let averageLoss = null;

  for (let index = 1; index < values.length; index += 1) {
    const current = toNumber(values[index]);
    const previous = toNumber(values[index - 1]);
    if (current == null || previous == null) continue;

    const change = current - previous;
    const gain = Math.max(change, 0);
    const loss = Math.max(-change, 0);

    if (index < period) {
      averageGain = (averageGain ?? 0) + gain;
      averageLoss = (averageLoss ?? 0) + loss;
      continue;
    }

    if (index === period) {
      averageGain = ((averageGain ?? 0) + gain) / period;
      averageLoss = ((averageLoss ?? 0) + loss) / period;
    } else {
      averageGain = ((averageGain ?? 0) * (period - 1) + gain) / period;
      averageLoss = ((averageLoss ?? 0) * (period - 1) + loss) / period;
    }

    if (averageLoss === 0) {
      output[index] = 100;
      continue;
    }

    const relativeStrength = averageGain / averageLoss;
    output[index] = 100 - 100 / (1 + relativeStrength);
  }

  return output;
}

function emaSeries(values, period) {
  const smoothing = 2 / (period + 1);
  const output = [];
  let previous = null;

  values.forEach((value, index) => {
    const numeric = toNumber(value);
    if (numeric == null) {
      output.push(null);
      return;
    }

    if (index + 1 < period) {
      output.push(null);
      return;
    }

    if (previous == null) {
      const seed = values.slice(index - period + 1, index + 1).map(toNumber).filter((item) => item != null);
      previous = average(seed);
    }

    previous = numeric * smoothing + previous * (1 - smoothing);
    output.push(previous);
  });

  return output;
}

export function macd(values, fastPeriod = DEFAULT_MACD_FAST, slowPeriod = DEFAULT_MACD_SLOW, signalPeriod = DEFAULT_MACD_SIGNAL) {
  const fast = emaSeries(values, fastPeriod);
  const slow = emaSeries(values, slowPeriod);
  const macdLine = values.map((_, index) => {
    const fastValue = fast[index];
    const slowValue = slow[index];
    if (fastValue == null || slowValue == null) return null;
    return fastValue - slowValue;
  });
  const signalLine = emaSeries(macdLine.map((value) => value ?? 0), signalPeriod);

  return {
    macdLine,
    signalLine,
    histogram: macdLine.map((value, index) => {
      const signalValue = signalLine[index];
      if (value == null || signalValue == null) return null;
      return value - signalValue;
    }),
  };
}

export function formatLatest(value, digits = 2) {
  if (value == null || Number.isNaN(Number(value))) return null;
  return Number(value).toFixed(digits);
}

