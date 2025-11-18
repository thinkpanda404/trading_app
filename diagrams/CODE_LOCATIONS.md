# Code Locations for Component Architecture Diagram

This document maps each component in the Component Architecture diagram to the exact code locations you can screenshot.

---

## Master Node Components

### 1. Streamlit UI (`master/app.py`)
**Diagram Component**: A1[Streamlit UI]

**Key Code Sections**:

**Job Submission (Lines 147-170)**
```python
def trigger_job() -> Optional[Dict]:
    if not workers:
        st.error("Cannot submit job without active workers.")
        return None
    if not tickers:
        st.error("Select at least one ticker.")
        return None
    payload = {
        "tickers": tickers,
        "macro_series": macros,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "analytics": analytics,
    }
    with st.spinner("Dispatching tasks to workers..."):
        try:
            resp = requests.post(f"{MASTER_API}/api/jobs", json=payload, timeout=120)
            resp.raise_for_status()
            result = resp.json()
            st.session_state["last_result"] = result
            return result
        except Exception as exc:
            st.exception(exc)
            return None
```

**HTTP Request to Master API (Line 163)**
```python
resp = requests.post(f"{MASTER_API}/api/jobs", json=payload, timeout=120)
```

---

### 2. FastAPI Endpoints (`master/api.py`)
**Diagram Component**: A2[FastAPI Endpoints]

**Key Code Sections**:

**Job Endpoint (Lines 44-51)**
```python
@app.post("/api/jobs")
async def create_job(job: JobRequest):
    try:
        result = await submit_job(job)
        return result
    except RuntimeError as exc:
        logger.exception("Job submission failed")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
```

**Worker Registration Endpoint (Lines 25-28)**
```python
@app.post("/api/workers/register")
def register_worker(worker: WorkerRegistration):
    info = registry.register(worker)
    return info
```

**Heartbeat Endpoint (Lines 31-36)**
```python
@app.post("/api/workers/{worker_id}/heartbeat")
def worker_heartbeat(worker_id: str):
    info = registry.heartbeat(worker_id)
    if info is None:
        raise HTTPException(status_code=404, detail="Worker not found")
    return info
```

---

### 3. Orchestrator (`master/orchestrator.py`)
**Diagram Component**: A3[Orchestrator]

**Key Code Sections**:

**Main Job Submission Function (Lines 42-99)**
```python
async def submit_job(request: JobRequest) -> AggregatedResult:
    workers = registry.list_workers()
    if not workers:
        raise RuntimeError("No workers registered. Start a worker service first.")

    journal: List[TaskResult] = []
    stock_bundle: Dict[str, List[Dict]] = {}
    macro_bundle: Dict[str, List[Dict]] = {}

    # Dispatch stock fetching
    if request.tickers:
        stock_params = {
            "tickers": request.tickers,
            "start_date": request.start_date.isoformat(),
            "end_date": request.end_date.isoformat(),
            "interval": "1d",
        }
        stock_task = await _dispatch("fetch_stocks", stock_params)
        journal.append(stock_task)
        # ... (rest of function)
```

**Task Dispatch Function (Lines 33-39)**
```python
async def _dispatch(task_type: str, params: Dict) -> TaskResult:
    worker = registry.pick_worker()
    if worker is None:
        raise RuntimeError("No workers available")
    payload = TaskPayload(task_id=str(uuid.uuid4()), task_type=task_type, params=params)
    result = await _post_task(worker.host, worker.port, payload)
    return result
```

---

### 4. Task Dispatcher (`master/orchestrator.py`)
**Diagram Component**: A4[Task Dispatcher]

**Key Code Sections**:

**Task Posting to Worker (Lines 17-30)**
```python
async def _post_task(worker_host: str, worker_port: int, payload: TaskPayload) -> TaskResult:
    url = f"http://{worker_host}:{worker_port}/execute"
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(url, json=payload.model_dump())
            response.raise_for_status()
            data = response.json()
            return TaskResult(**data)
    except httpx.HTTPError as exc:
        logger.error("HTTP error posting task to %s: %s", url, exc)
        raise RuntimeError(f"Worker communication failed: {exc}") from exc
    except Exception as exc:
        logger.exception("Unexpected error posting task to %s", url)
        raise RuntimeError(f"Task dispatch failed: {exc}") from exc
```

**HTTP POST to Worker (Line 21)**
```python
response = await client.post(url, json=payload.model_dump())
```

---

### 5. Worker Registry (`master/registry.py`)
**Diagram Component**: A5[Worker Registry]

**Key Code Sections**:

