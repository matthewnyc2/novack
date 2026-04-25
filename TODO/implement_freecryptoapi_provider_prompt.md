# Prompt: Implement FreeCryptoAPI as a secondary market-data provider

Use this prompt later to implement FreeCryptoAPI into the NOVACK dashboard.

## Role
You are working inside the existing NOVACK repo on Windows using cmd.exe only.

Project path:

```cmd
C:\Users\matt\Dropbox\projects\NOVACK
```

Do not use PowerShell.

Use Desktop Commander for file operations.

Follow TDD: red, green, refactor.

## Goal
Add FreeCryptoAPI as a secondary/enrichment data source.

Do not replace Binance as the primary candle source.

Use FreeCryptoAPI to cross-check and enrich NOVACK with external indicator data.

Start with Bollinger Bands first.

Then leave clean extension points for more endpoints later.

## Source documentation
Use the FreeCryptoAPI docs:

```text
https://freecryptoapi.com/documentation/
```

The docs load an OpenAPI YAML file:

```text
https://freecryptoapi.com/documentation/fca116.yaml
```

Important endpoint for the first implementation:

```text
GET https://api.freecryptoapi.com/v1/getBollinger
```

The OpenAPI docs describe `/getBollinger` as returning daily Bollinger Bands with squeeze and expansion detection.

## Product requirement
NOVACK should support multiple crypto data sources.

The dashboard must continue to use Binance for primary raw candle data.

FreeCryptoAPI should act as Source 2.

The app should compare internal Bollinger calculations against FreeCryptoAPI Bollinger data.

The UI should show when both sources agree or disagree.

The user should be able to inspect the difference clearly.

## Current repo context
The repo already has:

- FastAPI backend
- React/Vite frontend
- Binance provider
- Polymarket provider
- Kalshi provider
- prediction-market routes
- opportunity routes
- pattern routes
- SQLite persistence for saved patterns
- Pattern Studio UI
- tests that currently pass

Relevant existing files:

```text
app/core/config.py
app/core/http.py
app/models/contracts.py
app/providers/binance.py
app/api/market_data.py
app/api/patterns.py
src/api/marketData.js
src/lib/indicatorMath.js
src/components/IndicatorChart.jsx
src/components/PatternStudio.jsx
tests/test_binance_provider.py
tests/test_patterns.py
```

## Implementation order

### Step 1: Inspect current repo
Open the files listed above.

Confirm the current API patterns before editing.

Run the existing verification commands:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m pytest -q
npm run build
```

Do not proceed until the current baseline passes.

### Step 2: Add config
Update:

```text
app/core/config.py
```

Add:

```text
FREECRYPTOAPI_BASE_URL=https://api.freecryptoapi.com/v1
FREECRYPTOAPI_API_KEY=
```

Expose these as:

```python
freecryptoapi_base_url: str
freecryptoapi_api_key: str | None
```

Do not hardcode secrets.

Do not commit `.env`.

### Step 3: Add backend models
Add models for external Bollinger data.

Prefer a new file if clean:

```text
app/models/freecryptoapi.py
```

Suggested models:

```python
FreeCryptoBollingerPoint
FreeCryptoBollingerLatest
FreeCryptoBollingerResponse
BollingerComparisonPoint
BollingerComparisonResponse
```

The normalized response should not mirror FreeCryptoAPI blindly.

Normalize fields into stable internal names.

Include raw payload only if useful for debugging.

Use strict Pydantic models where possible.

### Step 4: Add provider adapter
Create:

```text
app/providers/freecryptoapi.py
```

The provider should:

- use existing HTTP helper patterns from `app/core/http.py`
- include provider name `freecryptoapi`
- pass Bearer token when an API key exists
- fail with structured provider errors
- normalize `/getBollinger` into internal models

Provider method:

```python
async def get_bollinger(self, symbol: str, days: int = 90, period: int = 20, std_dev: float = 2.0) -> FreeCryptoBollingerResponse:
    ...
