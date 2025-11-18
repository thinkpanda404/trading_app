# Deployment Architecture - Talking Points

## Overview (30 seconds)
"This diagram shows how our distributed system is deployed across multiple physical machines. It demonstrates **horizontal scaling** - the ability to add more worker machines to increase system capacity. This is the 'real-world deployment view' of our architecture, showing exactly how we'll set up the system for the in-class demonstration."

---

## Deployment Scenario
**Duration: 1 minute**

**Context**: In-class demonstration requirement
- Must deploy across **three machines** (minimum)
- Master node on one machine
- Worker nodes on additional machines
- Must support **dynamic worker addition** during live demo
- Must be accessible to all classmates

**Our Setup**:
- **Machine 1**: Master node (orchestration + UI)
- **Machine 2**: Worker 1 (task execution)
- **Machine 3**: Worker 2 (task execution)
- **Machine 4**: Worker 3 (dynamic addition during demo)

---

## Machine 1: Master Node
**Duration: 2 minutes**

### Components Deployed:

**1. Master API (Port 8000)**
- **Service**: FastAPI application (`master/api.py`)
- **Binding**: `0.0.0.0:8000` (listens on all network interfaces)
- **Why 0.0.0.0?** Allows access from other machines on the network
- **Key Endpoints**:
  - `POST /api/jobs` - Job submission
  - `POST /api/workers/register` - Worker registration
  - `POST /api/workers/heartbeat` - Health monitoring
  - `GET /api/workers` - List active workers
- **Access**: `http://<machine1-ip>:8000`

**2. Streamlit UI (Port 8501)**
- **Service**: Streamlit application (`master/app.py`)
- **Binding**: `0.0.0.0:8501` (accessible from network)
- **Purpose**: Web-based user interface
- **Access**: `http://<machine1-ip>:8501`
- **Class Access**: All students can access via this URL

**Key Point**: Master node is the **single point of entry** for users

---

## Machine 2: Worker 1
**Duration: 1.5 minutes**

### Components Deployed:

**Worker Service (Port 9001)**
- **Service**: FastAPI worker application (`worker/service.py`)
- **Binding**: `0.0.0.0:9001`
- **Configuration**: 
  - Environment variable: `MASTER_URL=http://<machine1-ip>:8000`
  - Worker ID: Automatically generated from hostname
- **Startup Sequence**:
  1. Worker starts and reads `MASTER_URL`
  2. Discovers its own IP address and port
  3. Sends registration request to Master API
  4. Master adds worker to registry
  5. Worker begins sending heartbeats
  6. Worker is immediately available for tasks

**Connection to Master:**
- **Arrow**: `W1 -->|MASTER_URL| M1`
- **Meaning**: Worker 1 knows where to find the master
- **Protocol**: HTTP POST to master's registration endpoint
- **One-time setup**: Only need to set `MASTER_URL` environment variable

**Key Point**: Minimal configuration - just one environment variable!

---

## Machine 3: Worker 2
**Duration: 1.5 minutes**

### Components Deployed:

**Worker Service (Port 9002)**
- **Service**: Same FastAPI worker application
- **Binding**: `0.0.0.0:9002` (different port to avoid conflicts)
- **Configuration**: 
  - Environment variable: `MASTER_URL=http://<machine1-ip>:8000`
  - Same master, different worker
- **Startup Sequence**: Identical to Worker 1

**Key Point**: Workers are **stateless and identical** - same code, different ports

---

## Machine 4: Worker 3 (Dynamic Addition)
**Duration: 2 minutes**

### The Live Demo Scenario:

**Worker Service (Port 9003)**
- **Service**: Same FastAPI worker application
- **Binding**: `0.0.0.0:9003`
- **Configuration**: 
  - Environment variable: `MASTER_URL=http://<machine1-ip>:8000`
  - Could be instructor's machine or another student's laptop

**Dynamic Registration (Dotted Arrow)**
- **Arrow**: `W3 -.->|Auto-Register| M1`
- **Dotted line**: Indicates automatic, background process
- **What happens**:
  1. Worker 3 starts during the presentation
  2. Automatically registers with master
  3. Master adds Worker 3 to active pool
  4. Worker 3 immediately available for tasks
  5. **No code changes, no restarts needed!**

**Live Demo Steps**:
1. Show system running with 2 workers
2. Submit a job, show tasks distributed to Worker 1 and Worker 2
3. Start Worker 3 on instructor's machine
4. Show master logs: "Worker registered: worker-3"
5. Submit another job, show tasks now distributed across all 3 workers
6. **Demonstrates horizontal scaling in real-time!**

