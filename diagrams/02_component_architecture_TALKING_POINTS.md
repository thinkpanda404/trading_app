# Detailed Component Architecture - Talking Points

## Overview (20 seconds)
"This diagram zooms into the internal components of our master and worker nodes. It shows how responsibilities are divided within each node and how they communicate with each other. This is the 'inside view' of our distributed system."

---

## Master Node Components (Left Side - Green/Blue)
**Duration: 2.5 minutes**

### Component Flow (Left to Right):

**1. Streamlit UI (Blue)**
- **Role**: User interface layer
- **Responsibilities**:
  - Renders interactive web dashboard
  - Collects user input (tickers, date ranges, analytics options)
  - Displays results with visualizations
  - Shows worker journal with task attribution
- **Technology**: Streamlit framework (Python)
- **Port**: 8501 (accessible via HTTP)

**2. FastAPI Endpoints (Green)**
- **Role**: RESTful API gateway
- **Responsibilities**:
  - Receives HTTP requests from Streamlit UI
  - Validates incoming job requests
  - Routes requests to appropriate handlers
  - Returns JSON responses with aggregated results
- **Key Endpoint**: `POST /api/jobs`
- **Technology**: FastAPI (async Python web framework)
- **Port**: 8000

**3. Orchestrator (Green)**
- **Role**: Job coordinator and task splitter
- **Responsibilities**:
  - Breaks down user jobs into discrete tasks
  - Manages task lifecycle (submission → execution → aggregation)
  - Coordinates task dispatch to workers
  - Aggregates results from multiple workers
  - Handles error recovery and timeouts
- **Key Method**: `submit_job()` - main entry point
- **Task Types Created**:
  - `fetch_stocks`: Get stock data for multiple tickers
  - `fetch_macros`: Get macroeconomic indicators
  - `compute_analytics`: Calculate technical indicators

**4. Task Dispatcher (Green)**
- **Role**: Routes tasks to appropriate workers
- **Responsibilities**:
  - Selects which worker should handle each task
  - Manages task-to-worker mapping
  - Handles task retries on failure
  - Tracks task status and completion
- **Integration**: Works closely with Worker Registry to select workers

**5. Worker Registry (Green)**
- **Role**: Worker directory and health monitor
- **Responsibilities**:
  - Maintains list of active workers
  - Tracks worker metadata (hostname, IP, port, last heartbeat)
  - Removes stale/unresponsive workers
  - Provides worker selection interface to dispatcher
- **Key Features**:
  - Dynamic registration: Workers join at runtime
  - Health monitoring: Tracks heartbeats (dotted line in diagram)
  - Automatic cleanup: Removes dead workers

**6. Load Balancer - Round-Robin (Green)**
- **Role**: Distributes tasks evenly across workers
- **Responsibilities**:
  - Implements round-robin selection algorithm
  - Ensures fair task distribution
  - Selects next available worker for each task
- **Algorithm**: Simple rotation through worker list
- **Benefit**: Prevents any single worker from being overloaded

**Key Design Pattern**: **Chain of Responsibility**
- Each component has a specific role
- Data flows sequentially through the chain
- Enables separation of concerns and testability

---

## Worker Node Components (Right Side - Orange/Blue)
**Duration: 2.5 minutes**

### Component Flow (Top to Bottom):

**1. FastAPI Worker Service (Orange)**
- **Role**: Task execution endpoint
- **Responsibilities**:
  - Receives task requests from master via HTTP POST
  - Endpoint: `POST /execute` accepts `TaskPayload`
  - Registers with master on startup
  - Sends periodic heartbeats to maintain registration
  - Returns `TaskResult` with execution details
- **Technology**: FastAPI with async/await
- **Key Feature**: Uses `asyncio.to_thread()` to prevent blocking

