from __future__ import annotations

import asyncio
import os
import socket
import time
from typing import Dict, Optional, Union

import httpx
from fastapi import FastAPI, HTTPException

from common.config import get_settings
from common.logger import init_logger
from common.models import TaskPayload, TaskResult, WorkerRegistration
from worker.analytics import compute_analytics
from worker.fetch import fetch_macro_bundle, fetch_stocks_bundle

settings = get_settings()
logger = init_logger("worker.service")
app = FastAPI(title="Distributed Worker")

WORKER_PORT = int(os.getenv("WORKER_PORT", "9001"))
WORKER_HOST = os.getenv("WORKER_HOST", socket.gethostbyname(socket.gethostname()))
WORKER_ID = os.getenv("WORKER_ID", f"{settings.worker_name}-{WORKER_PORT}")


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


async def _heartbeat_loop():
    await asyncio.sleep(2)
    while True:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                await client.post(f"{settings.master_url}/api/workers/{WORKER_ID}/heartbeat")
        except Exception as exc:
            logger.warning("Heartbeat failed: %s", exc)
        await asyncio.sleep(20)


@app.on_event("startup")
async def startup_event():
    try:
        await _register_with_master()
    except Exception as exc:
        logger.error("Failed to register with master: %s", exc)
        raise
    asyncio.create_task(_heartbeat_loop())


@app.get("/health")
def health():
    return {"status": "ok", "worker_id": WORKER_ID}


def _success_response(task: TaskPayload, data: Optional[Union[Dict, list]], started_at: float) -> TaskResult:
    return TaskResult(
        task_id=task.task_id,
        worker_id=WORKER_ID,
        worker_host=f"{WORKER_HOST}:{WORKER_PORT}",
        status="success",
        duration_s=time.perf_counter() - started_at,
        data=data,
    )


def _error_response(task: TaskPayload, exc: Exception, started_at: float) -> TaskResult:
    return TaskResult(
        task_id=task.task_id,
        worker_id=WORKER_ID,
        worker_host=f"{WORKER_HOST}:{WORKER_PORT}",
        status="error",
        duration_s=time.perf_counter() - started_at,
        error=str(exc),
        data=None,
    )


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
        if task.task_type == "fetch_macros":
            series = task.params["series"]
            start_date = task.params["start_date"]
            end_date = task.params["end_date"]
            # Run blocking I/O in thread pool
            data = await asyncio.to_thread(fetch_macro_bundle, series, start_date, end_date)
            return _success_response(task, data, started_at)
        if task.task_type == "compute_analytics":
            stock_data = task.params.get("stock_data", {})
            macro_data = task.params.get("macro_data", {})
            analytics = task.params.get("analytics", ["returns"])
            # Run CPU-bound work in process pool via thread pool
            data = await asyncio.to_thread(compute_analytics, stock_data, macro_data, analytics)
            return _success_response(task, data, started_at)
        raise HTTPException(status_code=400, detail=f"Unknown task type {task.task_type}")
    except Exception as exc:
        logger.exception("Task %s failed", task.task_id)
        return _error_response(task, exc, started_at)