**Key Point**: This proves our system supports **dynamic scalability**

---

## Communication Patterns

### 1. User → Master (Solid Arrow: M2 → M1)
**Duration: 45 seconds**

**"HTTP Requests"**
- Users access Streamlit UI on Machine 1
- Streamlit sends HTTP requests to Master API (same machine, but different port)
- Could also be from remote machines if firewall allows
- **Protocol**: HTTP/HTTPS
- **Purpose**: Job submission, result retrieval

---

### 2. Master → Workers (Solid Arrows: M1 → W1, W2, W3)
**Duration: 1 minute**

**"Task Dispatch"**
- Master API dispatches tasks to workers via HTTP POST
- Tasks distributed using round-robin load balancing
- Each worker receives tasks on its `/execute` endpoint
- **Protocol**: HTTP POST with JSON payload
- **Network**: Can be localhost (same machine) or network (different machines)

**Load Distribution Example**:
- Job with 3 tasks:
  - Task 1 → Worker 1 (round-robin: first worker)
  - Task 2 → Worker 2 (round-robin: second worker)
  - Task 3 → Worker 3 (round-robin: third worker, wraps around)
- **Even distribution** across all available workers

---

### 3. Workers → Master (Dotted Arrows: W1, W2, W3 → M1)
**Duration: 1 minute**

**"Heartbeat"**
- Workers send periodic heartbeats to master
- **Frequency**: Every 10 seconds
- **Protocol**: HTTP POST to `/api/workers/heartbeat`
- **Purpose**: Health monitoring and fault detection
- **Dotted line**: Indicates background, automatic process

**Health Monitoring**:
- Master tracks last heartbeat timestamp for each worker
- Workers that miss heartbeats (30+ seconds) are marked as stale
- Stale workers automatically removed from active pool
- **Fault tolerance**: System adapts to worker failures

---

## Network Configuration

### IP Address Discovery
**Duration: 1 minute**

**Finding Machine IPs**:
- **macOS/Linux**: `ifconfig` or `ip addr show`
- **Windows**: `ipconfig`
- Look for local network IP (e.g., `192.168.1.x` or `10.0.0.x`)
- Master IP needed for `MASTER_URL` on workers

**Example**:
```bash
# On Machine 1 (Master)
ifconfig | grep "inet "  # Find IP, e.g., 192.168.1.100

# On Machine 2 (Worker 1)
export MASTER_URL=http://192.168.1.100:8000
```

---

### Firewall Configuration
**Duration: 1 minute**

**Required Ports**:
- **Master Machine**: 
  - Port 8000 (Master API) - must be open
  - Port 8501 (Streamlit UI) - must be open
- **Worker Machines**:
  - Port 9001, 9002, 9003 (Worker APIs) - must be open

**Firewall Rules**:
- Allow incoming connections on required ports
- Allow outgoing connections to master (for registration/heartbeats)
- Allow outgoing connections to external APIs (Yahoo Finance, FRED)

**Classroom Network**:
- Typically same subnet (e.g., 192.168.1.0/24)
- Firewall may need configuration for cross-machine access
- Test connectivity: `curl http://<master-ip>:8000/api/workers`

---

## Deployment Steps

### Master Node Setup (Machine 1)
**Duration: 1 minute**

1. Clone repository: `git clone https://github.com/thinkpanda404/trading_app.git`
2. Create virtual environment: `python -m venv .venv`
3. Install dependencies: `pip install -r requirements.txt`
4. Start Master API: `uvicorn master.api:app --host 0.0.0.0 --port 8000`
5. Start Streamlit UI: `streamlit run master/app.py --server.port 8501 --server.address 0.0.0.0`
6. Note the machine's IP address for workers

**Key Point**: Two services run on master machine (API + UI)

---

### Worker Node Setup (Machines 2, 3, 4)
**Duration: 1 minute**

1. Clone repository (same codebase)
2. Create virtual environment
3. Install dependencies
4. Set environment variable: `export MASTER_URL=http://<master-ip>:8000`
5. Start Worker Service: `uvicorn worker.service:app --host 0.0.0.0 --port 9001` (or 9002, 9003)
6. Worker automatically registers with master

**Key Point**: Same code, different port, minimal configuration

---

## Scalability Demonstration

### Before Adding Worker 3
**Duration: 45 seconds**

