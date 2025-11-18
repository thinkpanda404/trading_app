# Data Flow Diagram - Talking Points

## Overview (20 seconds)
"This sequence diagram shows the **temporal flow** of a complete job execution. It illustrates the order of operations, which components communicate with each other, and how data moves through our distributed system from user submission to final results. This is the 'time-lapse view' of our system."

---

## Diagram Type: Sequence Diagram
**Duration: 30 seconds**

**What is a sequence diagram?**
- Shows interactions between components over time
- Time flows from top to bottom
- Each vertical line (lifeline) represents a component
- Arrows show messages/requests between components
- Demonstrates synchronous and asynchronous operations

**Participants (Left to Right):**
1. User - The person submitting the job
2. Streamlit - The web interface
3. Master API - The REST API endpoint
4. Orchestrator - Job coordinator
5. Worker1 - First worker node
6. Worker2 - Second worker node
7. External APIs - Yahoo Finance and FRED

---

## Phase 1: Job Submission (Top)
**Duration: 1 minute**

### Step 1: User → Streamlit
**"Submit Job (Tickers, Macros, Analytics)"**

**What happens:**
- User fills out the Streamlit form:
  - **Tickers**: e.g., "AAPL, MSFT, GOOGL"
  - **Macros**: e.g., "CPIAUCSL, UNRATE" (CPI, Unemployment Rate)
  - **Analytics**: e.g., "rsi, macd, bollinger, volatility"
  - **Date Range**: Start and end dates
- User clicks "Submit Job" button
- Streamlit validates input and prepares request

**Key Point**: User provides all parameters upfront in a single submission

---

### Step 2: Streamlit → Master API
**"POST /api/jobs"**

**What happens:**
- Streamlit sends HTTP POST request to Master API
- Request body includes:
  ```json
  {
    "tickers": ["AAPL", "MSFT", "GOOGL"],
    "macro_series": ["CPIAUCSL", "UNRATE"],
    "analytics": ["rsi", "macd", "bollinger"],
    "start_date": "2023-01-01",
    "end_date": "2024-01-01"
  }
  ```
- Master API receives and validates the request
- Returns HTTP 202 (Accepted) immediately (async processing)

**Key Point**: Master API accepts the job and returns immediately, doesn't wait for completion

---

### Step 3: Master API → Orchestrator
**"submit_job()"**

**What happens:**
- Master API calls orchestrator's `submit_job()` method
- Orchestrator creates a unique job ID
- Orchestrator breaks the job into discrete tasks:
  - Task 1: `fetch_stocks` (tickers: AAPL, MSFT, GOOGL)
  - Task 2: `fetch_macros` (series: CPIAUCSL, UNRATE)
  - Task 3: `compute_analytics` (depends on tasks 1 & 2)

**Key Point**: One user job becomes multiple distributed tasks

---

## Phase 2: Data Fetching (Parallel Execution)
**Duration: 2 minutes**

### Step 4: Orchestrator → Worker1
**"POST /execute (fetch_stocks)"**

**What happens:**
- Orchestrator queries Worker Registry for available workers
- Registry uses round-robin to select Worker1
- Orchestrator creates `TaskPayload`:
  ```json
  {
    "task_id": "task_001",
    "task_type": "fetch_stocks",
    "tickers": ["AAPL", "MSFT", "GOOGL"],
    "start_date": "2023-01-01",
    "end_date": "2024-01-01",
    "interval": "1d"
  }
  ```
- Sends HTTP POST to Worker1's `/execute` endpoint
- Worker1 acknowledges receipt

**Key Point**: Task is dispatched to a specific worker (Worker1 in this example)

---

### Step 5: Worker1 → External APIs
**"Parallel HTTP Requests (ThreadPool)"**

**What happens:**
- Worker1's Task Executor routes to ThreadPoolExecutor
- ThreadPoolExecutor creates multiple threads:
  - Thread 1: Fetch AAPL from Yahoo Finance
  - Thread 2: Fetch MSFT from Yahoo Finance
  - Thread 3: Fetch GOOGL from Yahoo Finance
- All three requests happen **simultaneously** (parallel)
- Each thread waits for its HTTP response
- ThreadPoolExecutor collects all results

**Why Parallel?**
- Sequential fetching would take: 3 × 500ms = 1.5 seconds
- Parallel fetching takes: ~500ms (longest request)
- **3x speedup** for this example

**Key Point**: ThreadPoolExecutor enables concurrent I/O operations

---

### Step 6: External APIs → Worker1
**"Stock Data"**

**What happens:**
- Yahoo Finance API returns OHLCV data for each ticker
- Data includes: Open, High, Low, Close, Volume for each date
- Worker1 receives data in pandas DataFrame format
- Worker1 serializes data to JSON records for transmission

**Data Format**: List of dictionaries (records), one per row

---

### Step 7: Worker1 → Orchestrator
**"TaskResult (stocks)"**

**What happens:**
- Worker1 creates `TaskResult`:
  ```json
  {
    "task_id": "task_001",
    "worker_id": "worker-1.example.com",
    "worker_host": "192.168.1.101:9001",
    "status": "success",
    "data": [...],  // Serialized stock data
    "duration_s": 0.523
  }
  ```
