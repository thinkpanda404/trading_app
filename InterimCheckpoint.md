## Distributed Financial Analytics Platform – Interim Checkpoint

### 1. Project Description
- Goal: deliver an interactive Streamlit dashboard that unifies equity and macroeconomic time series so students and researchers can run repeatable analytics without hand-wrangling CSVs from Yahoo, FRED, etc.
- Master node hosts Streamlit + orchestration API, decomposes user jobs (tickers, macro series, analytics) into subtasks, and coordinates worker responses.
- Worker nodes fetch data, clean/align it, run CPU-heavy analytics, and stream results back; threading hides I/O latency, multiprocessing saturates local CPU cores.
- Architecture showcases practical distributed systems topics (task brokering, RPC, structured serialization, observability) while remaining approachable for classroom demos and experiments.

### 2. Technical Stack & Components
**Master/Controller Node**
- Hosts Streamlit UI plus FastAPI/Flask gateway.
- Maintains worker registry, splits requests into `fetch_*` / `compute_*` tasks, aggregates results, surfaces provenance (which worker did what) in UI/logs.

**Worker Nodes**
- Python service (FastAPI, Flask, or lightweight RPC listener) that accepts tasks, executes them using local concurrency, returns pandas-friendly payloads (Arrow/JSON/Parquet).
- Emits structured logs: `TaskID • worker host/IP • duration • status`.

**Data & Libraries**
- Sources: Yahoo Finance (`yfinance`), FRED (`fredapi` or HTTP), optional others (AlphaVantage, Quandl) via `requests`/`httpx`.
- Processing: `pandas`, `numpy`, `scipy`, optional `statsmodels`.
- Visualization: `streamlit`, `altair`/`plotly`, `matplotlib`.

**Concurrency Model**
- ThreadPool (or asyncio) on workers for parallel API pulls per ticker/series (I/O-bound).
- ProcessPool for CPU-heavy analytics (rolling stats, factor models, portfolio sims).
- Pattern: fetch concurrently → queue CPU jobs → collate outputs → send upstream.

**Broker / Communication**
- Option A: Redis + RQ/Celery for canonical master→worker queue semantics.
- Option B: Master-directed HTTP RPC with lightweight worker registry (simpler for class).
- Task schema (JSON/msgpack): `{task_id, task_type, params, priority}`; response schema mirrors plus `result_meta`, `data_uri` or inline payload.

**Streamlit Frontend**
- Inputs: tickers (multi-select), date range, macro series, analytics preset.
- Outputs: merged time-series charts, factor/summary tables, worker attribution badges, recent task log pane.
- Optional “System Status” card: active workers, queue depth, last task durations.

### 3. Implementation Plan (Phase-Based)
**Phase 1 – Single-Machine Prototype**
- Build `data_fetch` (Yahoo/FRED wrappers), `analytics` (returns, MA, vol, corr), and `ui` (Streamlit form + basic charts).
- Validate data cleaning/alignment pipeline locally; log execution timeline for baseline.

**Phase 2 – Local Concurrency**
- Introduce threading in fetch layer for multi-ticker/multi-series pulls.
- Add multiprocessing in analytics layer for CPU workloads; capture before/after timing.
- Refactor into `master/`, `worker/`, `common/` packages even if still single process.

**Phase 3 – Distributed Execution**
- Stand up master API (FastAPI) that Streamlit calls; implement task serialization and worker registry.
- Stand up worker service that subscribes/polls for tasks, executes concurrency pipeline, returns serialized DataFrames.
- Demo with 1 master + 2 workers; verify logs show different hostnames/IPs.

**Phase 4 – Live Worker Scaling**
- Add heartbeat/registration endpoint; workers announce themselves at startup.
- Support hot-plugging: launch new worker, master lists it, subsequent tasks load-balance to it (round-robin, least-busy, etc.).
- Document quick-start command for adding a worker during class demo.

**Phase 5 – Polish & Demo Prep**
- Enhance Streamlit UX (instructions panel, error banners, worker attribution chips).
- Add monitoring widgets (recent tasks, worker health).
- Script demo storyline: problem framing → request submission → worker logs → result viz → live worker addition.

### 4. Slide-Ready Bullet Points
- **Problem:** Financial + macro data scattered across APIs; manual wrangling kills repeatability.
- **Solution:** Streamlit dashboard backed by distributed master/worker pipeline that auto-fetches, cleans, and analyzes data.
- **Tech Highlights:** Threaded API fetches, multiprocessing analytics, brokered tasks over Redis/HTTP, pandas/Altair viz.
- **Evidence of Distribution:** Worker logs show host/IP per task; status panel lists active workers and durations; live add-a-worker demo.
- **Roadmap:** Prototype locally → add concurrency → split master/worker → enable live scaling → polish UI + demo script.

### 5. Suggested Package Layout & Key Interfaces
```
trading_app/
├── master/
│   ├── app.py                 # Streamlit entrypoint
│   ├── orchestrator.py        # Task splitter / aggregator
│   └── registry.py            # Worker discovery & health
├── worker/
│   ├── service.py             # FastAPI/Flask worker endpoint
│   ├── fetch.py               # Threaded data acquisition
│   └── analytics.py           # Multiprocess computations
├── common/
│   ├── models.py              # Pydantic dataclasses for tasks/results
│   ├── config.py              # Shared settings (broker URL, API keys)
│   └── serialization.py       # Arrow/Parquet helpers
└── scripts/
    ├── run_master.sh
    └── run_worker.sh
```

Key interfaces (illustrative signatures):
```python
# common/models.py
class TaskPayload(BaseModel):
    task_id: str
    task_type: Literal["fetch_stock", "fetch_macro", "compute_metrics"]
    params: dict

class TaskResult(BaseModel):
    task_id: str
    worker_host: str
    duration_s: float
    status: Literal["success", "error"]
    data_uri: Optional[str]  # or inline payload

# master/orchestrator.py
async def submit_job(job_request: JobRequest) -> AggregatedResult: ...

# worker/service.py
@app.post("/execute")
async def execute_task(task: TaskPayload) -> TaskResult: ...
```

Use this document verbatim (trim as needed) for the Interim Checkpoint deliverable and as scaffolding for subsequent implementation tasks.