**Worker Registration (Lines 20-25)**
```python
def register(self, registration: WorkerRegistration) -> WorkerInfo:
    with self._lock:
        worker = WorkerInfo(**registration.model_dump(), last_heartbeat=time.time())
        self._workers[registration.worker_id] = worker
        logger.info("Registered worker %s (%s:%s)", registration.worker_id, registration.host, registration.port)
        return worker
```

**Heartbeat Update (Lines 27-32)**
```python
def heartbeat(self, worker_id: str) -> Optional[WorkerInfo]:
    with self._lock:
        worker = self._workers.get(worker_id)
        if worker:
            worker.last_heartbeat = time.time()
        return worker
```

**List Workers with Cleanup (Lines 34-41)**
```python
def list_workers(self) -> List[WorkerInfo]:
    with self._lock:
        now = time.time()
        expired = [wid for wid, info in self._workers.items() if now - info.last_heartbeat > self._heartbeat_timeout]
        for wid in expired:
            logger.warning("Removing stale worker %s", wid)
            self._workers.pop(wid)
        return list(self._workers.values())
```

---

### 6. Load Balancer - Round-Robin (`master/registry.py`)
**Diagram Component**: A6[Load Balancer<br/>Round-Robin]

**Key Code Sections**:

**Round-Robin Worker Selection (Lines 43-50)**
```python
def pick_worker(self) -> Optional[WorkerInfo]:
    workers = self.list_workers()
    if not workers:
        return None
    with self._lock:
        worker = workers[self._rr_counter % len(workers)]
        self._rr_counter += 1
        return worker
```

**Round-Robin Logic (Lines 48-49)**
```python
worker = workers[self._rr_counter % len(workers)]
self._rr_counter += 1
```

---

## Worker Node Components

### 1. FastAPI Worker Service (`worker/service.py`)
**Diagram Component**: B1[FastAPI Worker Service]

**Key Code Sections**:

**Worker Registration on Startup (Lines 27-37)**
```python
async def _register_with_master():
    payload = WorkerRegistration(
        worker_id=WORKER_ID,
        host=WORKER_HOST,
        port=WORKER_PORT,
        capabilities=["fetch", "analytics"],
    )
    async with httpx.AsyncClient(timeout=5) as client:
        resp = await client.post(f"{settings.master_url}/api/workers/register", json=payload.model_dump())
        resp.raise_for_status()
    logger.info("Registered with master at %s as %s", settings.master_url, WORKER_ID)
```

**Heartbeat Loop (Lines 40-48)**
```python
async def _heartbeat_loop():
    await asyncio.sleep(2)
    while True:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                await client.post(f"{settings.master_url}/api/workers/{WORKER_ID}/heartbeat")
        except Exception as exc:
            logger.warning("Heartbeat failed: %s", exc)
        await asyncio.sleep(20)
```

**Task Execution Endpoint (Lines 89-118)**
```python
@app.post("/execute")
async def execute_task(task: TaskPayload):
    started_at = time.perf_counter()
    try:
        if task.task_type == "fetch_stocks":
            tickers = task.params["tickers"]
            start_date = task.params["start_date"]
            end_date = task.params["end_date"]
            interval = task.params.get("interval", "1d")
            # Run blocking I/O in thread pool
            data = await asyncio.to_thread(fetch_stocks_bundle, tickers, start_date, end_date, interval)
            return _success_response(task, data, started_at)
        # ... (other task types)
```

---

### 2. Task Executor (`worker/service.py`)
**Diagram Component**: B2[Task Executor]

**Key Code Sections**:

**Task Routing Logic (Lines 93-114)**
```python
if task.task_type == "fetch_stocks":
    # Routes to ThreadPoolExecutor (I/O-bound)
    data = await asyncio.to_thread(fetch_stocks_bundle, tickers, start_date, end_date, interval)
    return _success_response(task, data, started_at)
if task.task_type == "fetch_macros":
    # Routes to ThreadPoolExecutor (I/O-bound)
    data = await asyncio.to_thread(fetch_macro_bundle, series, start_date, end_date)
    return _success_response(task, data, started_at)
if task.task_type == "compute_analytics":
    # Routes to ProcessPoolExecutor (CPU-bound)
    data = await asyncio.to_thread(compute_analytics, stock_data, macro_data, analytics)
    return _success_response(task, data, started_at)
```

**Success Response (Lines 66-74)**
```python
def _success_response(task: TaskPayload, data: Optional[Union[Dict, list]], started_at: float) -> TaskResult:
    return TaskResult(
        task_id=task.task_id,
        worker_id=WORKER_ID,
        worker_host=f"{WORKER_HOST}:{WORKER_PORT}",
        status="success",
        duration_s=time.perf_counter() - started_at,
        data=data,
    )
```

---

