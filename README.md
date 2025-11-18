## Distributed Financial Analytics Platform

End-to-end demo showcasing a Streamlit dashboard orchestrating distributed worker nodes that fetch financial/macro data concurrently and run CPU-bound analytics in parallel.

### 🌍 Global Markets Support
- **NYSE & NASDAQ**: 100+ major US stocks
- **East Asian Markets**: Japan, China, South Korea, Taiwan, Hong Kong
- **European Markets**: UK, Germany, France
- **Commodities**: Precious metals, energy, industrial metals, agriculture, materials
- **Market Comparison**: Normalized performance charts, regional analysis, correlation matrices

📊 **[View Architecture Diagram](ARCHITECTURE.md)** - Detailed system architecture and data flow diagrams

### Prerequisites
- Python 3.11+
- FRED API key (optional but recommended). Create one at https://fred.stlouisfed.org and export as `FRED_API_KEY`.
- Install dependencies:
  ```bash
  cd "/Users/isaacndubuisi/Documents/code/school/trading_app"
  python -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```

### Running the System Locally
You'll run three processes: worker(s), master API, and Streamlit UI.

1. **Start at least one worker**
   ```bash
   source .venv/bin/activate
   export MASTER_URL=http://127.0.0.1:8000
   uvicorn worker.service:app --host 0.0.0.0 --port 9001 --reload
   ```
   - Launch additional workers on different ports (`9002`, `9003`, ...). They auto-register with the master once the master is up.

2. **Start the master API**
   ```bash
   source .venv/bin/activate
   uvicorn master.api:app --host 0.0.0.0 --port 8000 --reload
   ```
   - Hosts worker registry, task orchestration, and job submission endpoint.

3. **Start the Streamlit dashboard**
   ```bash
   source .venv/bin/activate
   streamlit run master/app.py --server.address 0.0.0.0 --server.port 8501
   ```
   - Local URL: http://localhost:8501  
   - Network URL: http://YOUR_IP:8501 (replace YOUR_IP with your machine's IP address)
   - Configure tickers (US stocks, international markets, commodities), date ranges, macro series, and analytics settings. Submit jobs to see worker attribution, merged data, and charts.
   - **Quick Presets**: Use presets for "Tech Stocks", "East Asia Markets", "Commodities", or "Global Markets Comparison"
   - **Market Selection**: Load entire market categories (NYSE Major, East Asia - Japan, etc.) from the dropdown

### Network Deployment (For Class Access)

**To make the system accessible to classmates:**

1. **Find your machine's IP address:**
   ```bash
   # macOS/Linux
   ifconfig | grep "inet " | grep -v 127.0.0.1
   
   # Or
   hostname -I
   ```

2. **Start services bound to 0.0.0.0 (already configured above)**

3. **Share the Streamlit URL:**
   - Format: `http://YOUR_IP:8501`
   - Example: `http://192.168.1.100:8501`
   - Classmates can access this URL from any browser on the same network

4. **Firewall (if needed):**
   ```bash
   # macOS - allow incoming connections on ports 8000, 8501, 9001+
   # System Preferences > Security & Privacy > Firewall > Firewall Options
   ```

**Alternative: Python Client Script**
See `scripts/client_example.py` for a programmatic way to interact with the system.

### Project Structure
```
trading_app/
├── README.md
├── requirements.txt
├── InterimCheckpoint.md
├── master/
│   ├── api.py              # FastAPI app (registry + orchestrator)
│   ├── app.py              # Streamlit UI
│   ├── orchestrator.py     # Task splitting and aggregation logic
│   └── registry.py         # Worker discovery + health tracking
├── worker/
│   ├── service.py          # Worker FastAPI microservice
│   ├── fetch.py            # Threaded data retrieval
│   └── analytics.py        # Multiprocessing analytics kernels
├── common/
│   ├── config.py           # Shared settings/env handling
│   ├── logger.py           # Logging helpers
│   ├── markets.py          # Global market & commodity definitions
│   ├── models.py           # Pydantic schemas for tasks/results
│   └── serializers.py      # Helpers for pandas <-> JSON payloads
└── scripts/
    ├── run_master.sh       # Convenience script (optional)
    └── run_worker.sh
```

### Adding a Worker During Demo
1. Copy repo to another machine (same network).
2. Install requirements, set `MASTER_URL` to master machine's IP.
3. Run `uvicorn worker.service:app --host 0.0.0.0 --port 900X`.
4. Worker will register and appear in the Streamlit status panel; new jobs will be routed automatically.

### Environment Variables
| Variable | Purpose | Default |
|----------|---------|---------|
| `MASTER_URL` | URL where workers reach master registry | `http://127.0.0.1:8000` |
| `WORKER_NAME` | Custom label for worker (shown in UI/logs) | hostname |
| `FRED_API_KEY` | API key for macro data | required for full macro coverage |

### Next Steps
- Expand analytics suite (factor models, portfolio sims).
- Persist worker/job history in Redis/Postgres.
- Add websocket-based progress streaming to UI.

# trading_app