**2. Task Executor (Orange)**
- **Role**: Routes tasks to appropriate execution engine
- **Responsibilities**:
  - Determines task type (fetch vs compute)
  - Routes to ThreadPoolExecutor for I/O-bound tasks
  - Routes to ProcessPoolExecutor for CPU-bound tasks
  - Manages task execution lifecycle
  - Handles errors and timeouts

**3. ThreadPoolExecutor (Blue - I/O-Bound)**
- **Role**: Parallel I/O operations
- **Responsibilities**:
  - Executes data fetching tasks
  - Manages pool of worker threads
  - Handles concurrent HTTP requests to external APIs
- **Use Cases**:
  - Fetching multiple stock tickers from Yahoo Finance
  - Fetching multiple macro indicators from FRED
- **Why Threading?**
  - Network I/O involves waiting for responses
  - Threads allow concurrent requests without blocking
  - Python's GIL doesn't matter for I/O (threads release GIL during I/O waits)
- **Performance**: Reduces total fetch time from sequential to parallel

**4. ProcessPoolExecutor (Orange - CPU-Bound)**
- **Role**: Parallel CPU-intensive computations
- **Responsibilities**:
  - Executes analytics computation tasks
  - Manages pool of worker processes
  - Distributes computations across all CPU cores
- **Use Cases**:
  - Computing RSI (Relative Strength Index)
  - Computing MACD (Moving Average Convergence Divergence)
  - Computing Bollinger Bands
  - Calculating volatility and correlation matrices
- **Why Multiprocessing?**
  - CPU-bound work requires true parallelism
  - Python's GIL prevents threads from running Python code simultaneously
  - Processes bypass GIL, enabling true parallelism
  - Utilizes all available CPU cores
- **Performance**: Linear speedup with number of CPU cores

**5. Data Fetching Module (Blue)**
- **Role**: External API integration
- **Responsibilities**:
  - Interfaces with Yahoo Finance API
  - Interfaces with FRED API
  - Handles API rate limiting
  - Implements error recovery and retries
  - Serializes data for transmission
- **Technology**: `yfinance` library, `fredapi` library, `httpx` for HTTP

**6. Analytics Engine (Orange)**
- **Role**: Financial calculations
- **Responsibilities**:
  - Computes technical indicators (RSI, MACD, Bollinger Bands)
  - Calculates volatility metrics
  - Generates correlation matrices
  - Performs statistical analysis
- **Technology**: NumPy, Pandas for numerical computations
- **Output**: Structured metrics dictionary per ticker

**Key Design Pattern**: **Strategy Pattern**
- Different execution strategies (threading vs multiprocessing) for different task types
- Allows optimal resource utilization based on task characteristics

---

## Communication Patterns

### 1. Task Dispatch (Solid Arrow: A6 → B1)
**Duration: 45 seconds**

**Flow:**
1. Load Balancer selects next worker (round-robin)
2. Task Dispatcher creates HTTP POST request
3. Request sent to Worker's `/execute` endpoint
4. Includes `TaskPayload` with task type, parameters, and task ID

**Protocol**: HTTP POST with JSON payload
**Format**: `TaskPayload` model (Pydantic)
**Timeout**: 120 seconds per task

---

### 2. Result Return (Solid Arrow: B1 → A3)
**Duration: 30 seconds**

**Flow:**
1. Worker completes task execution
2. Returns `TaskResult` with:
   - Task ID (for correlation)
   - Worker ID (hostname/IP)
   - Status (success/error)
   - Data payload (serialized DataFrame or metrics)
   - Duration (execution time)
   - Error message (if failed)
3. Orchestrator receives result
4. Aggregates results from all tasks
5. Returns `AggregatedResult` to FastAPI endpoints

**Protocol**: HTTP response with JSON
**Format**: `TaskResult` model (Pydantic)

---

### 3. Heartbeat (Dotted Arrow: B1 → A5)
**Duration: 45 seconds**

