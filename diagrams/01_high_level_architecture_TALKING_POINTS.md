# High-Level Architecture Diagram - Talking Points

## Overview (30 seconds)
"This diagram illustrates our distributed financial analytics platform. We've designed a **master-worker architecture** that enables horizontal scaling, parallel processing, and dynamic worker management. The system processes financial data requests by distributing tasks across multiple worker nodes, each capable of independent execution."

---

## Layer-by-Layer Walkthrough

### 1. Client Layer (Blue - Top)
**Duration: 45 seconds**

**Key Points:**
- **Streamlit Dashboard (Port 8501)**: Our primary user interface
  - Interactive web-based dashboard for submitting jobs
  - Real-time visualizations of stock data and analytics
  - Displays worker journal showing which workers processed tasks
  - Accessible via HTTP link for class-wide access

- **Python Client Script (Optional)**: 
  - Programmatic access to the system
  - Allows classmates to interact with the API directly
  - Demonstrates RESTful API integration
  - Shared on Canvas for independent testing

**Transition:** "Users interact with the client layer, which communicates with our master node..."

---

### 2. Master Node (Green - Center)
**Duration: 2 minutes**

**Components:**

**a) Streamlit App (`master/app.py`)**
- Renders the user interface with global markets support
- Handles user input (tickers, date ranges, analytics options)
- **Market Selection**: Dropdown to load entire market categories (NYSE, East Asia, Commodities)
- **Quick Presets**: One-click presets for "East Asia Markets", "Commodities", "Global Markets Comparison"
- Formats and displays results from the master API
- Provides navigation between Dashboard, Visualizations, and Worker Journal pages
- **Advanced Visualizations**: Market comparison charts, performance heatmaps, regional analysis

**b) FastAPI Master API (Port 8000, `master/api.py`)**
- RESTful API endpoint: `POST /api/jobs`
- Receives job requests from clients
- Returns aggregated results with worker attribution
- Exposes endpoints for worker registration and health monitoring

**c) Orchestrator (`master/orchestrator.py`)**
- **Core responsibility**: Breaks down jobs into discrete tasks
- Task types:
  - `fetch_stocks`: Retrieve stock data from Yahoo Finance (US, international, commodities)
  - `fetch_macros`: Retrieve macroeconomic indicators from FRED
  - `compute_analytics`: Calculate technical indicators (RSI, MACD, Bollinger Bands)
- Manages task lifecycle: submission → dispatch → aggregation
- Handles error recovery and timeout management
- **Scalability**: Can process 100+ tickers across multiple markets simultaneously

**d) Market Data Module (`common/markets.py`)**
- **Centralized market definitions**: Organized by market category
- **NYSE**: 100+ major US stocks
- **East Asian Markets**: Japan, China, South Korea, Taiwan, Hong Kong
- **Commodities**: Precious metals, energy, industrial metals, agriculture, materials
- **Easy access**: Functions to get tickers by market category
- **Extensible**: Easy to add new markets or commodities

**e) Worker Registry (`master/registry.py`)**
- **Dynamic worker management**: Maintains a list of active workers
- **Round-robin load balancing**: Distributes tasks evenly across available workers
- **Health monitoring**: Tracks worker heartbeats (dotted lines in diagram)
- **Automatic cleanup**: Removes unresponsive workers from the pool
- **Scalability**: New workers can join at runtime without code changes

**Transition:** "The master node orchestrates tasks, but the actual work happens on worker nodes..."

---

### 3. Worker Nodes (Orange - Multiple Instances)
**Duration: 2.5 minutes**

**Architecture Pattern:**
- Each worker is an **independent FastAPI service** running on a separate machine
- Workers can be added dynamically during runtime
- All workers are functionally identical (stateless design)

**Worker Node 1 (Port 9001), Worker Node 2 (Port 9002), Worker Node N (Port 900N)**
- Represent different physical machines or processes
- Each worker can handle any task type
- Demonstrates **horizontal scaling**: more workers = more throughput

