import { useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { createPattern, getPatternMatches, getPatterns, runPatternBacktest } from '../api/patterns.js';

const DEFAULT_CONDITION = {
  indicator: 'close',
  operator: 'gt',
  value: '0',
  tolerance: '0',
  weight: '1',
  lookback: '1',
};

const DEFAULT_FORM = {
  name: 'Close breakout sequence',
  description: 'Multi-step crypto pattern',
  strictness: 'close',
  minMatchScore: '0.7',
  expectedDirection: 'up',
  expectedDuration: '6',
  conditions: [
    { ...DEFAULT_CONDITION, indicator: 'volume', operator: 'gt', value: '0', lookback: '3' },
    { ...DEFAULT_CONDITION, indicator: 'close', operator: 'crosses_above', value: '0', lookback: '1' },
  ],
};

function toNumber(value, fallback = 0) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

function buildCondition(condition) {
  return {
    indicator: condition.indicator,
    operator: condition.operator,
    value: toNumber(condition.value, 0),
    tolerance: toNumber(condition.tolerance, 0),
    weight: toNumber(condition.weight, 1),
    lookback: Math.max(1, Math.round(toNumber(condition.lookback, 1))),
  };
}

export function PatternStudio({ symbol, interval, onPatternCreated }) {
  const [form, setForm] = useState(DEFAULT_FORM);
  const [selectedPattern, setSelectedPattern] = useState(null);
  const [matches, setMatches] = useState(null);
  const [backtest, setBacktest] = useState(null);
  const [status, setStatus] = useState('Ready');

  const patternsQuery = useQuery({
    queryKey: ['patterns'],
    queryFn: getPatterns,
  });

  const payload = useMemo(() => ({
    name: form.name,
    description: form.description,
    symbol_scope: [symbol],
    interval_scope: [interval],
    strictness: form.strictness,
    min_match_score: toNumber(form.minMatchScore, 0.7),
    conditions: form.conditions.map(buildCondition),
    forecast: {
      expected_direction: form.expectedDirection,
      expected_duration: toNumber(form.expectedDuration, 6),
      plain_text: `${form.name} expects ${form.expectedDirection} movement after the saved sequence appears.`,
    },
  }), [form, interval, symbol]);

  const update = (key, value) => setForm((current) => ({ ...current, [key]: value }));
  const updateCondition = (index, key, value) => setForm((current) => ({
    ...current,
    conditions: current.conditions.map((condition, conditionIndex) => (
      conditionIndex === index ? { ...condition, [key]: value } : condition
    )),
  }));
  const addCondition = () => setForm((current) => ({
    ...current,
    conditions: [...current.conditions, { ...DEFAULT_CONDITION, lookback: String(current.conditions.length + 1) }],
  }));
  const removeCondition = (index) => setForm((current) => ({
    ...current,
    conditions: current.conditions.length <= 1
      ? current.conditions
      : current.conditions.filter((_, conditionIndex) => conditionIndex !== index),
  }));

  const selectSavedPattern = (patternId) => {
    const pattern = (patternsQuery.data ?? []).find((item) => item.id === patternId);
    if (!pattern) return;
    setSelectedPattern(pattern);
    setForm({
      name: pattern.name,
      description: pattern.description || '',
      strictness: pattern.strictness || 'close',
      minMatchScore: String(pattern.min_match_score ?? pattern.minMatchScore ?? 0.7),
      expectedDirection: pattern.forecast?.expected_direction ?? pattern.forecast?.expectedDirection ?? 'neutral',
      expectedDuration: String(pattern.forecast?.expected_duration ?? pattern.forecast?.expectedDuration ?? 6),
      conditions: (pattern.conditions ?? []).map((condition) => ({
        indicator: condition.indicator ?? 'close',
        operator: condition.operator ?? 'gt',
        value: String(condition.value ?? 0),
        tolerance: String(condition.tolerance ?? 0),
        weight: String(condition.weight ?? 1),
        lookback: String(condition.lookback ?? 1),
      })),
    });
    setMatches(null);
    setBacktest(null);
    setStatus(`Loaded ${pattern.name}`);
  };

  const savePattern = async () => {
    setStatus('Saving pattern...');
    const pattern = await createPattern(payload);
    setSelectedPattern(pattern);
    setMatches(null);
    setBacktest(null);
    onPatternCreated?.(pattern);
    await patternsQuery.refetch();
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

      <div className="patternGrid compact">
        <label>Name<input value={form.name} onChange={(event) => update('name', event.target.value)} /></label>
        <label>Description<input value={form.description} onChange={(event) => update('description', event.target.value)} /></label>
        <label>Saved patterns<select value={selectedPattern?.id ?? ''} onChange={(event) => selectSavedPattern(event.target.value)}><option value="">Select saved pattern</option>{(patternsQuery.data ?? []).map((pattern) => <option key={pattern.id} value={pattern.id}>{pattern.name}</option>)}</select></label>
        <label>Strictness<select value={form.strictness} onChange={(event) => update('strictness', event.target.value)}><option value="exact">exact</option><option value="close">close</option><option value="loose">loose</option></select></label>
        <label>Min score<input value={form.minMatchScore} onChange={(event) => update('minMatchScore', event.target.value)} /></label>
        <label>Direction<select value={form.expectedDirection} onChange={(event) => update('expectedDirection', event.target.value)}><option value="up">up</option><option value="down">down</option><option value="neutral">neutral</option></select></label>
      </div>

      <div className="sequenceBuilder">
        <div className="miniHeader">
          <span>Ordered event sequence</span>
          <button type="button" onClick={addCondition}>Add event</button>
        </div>
        {form.conditions.map((condition, index) => (
          <div key={`${index}-${condition.indicator}`} className="conditionRow">
            <span className="stepBadge">Step {index + 1}</span>
            <label>Indicator<input value={condition.indicator} onChange={(event) => updateCondition(index, 'indicator', event.target.value)} /></label>
            <label>Operator<select value={condition.operator} onChange={(event) => updateCondition(index, 'operator', event.target.value)}><option value="gt">gt</option><option value="gte">gte</option><option value="lt">lt</option><option value="lte">lte</option><option value="eq">eq</option><option value="crosses_above">crosses_above</option><option value="crosses_below">crosses_below</option></select></label>
            <label>Value<input value={condition.value} onChange={(event) => updateCondition(index, 'value', event.target.value)} /></label>
            <label>Offset<input value={condition.lookback} onChange={(event) => updateCondition(index, 'lookback', event.target.value)} /></label>
            <label>Weight<input value={condition.weight} onChange={(event) => updateCondition(index, 'weight', event.target.value)} /></label>
            <button type="button" className="textButton" onClick={() => removeCondition(index)} disabled={form.conditions.length <= 1}>Remove</button>
          </div>
        ))}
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
