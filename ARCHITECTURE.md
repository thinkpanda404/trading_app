# System Architecture

## High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Streamlit Dashboard<br/>Port 8501]
        CLIENT[Python Client Script<br/>Optional]
    end
    
    subgraph "Master Node"
        STREAMLIT[Streamlit App<br/>master/app.py<br/>Global Markets UI]
        API[FastAPI Master API<br/>Port 8000<br/>master/api.py]
        ORCH[Orchestrator<br/>master/orchestrator.py]
        REG[Worker Registry<br/>master/registry.py]
        MARKETS[Market Data<br/>common/markets.py<br/>NYSE, Asia, Commodities]
    end
    
    subgraph "Worker Node 1"
        W1_API[Worker API<br/>Port 9001<br/>worker/service.py]
        W1_FETCH[Fetch Module<br/>ThreadPoolExecutor<br/>worker/fetch.py]
        W1_ANALYTICS[Analytics Module<br/>ProcessPoolExecutor<br/>worker/analytics.py]
    end
    
    subgraph "Worker Node 2"
        W2_API[Worker API<br/>Port 9002<br/>worker/service.py]
        W2_FETCH[Fetch Module<br/>ThreadPoolExecutor<br/>worker/fetch.py]
        W2_ANALYTICS[Analytics Module<br/>ProcessPoolExecutor<br/>worker/analytics.py]
    end
    
    subgraph "Worker Node N"
        WN_API[Worker API<br/>Port 900N<br/>worker/service.py]
        WN_FETCH[Fetch Module<br/>ThreadPoolExecutor<br/>worker/fetch.py]
        WN_ANALYTICS[Analytics Module<br/>ProcessPoolExecutor<br/>worker/analytics.py]
    end
    
    subgraph "External APIs"
        YAHOO[Yahoo Finance API<br/>NYSE, NASDAQ, International<br/>Commodities, Indices]
        FRED[FRED API<br/>Macroeconomic Data]
    end
    
    UI --> STREAMLIT
    CLIENT --> API
    STREAMLIT --> MARKETS
    STREAMLIT --> API
    API --> ORCH
    ORCH --> REG
    REG -->|Round-Robin| W1_API
    REG -->|Round-Robin| W2_API
    REG -->|Round-Robin| WN_API
    
    W1_API -->|Async Task Dispatch| W1_FETCH
    W1_API -->|Async Task Dispatch| W1_ANALYTICS
    W2_API -->|Async Task Dispatch| W2_FETCH
    W2_API -->|Async Task Dispatch| W2_ANALYTICS
    WN_API -->|Async Task Dispatch| WN_FETCH
    WN_API -->|Async Task Dispatch| WN_ANALYTICS
    
    W1_FETCH -->|Parallel HTTP| YAHOO
    W1_FETCH -->|Parallel HTTP| FRED
    W2_FETCH -->|Parallel HTTP| YAHOO
    W2_FETCH -->|Parallel HTTP| FRED
    WN_FETCH -->|Parallel HTTP| YAHOO
    WN_FETCH -->|Parallel HTTP| FRED
    
    W1_API -.->|Heartbeat| REG
    W2_API -.->|Heartbeat| REG
    WN_API -.->|Heartbeat| REG
    
    style UI fill:#667eea
    style API fill:#00ff88
    style ORCH fill:#00ff88
    style REG fill:#00ff88
    style MARKETS fill:#00ff88
    style W1_API fill:#ffaa00
    style W2_API fill:#ffaa00
    style WN_API fill:#ffaa00
    style YAHOO fill:#ff4444
    style FRED fill:#ff4444
```

## Detailed Component Architecture

```mermaid
graph LR
    subgraph "Master Node Components"
        A1[Streamlit UI] --> A2[FastAPI Endpoints]
        A2 --> A3[Orchestrator]
        A3 --> A4[Task Dispatcher]
        A4 --> A5[Worker Registry]
        A5 --> A6[Load Balancer<br/>Round-Robin]
    end
    
    subgraph "Worker Node Components"
        B1[FastAPI Worker Service] --> B2[Task Executor]
        B2 --> B3[ThreadPoolExecutor<br/>I/O-Bound]
        B2 --> B4[ProcessPoolExecutor<br/>CPU-Bound]
        B3 --> B5[Data Fetching<br/>Yahoo/FRED]
        B4 --> B6[Analytics Engine<br/>RSI/MACD/etc]
    end
    
    A6 -->|HTTP POST| B1
    B1 -->|TaskResult| A3
    B1 -.->|Heartbeat| A5
    
    style A1 fill:#667eea
    style A3 fill:#00ff88
    style A5 fill:#00ff88
    style B3 fill:#00aaff
    style B4 fill:#ffaa00