**Internal Worker Components:**

**a) Worker API (`worker/service.py`)**
- FastAPI service that receives task requests from master
- Endpoint: `POST /execute` accepts `TaskPayload`
- Registers with master on startup via `POST /api/workers/register`
- Sends periodic heartbeats to maintain registration
- Uses `asyncio.to_thread()` to prevent blocking the event loop

**b) Fetch Module (`worker/fetch.py`) - ThreadPoolExecutor**
- **I/O-bound operations**: Network calls to external APIs
- Uses `ThreadPoolExecutor` to fetch multiple tickers/series in parallel
- Handles Yahoo Finance API calls for stock data
- Handles FRED API calls for macroeconomic indicators
- **Why threading?** Network I/O involves waiting, so threads allow concurrent requests without blocking

**c) Analytics Module (`worker/analytics.py`) - ProcessPoolExecutor**
- **CPU-bound operations**: Mathematical computations
- Uses `ProcessPoolExecutor` to compute analytics across all CPU cores
- Calculates: RSI, MACD, Bollinger Bands, volatility, correlation matrices
- **Why multiprocessing?** Bypasses Python's GIL, enabling true parallelism for CPU-intensive work

**Key Design Decision:**
- **Separation of concerns**: I/O operations (threading) vs CPU operations (multiprocessing)
- **Optimal resource utilization**: Threads for waiting, processes for computing

**Transition:** "Workers fetch data from external APIs and compute analytics..."

---

### 4. External APIs (Red - Bottom)
**Duration: 45 seconds**

**Yahoo Finance API:**
- **Comprehensive data source** for:
  - **US Markets**: NYSE, NASDAQ (100+ major stocks)
  - **International Markets**: Japan (.T), China (.SS, .SZ), South Korea (.KS), Taiwan (.TW), Hong Kong (.HK)
  - **Market Indices**: Nikkei (^N225), KOSPI (^KS11), Hang Seng (^HSI), etc.
  - **Commodities**: Gold (GC=F), Oil (CL=F), Copper (HG=F), Corn (ZC=F), etc.
- Historical stock/commodity price data (OHLCV)
- Multiple tickers fetched in parallel per worker
- Handles rate limiting and error recovery
- **Global coverage**: Supports tickers from multiple exchanges worldwide

**FRED API (Federal Reserve Economic Data):**
- Source for macroeconomic indicators (CPI, unemployment rate, GDP, etc.)
- Requires API key (configurable via environment variable)
- Parallel fetching of multiple series

**Data Flow:**
- Workers make parallel HTTP requests (shown as "Parallel HTTP" arrows)
- Data is returned, serialized, and sent back to master
- Master aggregates results from all workers
- **Multi-market support**: Can fetch data from US, Asian, European markets and commodities simultaneously

---

## Key Communication Patterns

### 1. Request Flow (Solid Arrows)
**Duration: 1 minute**

**User → Master → Worker:**
1. User submits job via Streamlit dashboard
2. Streamlit sends `POST /api/jobs` to Master API
3. Master API forwards to Orchestrator
4. Orchestrator queries Worker Registry for available workers
5. Registry uses round-robin to select next worker
6. Orchestrator dispatches task via `POST /execute` to selected worker
7. Worker executes task (fetch or compute)
8. Worker returns `TaskResult` to Orchestrator
9. Orchestrator aggregates all results
10. Master API returns `AggregatedResult` to Streamlit
11. Streamlit displays visualizations and worker journal

**Key Point:** Tasks are distributed across workers, enabling parallel execution

---

### 2. Heartbeat Mechanism (Dotted Arrows)
**Duration: 45 seconds**

**Worker → Registry:**
- Workers send periodic heartbeats to the registry
- Indicates worker is alive and available
- Registry tracks last heartbeat timestamp
- Workers that miss heartbeats are automatically removed
- **Fault tolerance**: System adapts to worker failures