### 3. ThreadPoolExecutor - I/O-Bound (`worker/fetch.py`)
**Diagram Component**: B3[ThreadPoolExecutor<br/>I/O-Bound]

**Key Code Sections**:

**Stock Fetching with ThreadPool (Lines 56-70)**
```python
def fetch_stocks_bundle(tickers: List[str], start_date: str, end_date: str, interval: str = "1d") -> Dict[str, List[Dict]]:
    logger.info("Fetching stocks %s", tickers)
    results: Dict[str, List[Dict]] = {}
    with ThreadPoolExecutor(max_workers=min(len(tickers), settings.max_workers)) as executor:
        futures = {
            executor.submit(_fetch_single_ticker, ticker, start_date, end_date, interval): ticker for ticker in tickers
        }
        for future, ticker in futures.items():
            try:
                records = future.result()
                results[ticker] = records
            except Exception as exc:
                logger.exception("Failed to fetch %s", ticker)
                raise RuntimeError(f"Failed to fetch {ticker}: {exc}") from exc
    return results
```

**ThreadPoolExecutor Creation (Line 59)**
```python
with ThreadPoolExecutor(max_workers=min(len(tickers), settings.max_workers)) as executor:
```

**Parallel Submission (Lines 60-62)**
```python
futures = {
    executor.submit(_fetch_single_ticker, ticker, start_date, end_date, interval): ticker for ticker in tickers
}
```

**Macro Fetching with ThreadPool (Lines 93-104)**
```python
def fetch_macro_bundle(series: List[str], start_date: str, end_date: str) -> Dict[str, List[Dict]]:
    logger.info("Fetching macro series %s", series)
    results: Dict[str, List[Dict]] = {}
    with ThreadPoolExecutor(max_workers=min(len(series), settings.max_workers)) as executor:
        futures = {executor.submit(_fetch_macro_series, s, start_date, end_date): s for s in series}
        for future, series_id in futures.items():
            try:
                results[series_id] = future.result()
            except Exception as exc:
                logger.exception("Failed to fetch macro %s", series_id)
                raise RuntimeError(f"Failed to fetch macro {series_id}: {exc}") from exc
    return results
```

---

### 4. ProcessPoolExecutor - CPU-Bound (`worker/analytics.py`)
**Diagram Component**: B4[ProcessPoolExecutor<br/>CPU-Bound]

**Key Code Sections**:

**Analytics Computation with ProcessPool (Lines 114-145)**
```python
def compute_analytics(stock_data: Dict[str, List[Dict]], macro_data: Dict[str, List[Dict]], analytics: List[str]) -> Dict:
    logger.info("Computing analytics for %d tickers", len(stock_data))
    per_ticker: Dict[str, Dict] = {}
    with ProcessPoolExecutor(max_workers=settings.max_workers) as executor:
        futures = executor.map(_compute_for_ticker, [(ticker, records, analytics) for ticker, records in stock_data.items()])
        for ticker, metrics in futures:
            per_ticker[ticker] = metrics
    # ... (correlation and macro summary)
    return {"per_ticker": per_ticker, "correlations": correlations, "macro_summary": macro_summary}
```

**ProcessPoolExecutor Creation (Line 117)**
```python
with ProcessPoolExecutor(max_workers=settings.max_workers) as executor:
```

**Parallel Map Execution (Line 118)**
```python
futures = executor.map(_compute_for_ticker, [(ticker, records, analytics) for ticker, records in stock_data.items()])
```

---

### 5. Data Fetching - Yahoo/FRED (`worker/fetch.py`)
**Diagram Component**: B5[Data Fetching<br/>Yahoo/FRED]

**Key Code Sections**:

**Single Ticker Fetch (Lines 43-53)**
```python
def _fetch_single_ticker(ticker: str, start_date: str, end_date: str, interval: str) -> Dict:
    try:
        frame = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False, auto_adjust=False)
        if frame.empty or "Close" not in frame.columns:
            raise ValueError("No Close data returned")
        frame = frame.rename_axis("index")
        frame["Ticker"] = ticker
        return frame_to_records(frame)
    except Exception as exc:
        logger.error("Failed to fetch %s from Yahoo (%s). Falling back to synthetic data.", ticker, exc)
        return _synthesize_stock(ticker, start_date, end_date, interval)
```

**Yahoo Finance API Call (Line 45)**
```python
frame = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False, auto_adjust=False)
```

**Macro Series Fetch (Lines 84-90)**
```python
def _fetch_macro_series(series_id: str, start_date: str, end_date: str) -> List[Dict]:
    if fred_client is None:
        return _synthesize_macro(series_id, start_date, end_date)
    series = fred_client.get_series(series_id, observation_start=start_date, observation_end=end_date)
    frame = series.to_frame(name=series_id)
    frame = frame.rename_axis("index")
    return frame_to_records(frame)
```