```

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant Master API
    participant Orchestrator
    participant Worker1
    participant Worker2
    participant External APIs
    
    User->>Streamlit: Submit Job (Tickers, Macros, Analytics)
    Streamlit->>Master API: POST /api/jobs
    Master API->>Orchestrator: submit_job()
    
    Orchestrator->>Worker1: POST /execute (fetch_stocks)
    Worker1->>External APIs: Parallel HTTP Requests (ThreadPool)
    External APIs-->>Worker1: Stock Data
    Worker1-->>Orchestrator: TaskResult (stocks)
    
    Orchestrator->>Worker2: POST /execute (fetch_macros)
    Worker2->>External APIs: Parallel HTTP Requests (ThreadPool)
    External APIs-->>Worker2: Macro Data
    Worker2-->>Orchestrator: TaskResult (macros)
    
    Orchestrator->>Worker1: POST /execute (compute_analytics)
    Worker1->>Worker1: ProcessPoolExecutor (RSI, MACD, etc.)
    Worker1-->>Orchestrator: TaskResult (analytics)
    
    Orchestrator->>Master API: AggregatedResult
    Master API-->>Streamlit: JSON Response
    Streamlit-->>User: Visualizations + Worker Journal
```

## Concurrency Model

```mermaid
graph TD
    subgraph "I/O-Bound Operations (Threading)"
        T1[Fetch AAPL] 
        T2[Fetch MSFT]
        T3[Fetch GOOGL]
        T4[Fetch CPI]
        T5[Fetch UNRATE]
    end
    
    subgraph "CPU-Bound Operations (Multiprocessing)"
        P1[Compute AAPL Analytics<br/>RSI, MACD, Bollinger]
        P2[Compute MSFT Analytics<br/>RSI, MACD, Bollinger]
        P3[Compute GOOGL Analytics<br/>RSI, MACD, Bollinger]
    end
    
    T1 & T2 & T3 & T4 & T5 -->|Parallel Execution| ThreadPool[ThreadPoolExecutor<br/>Hides Network Latency]
    P1 & P2 & P3 -->|Parallel Execution| ProcessPool[ProcessPoolExecutor<br/>Utilizes All CPU Cores]
    
    ThreadPool --> DataReady[Data Ready]
    DataReady --> ProcessPool
    ProcessPool --> Results[Analytics Results]
    
    style ThreadPool fill:#00aaff
    style ProcessPool fill:#ffaa00
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Machine 1: Master"
        M1[Master API<br/>0.0.0.0:8000]
        M2[Streamlit UI<br/>0.0.0.0:8501]
    end
    
    subgraph "Machine 2: Worker 1"
        W1[Worker Service<br/>0.0.0.0:9001]
        W1 -->|MASTER_URL| M1
    end
    
    subgraph "Machine 3: Worker 2"
        W2[Worker Service<br/>0.0.0.0:9002]
        W2 -->|MASTER_URL| M1
    end
    
    subgraph "Machine 4: Worker 3 (Dynamic)"
        W3[Worker Service<br/>0.0.0.0:9003]
        W3 -.->|Auto-Register| M1
    end
    
    M2 -->|HTTP Requests| M1
    M1 -->|Task Dispatch| W1
    M1 -->|Task Dispatch| W2
    M1 -->|Task Dispatch| W3
    
    W1 -.->|Heartbeat| M1
    W2 -.->|Heartbeat| M1
    W3 -.->|Heartbeat| M1
    
    style M1 fill:#00ff88
    style M2 fill:#667eea
    style W1 fill:#ffaa00
    style W2 fill:#ffaa00
    style W3 fill:#ffaa00
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│                    Client Layer                         │
│  ┌──────────────┐              ┌──────────────┐       │
│  │   Streamlit  │              │ Python Client │       │
│  │   (UI/UX)    │              │   Script     │       │
│  └──────────────┘              └──────────────┘       │
└─────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│                    Master Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   FastAPI    │  │ Orchestrator │  │   Registry   │ │
│  │  (REST API)  │  │ (Task Split) │  │ (Worker Mgmt)│ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Worker 1    │ │  Worker 2    │ │  Worker N    │
│ ┌──────────┐ │ │ ┌──────────┐ │ │ ┌──────────┐ │
│ │ FastAPI  │ │ │ │ FastAPI  │ │ │ │ FastAPI  │ │
│ │ Service  │ │ │ │ Service  │ │ │ │ Service  │ │
│ └──────────┘ │ │ └──────────┘ │ │ └──────────┘ │
│ ┌──────────┐ │ │ ┌──────────┐ │ │ ┌──────────┐ │
│ │ Thread   │ │ │ │ Thread   │ │ │ │ Thread   │ │
│ │ Pool     │ │ │ │ Pool     │ │ │ │ Pool     │ │
│ │ (I/O)    │ │ │ │ (I/O)    │ │ │ │ (I/O)    │ │
│ └──────────┘ │ │ └──────────┘ │ │ └──────────┘ │
│ ┌──────────┐ │ │ ┌──────────┐ │ │ ┌──────────┐ │
│ │ Process │ │ │ │ Process │ │ │ │ Process │ │
│ │ Pool    │ │ │ │ Pool    │ │ │ │ Pool    │ │
│ │ (CPU)   │ │ │ │ (CPU)   │ │ │ │ (CPU)   │ │
│ └──────────┘ │ │ └──────────┘ │ │ └──────────┘ │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │     External Data Sources     │
        │  ┌──────────┐  ┌──────────┐  │
        │  │  Yahoo   │  │   FRED   │  │
        │  │ Finance  │  │   API    │  │
        │  │NYSE/Asia │  │  Macro   │  │
        │  │Commodities│  │  Data    │  │
        │  └──────────┘  └──────────┘  │
        └───────────────────────────────┘
```