**Flow:**
1. Worker sends periodic heartbeat to Registry
2. Heartbeat includes: worker_id, timestamp
3. Registry updates last_seen timestamp
4. Registry checks for stale workers (no heartbeat in 30 seconds)
5. Stale workers automatically removed from active pool

**Purpose**: Health monitoring and fault detection
**Frequency**: Every 10 seconds
**Protocol**: HTTP POST to `/api/workers/heartbeat`
**Benefit**: System adapts to worker failures automatically

---

## Key Design Decisions

### 1. Separation of I/O and CPU Operations
**Why?**
- Different concurrency models for different workloads
- Threading optimal for I/O (network waits)
- Multiprocessing optimal for CPU (true parallelism)
- Maximizes resource utilization

### 2. Async/Await in Worker Service
**Why?**
- Prevents blocking FastAPI event loop
- Allows handling multiple requests concurrently
- Uses `asyncio.to_thread()` to wrap blocking calls
- Maintains responsiveness

### 3. Round-Robin Load Balancing
**Why?**
- Simple and predictable
- Ensures fair distribution
- No complex state management needed
- Works well for homogeneous workers

### 4. Component Separation
**Why?**
- Single Responsibility Principle
- Easier to test individual components
- Enables independent scaling
- Clear separation of concerns

---

## Performance Characteristics

### Master Node:
- **Low CPU usage**: Mostly coordination and routing
- **Memory**: Stores worker registry (minimal)
- **Network**: Manages HTTP connections to workers

### Worker Node:
- **High CPU usage**: During analytics computation (ProcessPool)
- **High I/O**: During data fetching (ThreadPool)
- **Memory**: Stores fetched data temporarily
- **Network**: Multiple concurrent HTTP requests

---

## Scalability Implications

### Master Node:
- Can handle many concurrent job requests
- Worker registry scales to hundreds of workers
- Bottleneck: Single master (could add redundancy in production)

### Worker Node:
- Horizontal scaling: Add more workers for more throughput
- Vertical scaling: More CPU cores = faster analytics
- Stateless design: Workers can be added/removed dynamically

---

## Key Takeaways (30 seconds)

1. **Clear Component Boundaries**: Each component has a single, well-defined responsibility
2. **Optimal Concurrency**: Threading for I/O, multiprocessing for CPU
3. **Loose Coupling**: Components communicate via well-defined interfaces
4. **Scalable Design**: Workers can be added without changing master components
5. **Observable System**: Heartbeats and task attribution provide visibility

---

## Demo Points

1. **Show Component Logs**: Point out logs from different components
2. **Explain Task Routing**: Show how tasks flow through components
3. **Highlight Concurrency**: Show parallel execution in ThreadPool and ProcessPool
4. **Demonstrate Load Balancing**: Show tasks distributed across workers

---

## Common Questions & Answers

**Q: Why not use a single executor for both I/O and CPU tasks?**
A: Python's GIL prevents threads from achieving true parallelism for CPU-bound work. By separating I/O (threads) and CPU (processes), we optimize for each workload type.

**Q: What happens if the Task Dispatcher fails?**
A: The dispatcher is part of the orchestrator. If it fails, the entire job fails. In production, you'd add retry logic and potentially queue tasks.

**Q: How does the Load Balancer handle worker failures?**
A: The Registry removes failed workers, and the Load Balancer only selects from active workers. Failed tasks can be retried on other workers.

**Q: Can a worker handle both fetch and compute tasks?**
A: Yes! Workers are stateless and can handle any task type. The master routes tasks based on availability, not worker specialization.

---

## Presentation Flow Recommendation

1. **Overview** (20s): "This shows the internal components..."
2. **Master Components** (2.5 min): Walk through left side, explain each component
3. **Worker Components** (2.5 min): Walk through right side, explain threading vs multiprocessing
4. **Communication** (2 min): Explain the three types of arrows
5. **Design Decisions** (1.5 min): Why we made these choices
6. **Q&A** (2 min): Address questions

**Total time: ~11 minutes**