- Sends HTTP response back to Orchestrator
- Orchestrator stores result and marks task as complete

**Key Point**: Result includes worker attribution (which worker processed it)

---

### Step 8: Orchestrator → Worker2
**"POST /execute (fetch_macros)"**

**What happens:**
- While Worker1 was fetching stocks, Orchestrator can dispatch the macro task
- Registry selects Worker2 (round-robin)
- Orchestrator creates task for macro data:
  ```json
  {
    "task_id": "task_002",
    "task_type": "fetch_macros",
    "series": ["CPIAUCSL", "UNRATE"],
    "start_date": "2023-01-01",
    "end_date": "2024-01-01"
  }
  ```
- Dispatches to Worker2

**Key Point**: Tasks can execute in parallel on different workers

---

### Step 9: Worker2 → External APIs
**"Parallel HTTP Requests (ThreadPool)"**

**What happens:**
- Worker2's ThreadPoolExecutor fetches both macro series simultaneously:
  - Thread 1: Fetch CPIAUCSL (CPI) from FRED
  - Thread 2: Fetch UNRATE (Unemployment Rate) from FRED
- Both requests happen in parallel
- Results collected and serialized

**Key Point**: Same parallel pattern, different worker, different data source

---

### Step 10: Worker2 → Orchestrator
**"TaskResult (macros)"**

**What happens:**
- Worker2 returns macro data to Orchestrator
- Orchestrator now has both stock and macro data
- Ready to compute analytics

**Key Point**: All prerequisite data is now available

---

## Phase 3: Analytics Computation
**Duration: 2 minutes**

### Step 11: Orchestrator → Worker1
**"POST /execute (compute_analytics)"**

**What happens:**
- Orchestrator has all required data (stocks + macros)
- Creates analytics task:
  ```json
  {
    "task_id": "task_003",
    "task_type": "compute_analytics",
    "stock_data": [...],  // From task_001
    "macro_data": [...],  // From task_002
    "analytics": ["rsi", "macd", "bollinger", "volatility"]
  }
  ```
- Dispatches to Worker1 (could be any available worker)
- Worker1 receives task

**Key Point**: Analytics computation requires both stock and macro data

---

### Step 12: Worker1 → Worker1 (Internal)
**"ProcessPoolExecutor (RSI, MACD, etc.)"**

**What happens:**
- Worker1's Task Executor routes to ProcessPoolExecutor
- ProcessPoolExecutor creates multiple processes:
  - Process 1: Compute analytics for AAPL (RSI, MACD, Bollinger Bands)
  - Process 2: Compute analytics for MSFT (RSI, MACD, Bollinger Bands)
  - Process 3: Compute analytics for GOOGL (RSI, MACD, Bollinger Bands)
- Each process runs on a separate CPU core
- All computations happen **simultaneously** (true parallelism)
- Processes bypass Python's GIL

**Why Multiprocessing?**
- CPU-intensive calculations (RSI, MACD involve many mathematical operations)
- Threads can't achieve true parallelism due to GIL
- Processes enable utilization of all CPU cores
- **Linear speedup**: 4 cores = ~4x faster than sequential

**Key Point**: ProcessPoolExecutor enables true parallel computation

---

### Step 13: Worker1 → Orchestrator
**"TaskResult (analytics)"**

**What happens:**
- Worker1 completes all analytics computations
- Creates result with metrics:
  ```json
  {
    "task_id": "task_003",
    "worker_id": "worker-1.example.com",
    "status": "success",
    "data": {
      "AAPL": {
        "rsi": 65.3,
        "macd": 2.45,
        "bb_upper": 185.2,
        "volatility_annual": 28.5
      },
      "MSFT": {...},
      "GOOGL": {...}
    },
    "duration_s": 1.234
  }
  ```
- Returns to Orchestrator

**Key Point**: Analytics results include all requested metrics per ticker

---

## Phase 4: Result Aggregation and Return
**Duration: 1 minute**

### Step 14: Orchestrator → Master API
**"AggregatedResult"**

**What happens:**
- Orchestrator aggregates all task results:
  - Stock data from Worker1 (task_001)
  - Macro data from Worker2 (task_002)
  - Analytics from Worker1 (task_003)
- Creates `AggregatedResult`:
  ```json
  {
    "job_id": "job_123",
    "status": "completed",
    "stock_data": {...},
    "macro_data": {...},
    "analytics": {...},
    "worker_journal": [
      {
        "task": "fetch_stocks",
        "worker_id": "worker-1.example.com",
        "worker_host": "192.168.1.101:9001",
        "status": "success",
        "duration_s": 0.523
      },
      {
        "task": "fetch_macros",
        "worker_id": "worker-2.example.com",
        "worker_host": "192.168.1.102:9002",
        "status": "success",
        "duration_s": 0.412
      },
      {
        "task": "compute_analytics",
        "worker_id": "worker-1.example.com",
        "status": "success",
        "duration_s": 1.234
      }
    ]
  }
  ```