## Data Sources

### Stock Markets
- **NYSE**: 100+ major stocks (AAPL, MSFT, JPM, etc.)
- **NASDAQ**: Major tech and growth stocks
- **International Markets**:
  - **Japan**: Nikkei 225 (^N225), Toyota (7203.T), Sony (6758.T), SoftBank
  - **China**: Shanghai (000001.SS), Shenzhen (399001.SZ), major Chinese stocks
  - **South Korea**: KOSPI (^KS11), Samsung (005930.KS), SK Hynix
  - **Taiwan**: TSMC (2330.TW), Hon Hai (2317.TW)
  - **Hong Kong**: Hang Seng (^HSI), Tencent (0700.HK), Alibaba (9988.HK)
- **Europe**: UK (FTSE), Germany (DAX), France (CAC 40)

### Commodities
- **Precious Metals**: Gold (GC=F), Silver (SI=F), Platinum, Palladium
- **Energy**: Crude Oil (CL=F), Brent (BZ=F), Natural Gas (NG=F)
- **Industrial Metals**: Copper (HG=F), Aluminum, Zinc, Nickel
- **Agriculture**: Corn (ZC=F), Wheat, Soybeans, Sugar, Coffee, Cotton
- **Materials**: Lithium (LIT ETF), Rare Earth (REMX ETF)

### Macroeconomic Data
- **FRED API**: CPI, Unemployment Rate, Federal Funds Rate, GDP, and more

## Key Design Patterns

1. **Master-Worker Pattern**: Centralized orchestration with distributed execution
2. **Round-Robin Load Balancing**: Even task distribution across workers
3. **Thread Pool Pattern**: Parallel I/O operations (API calls)
4. **Process Pool Pattern**: Parallel CPU-bound computations
5. **Async/Await Pattern**: Non-blocking task execution
6. **Registry Pattern**: Dynamic worker discovery and health monitoring
7. **Market Data Abstraction**: Centralized market definitions (`common/markets.py`)

## Scalability Features

- **Horizontal Scaling**: Add workers without code changes
- **Dynamic Registration**: Workers join/leave at runtime
- **Load Distribution**: Automatic task routing to available workers
- **Fault Tolerance**: Failed workers are removed from registry
- **Resource Utilization**: Threading + Multiprocessing maximize hardware usage
- **Global Market Support**: Handles 100+ tickers across multiple markets simultaneously

