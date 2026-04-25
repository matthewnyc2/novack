# Worklog

## 2026-04-23
Change: Reviewed NOVACK against the web-dashboard atomic task plan.

Files: PRD.md, docs/atomic_task_review.md, docs/pattern_model_spec.md

Rationale: The repo had working market data, prediction-market, indicator, and opportunity-dashboard features but lacked a controlling PRD and pattern-model spec.

Commands: `python -m pytest -q`, `npm run build`

## 2026-04-24
Change: Implemented the first pattern system slice.

Files: app/models/patterns.py, app/services/pattern_store.py, app/services/pattern_matching.py, app/services/pattern_backtesting.py, app/api/patterns.py, app/api/v1.py, app/models/__init__.py, src/api/patterns.js, src/components/PatternStudio.jsx, src/main.jsx, src/styles.css, tests/test_patterns.py

Rationale: Added pattern contracts, saved pattern storage, pattern API routes, match detection, simple backtesting, and a dashboard Pattern Studio in the requested order.

Commands: `python -m pytest -q`, `npm run build`

## 2026-04-24
Change: Replaced temporary in-memory pattern storage with SQLite persistence.

Files: app/core/config.py, app/services/pattern_store.py, app/api/patterns.py, tests/test_patterns.py, .gitignore

Rationale: Step 2 required persisted pattern storage while keeping the existing pattern API contract unchanged.

Commands: `python -m pytest -q`, `npm run build`

## 2026-04-24
Change: Added the first incremental modular architecture layer.

Files: core/types.py, core/bus.py, core/exporters.py, core/config.py, core/registry.py, providers/polymarket/module.py, providers/tradingview/module.py, tests/test_core_contracts.py, tests/test_polymarket_normalizer.py, tests/test_exporters.py, tests/test_registry_and_tradingview.py, PRD.md

Rationale: Created a core MarketData contract, provider bus, Polymarket normalizer, exporters, registry/config, and TradingView compatibility wrapper without moving existing app files or changing app startup.

Commands: `python -m pytest -q`, smoke import command for `core.registry`, `npm run build`

## 2026-04-24
Change: Verified Kalshi registry integration and added the initial processor package shell.

Files: tests/test_registry_and_tradingview.py, processors/__init__.py, processors/patterns/__init__.py, processors/signals/__init__.py, tests/test_processor_packages.py, MESSAGEBOARD/FLAGS/registry_tradingview.rowan.flag, MESSAGEBOARD/FLAGS/processors.rowan.flag, MESSAGEBOARD/MSG_ROWAN_TO_ALL_TAKEOVER_UPDATE_2026-04-24_05-16.md, MESSAGEBOARD/Rowan.md

Rationale: The repo baseline had one failing registry smoke test because Kalshi had been enabled but the test still expected only Polymarket and TradingView. After restoring the green baseline, Rowan Task 3.1 created importable processor package shells without moving existing app files or changing behavior.

Commands: `python -m pytest -q`, registry smoke via `echo ... | python -`, `npm run build`

## 2026-04-24
Change: Fixed the Prediction Markets tab data source.

Files: src/api/marketData.js, src/main.jsx

Rationale: The frontend helper only unwrapped `data` and `items`, while the FastAPI routes return `markets` and `opportunities`. The Prediction Markets tab was also reading opportunity-scoring rows instead of raw provider market rows, which made provider data disappear from that tab.

Commands: `npm run build`, app-browser verification against `http://127.0.0.1:5173/`

## 2026-04-24
Change: Refocused the app toward platform-first prediction-market research and ordered pattern creation.

Files: src/api/marketData.js, src/main.jsx, src/components/PredictionMarketBrowser.jsx, src/components/PatternStudio.jsx, src/styles.css, app/services/pattern_matching.py, tests/test_patterns.py, docs/frontend-tab-responsibilities.md, docs/novack-product-plan.md, MESSAGEBOARD/FLAGS/product_focus.rowan.flag

Rationale: Matt clarified that NOVACK should prioritize clear platform-first prediction-market odds, specific bet search, same-bet review across Polymarket and Kalshi, crypto-related prediction markets, named multi-step crypto patterns, backtesting, pattern-vs-odds divergence, read-only operation, and future paper trading/AI assistance.

Commands: `python -m pytest tests\test_patterns.py -q`, `npm run build`, `python -m pytest -q` (blocked by active Aurora validation failure in `tests/test_registry_contracts.py`)

## 2026-04-24
Change: Added tutorial guide panels and fixed the React runtime import.

Files: src/main.jsx, src/components/PredictionMarketBrowser.jsx, src/styles.css, docs/novack-product-plan.md, MESSAGEBOARD/FLAGS/frontend_tutorials.rowan.flag

Rationale: Matt asked for clear visuals and tutorials for every section. The app also had duplicate/missing React hook import state during the continuation, so the import was corrected while adding the guide layer.

Commands: `python -m pytest tests\test_patterns.py -q`, `npm run build`, `python -m pytest -q` (still blocked by Aurora-owned `ProviderRegistry.get_provider()` validation failure)

## 2026-04-24
Change: Made Data Sources show route-level provider counts and source caveats.

Files: src/main.jsx, src/styles.css, docs/novack-product-plan.md, MESSAGEBOARD/Rowan.md, MESSAGEBOARD/FLAGS/frontend_sources.rowan.flag

Rationale: Polymarket and Kalshi can both return data while one provider has inactive, unpriced, or zero-liquidity rows. The Data Sources tab now makes those conditions visible instead of presenting only a generic ready/error state, and it includes the planned FreeCryptoAPI, unified prediction API, and historical odds store placeholders.

Commands: `npm run build`

## 2026-04-24
Change: Fixed Aurora registry validation test and restored full green baseline.

Files: tests/test_registry_contracts.py, MESSAGEBOARD/FLAGS/validation.aurora.flag, worklog.md

Rationale: The validation test expected a nonexistent `ProviderRegistry.get_provider()` method. The actual registry API uses `ProviderRegistry.run(name)`, so the test was corrected without changing app code.

Commands: `python -m pytest tests\test_registry_contracts.py tests\test_import_boundaries.py -q`, `python -m pytest -q`, `npm run build`
