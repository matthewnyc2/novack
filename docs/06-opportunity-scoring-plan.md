# Opportunity Scoring Plan

## Assigned Model
Opportunity scoring model.

## Goal
Compare followed crypto symbols against Polymarket and Kalshi markets and rank useful opportunities.

## Owned Files/Folders
- `app/services/opportunities.py`
- `app/api/opportunities.py`
- Opportunity scoring tests and fixtures.

Do not edit frontend UI or provider fetch implementation except through stable provider interfaces.

## Dependencies
- `docs/02-binance-provider-plan.md`
- `docs/05-prediction-market-providers-plan.md`

## Implementation Tasks
1. Add symbol alias map:
   - `BTCUSDT`: `bitcoin`, `btc`
   - `ETHUSDT`: `ethereum`, `eth`
   - `SOLUSDT`: `solana`, `sol`
   - `LINKUSDT`: `chainlink`, `link`
   - `AVAXUSDT`: `avalanche`, `avax`
2. Match followed symbols to related prediction markets by title and provider metadata.
3. Compute market metrics:
   - midpoint
   - bid/ask spread
   - liquidity
   - time to close
4. Pull crypto context from Binance ticker and recent candles.
5. Compute overall opportunity score from:
   - tighter spread
   - higher liquidity
   - stronger symbol match
   - meaningful recent crypto move
   - time to close
6. Label opportunity type:
   - `Cross-market spread`
   - `Crypto-context mismatch`
   - `Low-liquidity watch`
   - `True arbitrage`
7. Use `True arbitrage` only when complementary markets produce exact positive math after spread assumptions.
8. Add endpoint:
   - `GET /api/v1/opportunities?symbols=BTCUSDT,ETHUSDT&providers=polymarket,kalshi`

## Acceptance Criteria
- Endpoint returns normalized `Opportunity[]`.
- Opportunities are sorted by descending score.
- Low-liquidity markets are visibly downgraded.
- Exact arbitrage label is not used for loose directional comparisons.
- Errors from one provider do not prevent scoring from another provider when enough data exists.

## Verification
- Unit test exact arbitrage.
- Unit test broad mispricing without arbitrage label.
- Unit test low liquidity downgrade.
- Unit test unmatched market ignored.
- Smoke test:
```text
GET /api/v1/opportunities?symbols=BTCUSDT,ETHUSDT&providers=polymarket,kalshi
```

