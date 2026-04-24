# Pattern Model Spec

## Purpose
A pattern represents a user-defined market setup that can be detected in candle and indicator data.

## Version 1 pattern fields
- `id`: stable pattern identifier
- `name`: user-facing name
- `description`: plain-English description
- `symbol_scope`: symbols the pattern applies to
- `interval_scope`: intervals the pattern applies to
- `strictness`: required match level
- `conditions`: point-in-time or sequence rules
- `forecast`: optional prediction attached to the pattern
- `created_at`: creation timestamp
- `updated_at`: update timestamp

## Condition types
- Indicator condition at one candle.
- Indicator condition across a window.
- Price action condition across a window.
- Volume condition across a window.
- Prediction-market condition across a window.

## Match strictness
- `exact`: all required conditions match.
- `close`: required conditions match within configured tolerance.
- `loose`: enough weighted conditions match to exceed the threshold.

## Match result fields
- `pattern_id`
- `symbol`
- `interval`
- `start_time`
- `trigger_time`
- `confirmation_time`
- `invalidation_time`
- `end_time`
- `match_accuracy`
- `match_label`

## Forecast fields
- expected direction
- expected magnitude
- expected duration
- expected slowdown point
- invalidation point
- confidence
- reason
- plain text explanation

## Outcome judging
A forecast is judged by whether the implied trade would have made money.

The UI must support percent return and dollar PnL views.

## Related patterns
Related patterns must show both a combined score and separate score components.