- Returns to Master API

**Key Point**: Worker Journal shows which worker processed each task (evidence of distribution)

---

### Step 15: Master API → Streamlit
**"JSON Response"**

**What happens:**
- Master API returns HTTP 200 with JSON body
- Streamlit receives the aggregated result
- Streamlit stores result in session state
- Ready to display to user

**Key Point**: Single response contains all data from distributed execution

---

### Step 16: Streamlit → User
**"Visualizations + Worker Journal"**

**What happens:**
- Streamlit renders:
  - **Dashboard**: Key metrics cards (price, RSI, volatility)
  - **Visualizations**: 
    - Candlestick charts with technical indicators
    - MACD subplots
    - RSI subplots
    - Correlation heatmaps
    - Macro time series plots
  - **Worker Journal**: Table showing task distribution
    - Which worker processed each task
    - Execution time per task
    - Status (success/error)
- User sees complete results with visual evidence of distributed execution

**Key Point**: User sees both results AND proof of distributed processing

---

## Key Insights from This Flow

### 1. Parallelism at Multiple Levels
**Duration: 1 minute**

**Level 1: Task-Level Parallelism**
- `fetch_stocks` and `fetch_macros` can run simultaneously on different workers
- Reduces total job time

**Level 2: Data-Level Parallelism (Threading)**
- Multiple tickers fetched in parallel within a single worker
- Multiple macro series fetched in parallel
- ThreadPoolExecutor enables concurrent I/O

**Level 3: Computation-Level Parallelism (Multiprocessing)**
- Multiple tickers' analytics computed in parallel
- ProcessPoolExecutor utilizes all CPU cores
- True parallelism (bypasses GIL)

**Result**: Maximum utilization of network and CPU resources

---

### 2. Asynchronous Processing
**Duration: 45 seconds**

- User submits job and receives immediate acknowledgment
- Job executes in background
- Results available when ready
- Non-blocking user experience

---

### 3. Worker Attribution
**Duration: 30 seconds**

- Every task result includes worker identification
- Worker Journal provides complete audit trail
- Demonstrates distributed execution to users
- Enables debugging and performance analysis

---

### 4. Dependency Management
**Duration: 30 seconds**

- `compute_analytics` depends on both `fetch_stocks` and `fetch_macros`
- Orchestrator ensures dependencies are met before dispatching
- Sequential task execution when dependencies exist
- Parallel execution when tasks are independent

---

## Performance Characteristics

### Sequential Execution (Hypothetical):
- Fetch stocks: 1.5s
- Fetch macros: 1.0s
- Compute analytics: 3.0s
- **Total: 5.5 seconds**

### Our Distributed Execution:
- Fetch stocks (parallel): 0.5s
- Fetch macros (parallel): 0.4s (overlaps with stocks)
- Compute analytics (parallel): 1.2s (on 4 cores)
- **Total: ~2.1 seconds**

**Speedup: ~2.6x** (and scales with more workers/cores)

---

## Key Takeaways (30 seconds)

1. **Temporal Flow**: Sequence diagram shows order of operations over time
2. **Multiple Parallelism Levels**: Task, data, and computation parallelism
3. **Worker Attribution**: Every task shows which worker processed it
4. **Asynchronous Design**: Non-blocking user experience
5. **Dependency Management**: Orchestrator ensures correct execution order

---

## Demo Points

1. **Show Worker Journal**: Point out the sequence of tasks and workers
2. **Highlight Parallelism**: Show how fetch_stocks and fetch_macros run simultaneously
3. **Explain ThreadPool**: Show multiple tickers fetched in parallel
4. **Explain ProcessPool**: Show analytics computed across CPU cores
5. **Demonstrate Speed**: Compare sequential vs parallel execution times

---

## Common Questions & Answers

**Q: Why does Worker1 handle both fetch_stocks and compute_analytics?**
A: The orchestrator uses round-robin load balancing. Worker1 was selected for both tasks, but they could have gone to different workers. Workers are stateless and can handle any task type.

**Q: What if a worker fails during execution?**
A: The orchestrator can detect timeouts and retry tasks on other workers. Failed tasks are logged in the Worker Journal with error messages.

**Q: Can tasks execute out of order?**
A: Independent tasks (fetch_stocks, fetch_macros) can run in parallel. Dependent tasks (compute_analytics) wait for prerequisites.

**Q: How long does a typical job take?**
A: Depends on number of tickers, date range, and analytics. Typical job: 2-5 seconds with 2-3 workers.

---

## Presentation Flow Recommendation

1. **Overview** (20s): "This sequence diagram shows temporal flow..."
2. **Phase 1: Job Submission** (1 min): Steps 1-3
3. **Phase 2: Data Fetching** (2 min): Steps 4-10, emphasize parallelism
4. **Phase 3: Analytics** (2 min): Steps 11-13, explain multiprocessing
5. **Phase 4: Results** (1 min): Steps 14-16
6. **Key Insights** (2 min): Parallelism levels, async design
7. **Q&A** (2 min): Address questions

**Total time: ~10 minutes**

