# Prediction Market Providers Plan

## Assigned Model
Prediction-market provider model.

## Goal
Add read-only Polymarket and Kalshi market data providers and normalize them into a common shape.

## Owned Files/Folders
- `app/providers/polymarket.py`
- `app/providers/kalshi.py`
- `app/api/prediction_markets.py`
- Prediction-market provider tests and fixtures.

Do not implement opportunity scoring or frontend UI.

## Dependencies
- `docs/01-backend-core-plan.md`

## Implementation Tasks
1. Implement Polymarket read-only provider.
2. Implement Kalshi read-only provider.
3. Support query search for crypto-related markets.
4. Normalize provider payloads into `PredictionMarket`.
5. Add provider filter support:
   - `polymarket`
   - `kalshi`
   - both
6. Add endpoint:
   - `GET /api/v1/prediction-markets?query=bitcoin&providers=polymarket,kalshi`
7. Include external market URL when available.
8. Return partial results if one provider fails and the other succeeds.
9. Return structured provider errors for failures.

## Acceptance Criteria
- Polymarket markets normalize into `PredictionMarket[]`.
- Kalshi markets normalize into `PredictionMarket[]`.
- Endpoint can query one or both providers.
- Provider failure does not crash the whole endpoint when another provider succeeds.

## Verification
- Unit test normalization from saved provider payloads.
- Smoke test:
```text
GET /api/v1/prediction-markets?query=bitcoin&providers=polymarket,kalshi
```

