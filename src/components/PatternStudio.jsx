import { useMemo, useState } from 'react';
import { createPattern, getPatternMatches, runPatternBacktest } from '../api/patterns.js';

const DEFAULT_FORM = {
  name: 'Close breakout',
  indicator: 'close',
  operator: 'gt',
  value: '0',
  strictness: 'close',
  minMatchScore: '0.7',
  expectedDirection: 'up',
  expectedDuration: '6',
};

function toNumber(value, fallback = 0) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

export function PatternStudio({ symbol, interval, onPatternCreated }) {
  const [form, setForm] = useState(DEFAULT_FORM);
  const [selectedPattern, setSelectedPattern] = useState(null);
  const [matches, setMatches] = useState(null);
  const [backtest, setBacktest] = useState(null);
  const [status, setStatus] = useState('Ready');

  const payload = useMemo(() => ({
    name: form.name,
    symbol_scope: [symbol],
    interval_scope: [interval],
    strictness: form.strictness,
    min_match_score: toNumber(form.minMatchScore, 0.7),

    conditions: [{
      indicator: form.indicator,
      operator: form.operator,
      value: toNumber(form.value, 0),
      tolerance: 0,
      weight: 1,
      lookback: 1,
    }],
    forecast: {
      expected_direction: form.expectedDirection,
      expected_duration: toNumber(form.expectedDuration, 6),
      plain_text: `${form.name} expects ${form.expectedDirection} movement.`,
    },
  }), [form, interval, symbol]);

  const update = (key, value) => setForm((current) => ({ ...current, [key]: value }));

  const savePattern = async () => {
    setStatus('Saving pattern...');
    const pattern = await createPattern(payload);
    setSelectedPattern(pattern);
    setMatches(null);
    setBacktest(null);
    onPatternCreated?.(pattern);
    setStatus('Pattern saved');
  };

  const analyzePattern = async () => {
    if (!selectedPattern) return;
    setStatus('Finding matches...');
    const matchPayload = await getPatternMatches({ patternId: selectedPattern.id, symbol, interval });
    setMatches(matchPayload.matches || []);

    setStatus(`Found ${matchPayload.matches?.length || 0} matches`);
  };

  const backtestPattern = async () => {
    if (!selectedPattern) return;
    setStatus('Running backtest...');
    const result = await runPatternBacktest({ patternId: selectedPattern.id, symbol, interval });
    setBacktest(result);
    setStatus('Backtest complete');
  };

  return (
    <section className="patternStudio">
      <div className="panelHeader"><h2>Pattern Studio</h2><p>{status}</p></div>

      <div className="patternGrid">
        <label>Name<input value={form.name} onChange={(event) => update('name', event.target.value)} /></label>
        <label>Indicator<input value={form.indicator} onChange={(event) => update('indicator', event.target.value)} /></label>
        <label>Operator<select value={form.operator} onChange={(event) => update('operator', event.target.value)}><option value="gt">gt</option><option value="gte">gte</option><option value="lt">lt</option><option value="lte">lte</option></select></label>
        <label>Value<input value={form.value} onChange={(event) => update('value', event.target.value)} /></label>
        <label>Strictness<select value={form.strictness} onChange={(event) => update('strictness', event.target.value)}><option value="exact">exact</option><option value="close">close</option><option value="loose">loose</option></select></label>
        <label>Direction<select value={form.expectedDirection} onChange={(event) => update('expectedDirection', event.target.value)}><option value="up">up</option><option value="down">down</option><option value="neutral">neutral</option></select></label>
      </div>

      <div className="patternActions">
        <button type="button" onClick={savePattern}>Save pattern</button>
        <button type="button" onClick={analyzePattern} disabled={!selectedPattern}>Find matches</button>
        <button type="button" onClick={backtestPattern} disabled={!selectedPattern}>Backtest</button>
      </div>
      {selectedPattern ? <div className="patternResult"><strong>Selected:</strong> {selectedPattern.name}</div> : null}
      {matches ? <div className="patternResult"><strong>Matches:</strong> {matches.length}</div> : null}
      {backtest ? <div className="patternResult"><strong>PnL:</strong> ${backtest.total_pnl} ({backtest.total_pnl_percent}%) across {backtest.trade_count} trades</div> : null}
    </section>
  );
}
