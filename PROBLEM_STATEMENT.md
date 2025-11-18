# Problem Statement & Objectives

## Problem Statement

Financial and macroeconomic data are scattered across multiple platforms (Yahoo Finance, FRED, Bloomberg, etc.), making it difficult for students, researchers, and analysts to draw integrated insights. Additionally, processing large-scale financial analytics requires significant computational resources that are often unavailable on single machines, limiting the ability to perform real-time analysis on multiple tickers with advanced technical indicators.

Traditional approaches require:
- Manual data collection from fragmented sources
- Sequential processing that doesn't scale with data volume
- Limited ability to leverage multiple machines for parallel computation
- No visibility into which computational resources processed which tasks

## Objectives

### Primary Objectives

1. **Build a Distributed Financial Analytics Platform**
   - Create a master-worker architecture that unifies stock market and macroeconomic data
   - Implement a Streamlit-based interactive dashboard for data visualization and job submission
   - Support dynamic worker node addition with minimal configuration

2. **Demonstrate Advanced Concurrency Patterns**
   - **Threading**: Parallelize I/O-bound operations (API calls to Yahoo Finance and FRED) using `ThreadPoolExecutor`
   - **Multiprocessing**: Parallelize CPU-bound analytics (RSI, MACD, Bollinger Bands, moving averages) using `ProcessPoolExecutor`
   - **Async/Await**: Implement non-blocking task execution for scalable worker services

3. **Implement Distributed Computing Architecture**
   - Master node orchestrates task distribution across worker nodes
   - Worker nodes auto-register and execute tasks independently
   - Round-robin load balancing for even task distribution
   - Evidence of distributed execution with worker attribution (hostname/IP logging)

4. **Provide Professional Financial Analytics**
   - Bloomberg-style visualizations with candlestick charts
   - Advanced technical indicators (RSI, MACD, Bollinger Bands, volatility metrics)
   - Correlation analysis across multiple tickers
   - Integration of stock and macroeconomic data

### Technical Objectives

5. **Enable Horizontal Scalability**
   - Add new worker machines at runtime with one environment variable (`MASTER_URL`)
   - Automatic worker discovery and health monitoring via heartbeat mechanism
   - Fault tolerance through worker registry timeout management

6. **Ensure Observability**
   - Worker Journal showing which worker processed each task
   - Logging of worker hostname/IP for distributed execution proof
   - Task duration and status tracking
   - Real-time worker pool status in dashboard

7. **Support Academic and Research Use Cases**
   - Enable quantitative research with integrated data sources
   - Support backtesting and portfolio analysis workflows
   - Provide example presets for common analysis scenarios
   - Demonstrate system design concepts for educational purposes

## Key Differentiators

This project goes beyond simple data aggregation by:
- **Distributing computation** across multiple machines for scalability
- **Combining threading and multiprocessing** to maximize resource utilization
- **Providing evidence** of distributed execution through worker attribution
- **Enabling dynamic scaling** with minimal configuration overhead
- **Demonstrating production-ready patterns** (master-worker, load balancing, health monitoring)

## Success Criteria

✅ **Distributed Architecture**: Tasks execute across multiple worker machines  
✅ **Concurrency**: Threading for I/O, multiprocessing for CPU-bound work  
✅ **Scalability**: Add workers at runtime with minimal configuration  
✅ **Observability**: Worker attribution visible in logs and UI  
✅ **Performance**: Parallel execution reduces total processing time  
✅ **Usability**: Interactive dashboard accessible via HTTP  
✅ **Documentation**: Complete architecture diagrams and user guides

