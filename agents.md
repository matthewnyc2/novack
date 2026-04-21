**`agents.md`** — TradingView Pattern Analyzer  
*Stack: Python (agents), FastAPI (API/orchestration), Supabase (data + realtime), React (UI)*

---

## 1. System Architecture

```
TradingView (Web) ← Playwright —┐
                                ├→ FastAPI (Agent Host) ↔ Supabase (Postgres + Realtime) ↔ React
User Commands (React) ——————————┘
```

- **React:** Watchlists, chart viewer, signal dashboard. Subscribes to Supabase Realtime for instant alerts.
- **FastAPI:** Agent orchestration layer. Exposes REST endpoints and WebSocket streams. Dispatches background jobs.
- **Supabase:** Stores raw OHLCV, detected patterns, signal history, chart snapshots (Storage), and user preferences. Realtime broadcasts new signals to React.
- **Python Agents:** Run as async services within FastAPI (or via Celery/ARQ workers for heavy vision tasks).

---

## 2. Agent Registry

| Agent | Core Job | Python Stack | FastAPI Role |
|-------|----------|--------------|--------------|
| **Chart Scout** | Capture TradingView screenshots & DOM data | `playwright`, `Pillow`, `httpx` | Background task endpoint |
| **Pattern Analyst** | Detect classical/harmonic/candlestick patterns | `openai` (GPT-4o Vision), `cv2`, custom TA | Async service call |
| **Confluence Engine** | Validate patterns with indicators | `pandas`, `pandas-ta`, `numpy` | Data validation step |
| **Signal Engineer** | Build trade plans (entry, SL, TP, R:R) | Pydantic models, calculation utils | Response formatter |
| **Alert Dispatcher** | Persist & push approved signals | `supabase-py`, WebSocket manager | Event emitter |
| **Orchestrator** | Route tasks, handle failures, aggregate outputs | `langgraph` / `CrewAI` (optional) or plain async/await | Request handler |

---

## 3. Agent Specifications

### 3.1 Chart Scout
**Goal:** Retrieve clean chart images and structured OHLCV from TradingView.

**Inputs:** `symbol`, `interval`, `chart_layout_url`  
**Outputs:** `snapshot_png` (bytes), `ohlcv_json`, `timestamp`

**Implementation Notes:**
- Runs headless Playwright against TradingView public/embed charts or user-shared layouts.
- Uploads snapshot to **Supabase Storage** (`chart-snapshots/{uuid}.png`).
- Returns public URL + raw data to FastAPI context.

**FastAPI Integration:**
```python
@app.post("/scan")
async def scan(req: ScanRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(chart_scout.run, req.symbol, req.interval)
```

---

### 3.2 Pattern Analyst
**Goal:** Identify patterns from chart snapshots and OHLCV.

**Inputs:** `snapshot_url`, `ohlcv_json`, `timeframe`  
**Outputs:** `detected_patterns[]` with `{pattern_type, direction, confidence, key_points}`

**Implementation Notes:**
- **Primary:** GPT-4o Vision or Claude 3.5 Sonnet with a structured prompt returning JSON.
- **Secondary:** OpenCV classical detection for trendlines/support/resistance as fallback/enhancement.
- Must return normalized coordinates (0-1) so React can overlay SVG annotations.

**Prompt Guardrails:**
- Only return patterns with ≥ 60% visual confidence.
- Include failure reason if chart is too noisy.

---

### 3.3 Confluence Engine
**Goal:** Reduce false positives using indicator math.

**Inputs:** `ohlcv_json`, `detected_patterns[]`  
**Outputs:** `validated_signals[]` with `{pattern, confirmation_score, indicators}`

**Implementation Notes:**
- Uses `pandas-ta` or `tulipy` to compute RSI, MACD, Volume SMA, ATR, Bollinger Bands.
- Scoring matrix example:
  - Pattern + Volume spike → +20 pts
  - RSI divergence → +25 pts
  - Against 200 EMA trend → −15 pts
- Drops patterns scoring below threshold (e.g., < 50).

---

### 3.4 Signal Engineer
**Goal:** Transform validated patterns into complete trade setups.