```

Symbol handling:

- NOVACK symbols may be `BTCUSDT`.
- FreeCryptoAPI appears to use base symbols like `BTC`.
- Add a helper that maps `BTCUSDT` to `BTC`.
- Keep the mapping explicit and tested.

### Step 5: Write tests first
Create:

```text
tests/test_freecryptoapi_provider.py
```

Tests must cover:

- symbol normalization from `BTCUSDT` to `BTC`
- Bollinger payload normalization
- missing API key still builds request without crashing
- provider error handling

Use fixtures.

Create fixture folder if needed:

```text
tests/fixtures/freecryptoapi/
```

### Step 6: Add comparison service
Create:

```text
app/services/bollinger_comparison.py
```

This service should compare:

- NOVACK internal Bollinger calculation from Binance candles
- FreeCryptoAPI Bollinger output

The service should return:

- symbol
- interval or period
- internal latest band values
- external latest band values
- absolute differences
- percent differences
- agreement label
- source timestamps when available

Agreement labels:

```text
agree
minor_difference
major_difference
external_unavailable
internal_unavailable
```

Keep the comparison deterministic.

Do not use AI for numeric comparison.

### Step 7: Add API endpoint
Add a route such as:

```text
GET /api/v1/indicator-comparison/bollinger
```

Query params:

```text
symbol=BTCUSDT
interval=1d
days=90
period=20
std_dev=2.0
```

The endpoint should:

- call Binance for candles
- calculate internal Bollinger values
- call FreeCryptoAPI for external Bollinger values
- return comparison output
- return partial results if FreeCryptoAPI fails

Do not crash the dashboard because the enrichment source is unavailable.

### Step 8: Add frontend API helper
Update or add:

```text
src/api/indicatorComparison.js
```

Function:

```javascript
getBollingerComparison({ symbol, interval, days, period, stdDev })
```

### Step 9: Add frontend UI
Add a compact source comparison panel.

Possible file:

```text
src/components/BollingerSourceComparison.jsx
```

Show:

- internal source: Binance candles + NOVACK calculation
- external source: FreeCryptoAPI
- upper band comparison
- middle band comparison
- lower band comparison
- bandwidth comparison when available
- signal comparison when available
- agreement label
- provider error if present

Place the panel in the dashboard inspector near Pattern Studio or Indicator Controls.

The panel must not block the main chart.

### Step 10: Update docs
Update:

```text
PRD.md
worklog.md
```

Add a short note that FreeCryptoAPI is a secondary enrichment source.

Explain that Binance remains the primary source for raw candles.

### Step 11: Verify
Run:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m pytest -q
npm run build
```

Both must pass before reporting completion.

Clean generated cache changes before final status.

Do not commit node_modules cache, dist, Python cache, local DB files, or `.env`.
 the frontend clean and read-only.
- Do not execute trades.
- Do not expose API keys in frontend code.
- Do not hardcode secrets.
- Do not remove existing providers.
- Do not change existing API response shapes unless tests are updated.
- Keep provider-specific code isolated inside provider modules.

## Suggested backend file changes
Expected additions:

```text
app/providers/freecryptoapi.py
app/models/freecryptoapi.py
app/services/bollinger_comparison.py
app/api/indicator_comparison.py
tests/test_freecryptoapi_provider.py
tests/test_bollinger_comparison.py
```

Expected updates:

```text
app/core/config.py
app/api/v1.py
app/models/__init__.py
PRD.md
worklog.md
```

## Suggested frontend file changes
Expected additions:

```text
src/api/indicatorComparison.js
src/components/BollingerSourceComparison.jsx
```

Expected updates:

```text
src/main.jsx
src/styles.css
```

## API key handling
Use environment variables only.

Recommended `.env` entry:

```text
FREECRYPTOAPI_API_KEY=replace_with_real_key
```

The `.env` file is already ignored.

The frontend must never receive this key.

The backend should attach it as an Authorization Bearer token only when making provider requests.
