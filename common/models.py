from __future__ import annotations

from datetime import date
from typing import Dict, List, Literal, Optional, Union

from pydantic import BaseModel, Field


class WorkerRegistration(BaseModel):
    worker_id: str
    host: str
    port: int
    capabilities: List[str] = Field(default_factory=list)


class WorkerInfo(WorkerRegistration):
    last_heartbeat: float


class JobRequest(BaseModel):
    tickers: List[str]
    macro_series: List[str] = Field(default_factory=list)
    start_date: date
    end_date: date
    analytics: List[str] = Field(default_factory=lambda: ["returns", "moving_average"])


class TaskPayload(BaseModel):
    task_id: str
    task_type: Literal["fetch_stocks", "fetch_macros", "compute_analytics"]
    params: Dict


class TaskResult(BaseModel):
    task_id: str
    worker_id: str
    worker_host: str
    status: Literal["success", "error"]
    duration_s: float
    error: Optional[str] = None
    data: Optional[Union[Dict, List]] = None


class AggregatedResult(BaseModel):
    job_id: str
    stocks: Dict[str, List[Dict]]
    macros: Dict[str, List[Dict]]
    analytics: Dict[str, Dict]
    worker_journal: List[TaskResult]