**Inputs:** `validated_signals[]`, `user_risk_profile` (from Supabase)  
**Outputs:** `trade_plans[]`

**Schema:**
```json
{
  "pattern": "bull_flag",
  "direction": "long",
  "entry": [45000.50, 45120.00],
  "stop_loss": 44500.00,
  "targets": [46000.00, 47000.00],
  "risk_reward": "1:2.4",
  "position_size_hint": "2%",
  "invalidation_conditions": ["4h close below 44400"]
}
```

**Implementation Notes:**
- Calculates position sizing based on user account data fetched from Supabase.
- Uses measured move rules and Fibonacci extensions for target projection.

---

### 3.5 Alert Dispatcher
**Goal:** Persist signals and notify the frontend in real time.

**Inputs:** `trade_plans[]`, `user_id`  
**Outputs:** DB rows + Realtime broadcast

**Supabase Operations:**
1. Insert into `signals` table.
2. Insert metadata into `pattern_events` table.
3. Broadcast to `user_id` channel via Supabase Realtime.

**React Subscription:**
```javascript
supabase.channel('user_signals')
  .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'signals' }, callback)
  .subscribe()
```

---

### 3.6 Orchestrator (FastAPI Router)
**Goal:** Coordinate the pipeline end-to-end.

**Flow:**
1. Receive `POST /api/v1/analyze` with `{symbol, interval}`.
2. Call **Chart Scout** → get snapshot + OHLCV.
3. Parallel if possible: **Pattern Analyst** (vision) + **Confluence Engine** (math).
4. Pass merged results to **Signal Engineer**.
5. Hand off to **Alert Dispatcher** if `trade_plans` exist.
6. Return `202 Accepted` immediately with `job_id`; React polls `/jobs/{job_id}` or listens to Realtime.

**Resilience:**
- Each agent has a 30s timeout.
- Failed vision analysis falls back to pure indicator-based pattern detection.
- Errors logged to Supabase `agent_logs` table for observability.

---

## 4. Data Flow

```
React POST /analyze
    ↓
FastAPI Orchestrator
    ↓
[Chart Scout] → Supabase Storage (png)
    ↓
[Pattern Analyst] ← reads png url
[Confluence Engine] ← reads OHLCV from Scout
    ↓
[Signal Engineer] ← merges both
    ↓
[Alert Dispatcher] → Supabase Postgres + Realtime
    ↓
React UI updates automatically
```

---

## 5. Supabase Schema (Agent-Relevant Tables)

| Table | Purpose | Agent Owner |
|-------|---------|-------------|
| `watchlists` | User symbols & intervals to monitor | Orchestrator reads |
| `chart_snapshots` | Metadata + Storage path for PNGs | Chart Scout writes |
| `raw_ohlcv` | Cached price data | Chart Scout writes |
| `detected_patterns` | Pre-validation pattern output | Pattern Analyst writes |
| `signals` | Final trade-ready signals | Signal Engineer writes, Dispatcher triggers |
| `agent_logs` | Errors, latency, agent decisions | All agents write |
| `user_profiles` | Risk %, default exchange | Signal Engineer reads |

---

## 6. React ↔ Agent Contract

React does **not** talk to agents directly. It talks to FastAPI and listens to Supabase.

**Key Endpoints:**
- `POST /api/v1/scan` — Trigger manual scan.
- `GET /api/v1/signals?symbol=BTCUSDT` — Historical signals.
- `GET /api/v1/patterns/active` — Currently forming patterns.

**Realtime Channels:**
- `public:signals` — New trade setups.
- `public:pattern_events` — Pattern status updates (forming → confirmed → invalidated).

---

## 7. Environment & Dependencies

```txt
fastapi
uvicorn[standard]
python-multipart
supabase-py
playwright
openai
anthropic
pandas
pandas-ta
pillow
pydantic
httpx
# optional: celery + redis for distributed scout workers
```

---

**Next Steps to Implement:**
1. Build `Chart Scout` Playwright service and `/scan` endpoint.
2. Define Pydantic models for inter-agent data contracts.
3. Set up Supabase Storage bucket + RLS policies for snapshots.
4. Implement the Orchestrator as an async FastAPI dependency chain or LangGraph graph.
