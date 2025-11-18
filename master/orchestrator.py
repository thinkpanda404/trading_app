from __future__ import annotations

import asyncio
import uuid
from typing import Dict, List

import httpx

from common.logger import init_logger
from common.models import AggregatedResult, JobRequest, TaskPayload, TaskResult
from common.serializers import records_to_frame
from master.registry import registry

logger = init_logger("master.orchestrator")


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


async def _dispatch(task_type: str, params: Dict) -> TaskResult:
    worker = registry.pick_worker()
    if worker is None:
        raise RuntimeError("No workers available")
    payload = TaskPayload(task_id=str(uuid.uuid4()), task_type=task_type, params=params)
    result = await _post_task(worker.host, worker.port, payload)
    return result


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
        if stock_task.status == "success" and isinstance(stock_task.data, dict):
            stock_bundle = stock_task.data  # type: ignore[assignment]
        else:
            raise RuntimeError(f"Stock fetch failed: {stock_task.error}")

    # Dispatch macro fetching
    if request.macro_series:
        macro_params = {
            "series": request.macro_series,
            "start_date": request.start_date.isoformat(),
            "end_date": request.end_date.isoformat(),
        }
        macro_task = await _dispatch("fetch_macros", macro_params)
        journal.append(macro_task)
        if macro_task.status == "success" and isinstance(macro_task.data, dict):
            macro_bundle = macro_task.data  # type: ignore[assignment]
        else:
            raise RuntimeError(f"Macro fetch failed: {macro_task.error}")

    # Dispatch analytics
    analytics_params = {
        "stock_data": stock_bundle,
        "macro_data": macro_bundle,
        "analytics": request.analytics,
    }
    analytics_task = await _dispatch("compute_analytics", analytics_params)
    journal.append(analytics_task)
    if analytics_task.status != "success":
        raise RuntimeError(f"Analytics computation failed: {analytics_task.error}")

    analytics_result = analytics_task.data if isinstance(analytics_task.data, dict) else {}

    return AggregatedResult(
        job_id=str(uuid.uuid4()),
        stocks=stock_bundle,
        macros=macro_bundle,
        analytics=analytics_result,
        worker_journal=journal,
    )