- **Active Workers**: Worker 1, Worker 2
- **Capacity**: 2 workers processing tasks
- **Load Distribution**: Tasks split between 2 workers
- **Performance**: Baseline throughput

---

### After Adding Worker 3 (Live Demo)
**Duration: 1.5 minutes**

- **Active Workers**: Worker 1, Worker 2, Worker 3
- **Capacity**: 3 workers processing tasks (50% increase)
- **Load Distribution**: Tasks now split across 3 workers
- **Performance**: Higher throughput, faster job completion
- **Evidence**: 
  - Master logs show new worker registration
  - Worker Journal shows tasks distributed to Worker 3
  - Job completion time decreases

**Key Point**: **Horizontal scaling** - add capacity by adding machines, not upgrading hardware

---

## Key Design Features Demonstrated

### 1. Horizontal Scaling
- Add workers without code changes
- Linear scalability (more workers = more capacity)
- No single-machine bottlenecks

### 2. Dynamic Registration
- Workers join system at runtime
- No manual configuration of master
- Automatic discovery and integration

### 3. Network Transparency
- Workers can be on same machine or different machines
- HTTP-based communication works across network
- Stateless design enables distributed deployment

### 4. Fault Tolerance
- Workers can fail without bringing down system
- Master detects failures via heartbeat monitoring
- Tasks can be retried on other workers

---

## Class-Wide Access Requirements

### HTTP Link Access
**Duration: 1 minute**

- **URL**: `http://<machine1-ip>:8501`
- **Requirements**:
  - Master machine must be accessible on network
  - Port 8501 must be open
  - Firewall configured to allow connections
- **Usage**: Students open URL in browser, interact with Streamlit UI
- **Evidence**: `index.html` file provides usage instructions

---

### Python Client Script Access
**Duration: 1 minute**

- **Script**: `scripts/client_example.py`
- **Shared**: Posted on Canvas Project Discussion Board
- **Usage**: Students run script to interact with Master API
- **Access**: `http://<machine1-ip>:8000/api/jobs`
- **Purpose**: Demonstrates programmatic API access

**Key Point**: Two access methods meet class requirements

---

## Key Takeaways (30 seconds)

1. **Multi-Machine Deployment**: System spans multiple physical machines
2. **Minimal Configuration**: Just `MASTER_URL` environment variable
3. **Dynamic Scalability**: Workers can join at runtime
4. **Network-Based**: HTTP communication enables distributed deployment
5. **Class Accessible**: HTTP link and Python client for all students
6. **Live Demo Ready**: Can add workers during presentation

---

## Demo Points

1. **Show Running Services**: Display master and worker processes
2. **Show Worker Registry**: List active workers with IPs
3. **Add Worker Live**: Start Worker 3 during presentation
4. **Show Registration**: Master logs showing new worker
5. **Submit Job**: Show tasks distributed across all workers
6. **Show Worker Journal**: Evidence of distributed execution
7. **Class Access**: Open Streamlit UI from another machine

---

## Common Questions & Answers

**Q: Can workers be on the same machine as the master?**
A: Yes! You can run master on port 8000/8501 and workers on ports 9001, 9002, etc. on the same machine. For the demo, we use separate machines to show true distribution.

**Q: What if the master machine fails?**
A: The master is a single point of failure. In production, you'd add master redundancy (leader election, etc.). For our demo, this shows the master-worker pattern clearly.

**Q: How do you handle network partitions?**
A: Workers that stop sending heartbeats are removed from the registry. Tasks in-flight may timeout and be retried on other workers.

**Q: Can you use Docker for deployment?**
A: Absolutely! Each service (master API, Streamlit, worker) could be containerized. We use direct Python execution for simplicity, but Docker would work great.

**Q: What about security?**
A: For the demo, we use HTTP. In production, you'd add HTTPS, authentication, API keys, etc. Our focus is on demonstrating distributed computing concepts.

---

## Presentation Flow Recommendation

1. **Overview** (30s): "Deployment across multiple machines..."
2. **Master Node** (2 min): Explain components and ports
3. **Worker Nodes** (3 min): Explain setup and registration
4. **Dynamic Addition** (2 min): Explain Worker 3 scenario
5. **Communication Patterns** (2 min): HTTP requests and heartbeats
6. **Network Configuration** (2 min): IPs, firewalls, setup steps
7. **Live Demo** (3-4 min): Add worker, submit job, show distribution
8. **Q&A** (2 min): Address questions

**Total time: ~15 minutes**