**FRED API Call (Line 87)**
```python
series = fred_client.get_series(series_id, observation_start=start_date, observation_end=end_date)
```

---

### 6. Analytics Engine - RSI/MACD/etc (`worker/analytics.py`)
**Diagram Component**: B6[Analytics Engine<br/>RSI/MACD/etc]

**Key Code Sections**:

**RSI Computation (Lines 17-26)**
```python
def _compute_rsi(prices: pd.Series, period: int = 14) -> float:
    """Compute Relative Strength Index"""
    if len(prices) < period + 1:
        return 50.0
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not rsi.empty else 50.0
```

**MACD Computation (Lines 29-42)**
```python
def _compute_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, float]:
    """Compute MACD (Moving Average Convergence Divergence)"""
    if len(prices) < slow + signal:
        return {"macd": 0.0, "signal": 0.0, "histogram": 0.0}
    ema_fast = prices.ewm(span=fast, adjust=False).mean()
    ema_slow = prices.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return {
        "macd": float(macd_line.iloc[-1]),
        "signal": float(signal_line.iloc[-1]),
        "histogram": float(histogram.iloc[-1]),
    }
```

**Bollinger Bands Computation (Lines 45-56)**
```python
def _compute_bollinger_bands(prices: pd.Series, period: int = 20, std_dev: float = 2.0) -> Dict[str, float]:
    """Compute Bollinger Bands"""
    if len(prices) < period:
        ma = prices.mean()
        return {"upper": float(ma), "middle": float(ma), "lower": float(ma)}
    ma = prices.rolling(window=period).mean()
    std = prices.rolling(window=period).std()
    return {
        "upper": float((ma + std_dev * std).iloc[-1]),
        "middle": float(ma.iloc[-1]),
        "lower": float((ma - std_dev * std).iloc[-1]),
    }
```

**Per-Ticker Analytics (Lines 59-111)**
```python
def _compute_for_ticker(args: Tuple[str, List[Dict], List[str]]) -> Tuple[str, Dict]:
    ticker, records, analytics = args
    frame = records_to_frame(records)
    metrics: Dict[str, float] = {}
    # ... (computes all metrics: RSI, MACD, Bollinger, volatility, etc.)
    if "rsi" in analytics:
        metrics["rsi"] = _compute_rsi(close)
    if "macd" in analytics:
        macd_data = _compute_macd(close)
        metrics.update(macd_data)
    if "bollinger" in analytics:
        bb_data = _compute_bollinger_bands(close)
        metrics.update({f"bb_{k}": v for k, v in bb_data.items()})
    # ...
    return ticker, metrics
```

---

## Communication Patterns

### HTTP POST from Master to Worker
**Location**: `master/orchestrator.py` Lines 17-30
**Shows**: Task dispatch via HTTP POST

### TaskResult Return from Worker to Master
**Location**: `worker/service.py` Lines 66-74
**Shows**: TaskResult with worker attribution

### Heartbeat from Worker to Registry
**Location**: `worker/service.py` Lines 40-48
**Shows**: Periodic heartbeat loop

---

## Quick Reference: File → Component Mapping

| Component | File | Key Lines |
|-----------|------|----------|
| Streamlit UI | `master/app.py` | 147-170 (trigger_job) |
| FastAPI Endpoints | `master/api.py` | 44-51 (create_job) |
| Orchestrator | `master/orchestrator.py` | 42-99 (submit_job) |
| Task Dispatcher | `master/orchestrator.py` | 17-30 (_post_task) |
| Worker Registry | `master/registry.py` | 20-25 (register) |
| Load Balancer | `master/registry.py` | 43-50 (pick_worker) |
| Worker Service | `worker/service.py` | 89-118 (execute_task) |
| Task Executor | `worker/service.py` | 93-114 (task routing) |
| ThreadPoolExecutor | `worker/fetch.py` | 56-70 (fetch_stocks_bundle) |
| ProcessPoolExecutor | `worker/analytics.py` | 114-145 (compute_analytics) |
| Data Fetching | `worker/fetch.py` | 43-53 (_fetch_single_ticker) |
| Analytics Engine | `worker/analytics.py` | 17-56 (RSI, MACD, Bollinger) |

---

## Screenshot Tips

1. **Include function signatures** - Shows the component's interface
2. **Show key logic** - The actual implementation that demonstrates the component's role
3. **Highlight executor usage** - ThreadPoolExecutor/ProcessPoolExecutor lines
4. **Show HTTP calls** - Demonstrates communication between components
5. **Include comments** - Code comments explain the "why"