**Registration Flow:**
- Worker starts up and immediately registers with master
- Provides: worker_id (hostname), host, port
- Master adds worker to active pool
- Worker becomes immediately available for task distribution

---

## Distributed Computing Features Demonstrated

### 1. Horizontal Scaling
- **Add workers without code changes**: Just set `MASTER_URL` environment variable
- **Live demonstration**: Instructor's machine can join as Worker N during presentation
- **Automatic load balancing**: Round-robin ensures even distribution

### 2. Parallel Execution
- **Task-level parallelism**: Different tasks (fetch_stocks, fetch_macros, compute_analytics) can run on different workers simultaneously
- **Data-level parallelism**: Multiple tickers fetched in parallel within a single worker
- **Computation-level parallelism**: Analytics computed across all CPU cores

### 3. Fault Tolerance
- **Worker failure handling**: Registry removes dead workers automatically
- **Task retry capability**: Master can reassign failed tasks to other workers
- **Graceful degradation**: System continues operating with fewer workers

### 4. Observability
- **Worker Journal**: Every task result includes worker attribution (hostname, IP, port)
- **Logging**: Master and worker logs show task distribution
- **User-visible evidence**: Dashboard displays which worker processed each task

---

## Color Coding Legend

- **Blue (Client Layer)**: User-facing components
- **Green (Master Node)**: Orchestration and coordination
- **Orange (Worker Nodes)**: Task execution and computation
- **Red (External APIs)**: Third-party data sources

---

## Key Takeaways (30 seconds)

1. **Distributed Architecture**: Master-worker pattern enables scaling across multiple machines
2. **Global Market Support**: Handles 100+ tickers across NYSE, international markets, and commodities
3. **Concurrency at Multiple Levels**: Threading for I/O, multiprocessing for CPU, async for coordination
4. **Dynamic Scalability**: Workers can join/leave at runtime with minimal configuration
5. **Complete Observability**: Every task is attributed to a specific worker, visible to users
6. **Advanced Analytics**: Market comparison charts, regional performance, correlation matrices
7. **Production-Ready Design**: Fault tolerance, error handling, and health monitoring built-in

---

## Demo Points to Highlight

1. **Show Worker Journal**: Point out how each task shows worker hostname/IP
2. **Add Worker Live**: Demonstrate adding a new worker during presentation
3. **Parallel Execution**: Show how multiple tickers are processed simultaneously
4. **Load Balancing**: Submit multiple jobs and show tasks distributed across workers
5. **Heartbeat Monitoring**: Show master logs displaying worker registrations

---

## Common Questions & Answers

**Q: Why not use a message queue like RabbitMQ?**
A: For this project, HTTP-based communication is simpler and demonstrates RESTful principles. A message queue would add complexity without significant benefit for our use case.

**Q: What happens if the master node fails?**
A: The master is a single point of failure in this design. In production, you'd add master redundancy (e.g., leader election). For our demonstration, this shows the master-worker pattern clearly.

**Q: How do you handle network partitions?**
A: Workers that stop sending heartbeats are removed from the registry. Tasks in-flight may timeout and be retried on other workers.

**Q: Why separate ThreadPoolExecutor and ProcessPoolExecutor?**
A: Python's GIL prevents true parallelism with threads for CPU-bound work. Threads are perfect for I/O (network waits), while processes enable true parallelism for computations.

---

## Presentation Flow Recommendation

1. **Start with overview** (30s): "This is our distributed system..."
2. **Walk top to bottom** (5-6 min): Client → Master → Workers → External APIs
3. **Explain communication patterns** (2 min): Request flow and heartbeats
4. **Highlight distributed features** (2 min): Scaling, parallelism, fault tolerance
5. **Live demo** (3-4 min): Show worker journal, add worker, submit job
6. **Q&A** (2-3 min): Address questions using talking points above

**Total time: ~15 minutes**

