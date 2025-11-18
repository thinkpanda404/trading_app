from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from common.config import get_settings
from common.logger import init_logger
from common.models import JobRequest, WorkerRegistration
from master.orchestrator import submit_job
from master.registry import registry

settings = get_settings()
logger = init_logger("master.api")

app = FastAPI(title="Distributed Finance Master")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/workers/register")
def register_worker(worker: WorkerRegistration):
    info = registry.register(worker)
    return info


@app.post("/api/workers/{worker_id}/heartbeat")
def worker_heartbeat(worker_id: str):
    info = registry.heartbeat(worker_id)
    if info is None:
        raise HTTPException(status_code=404, detail="Worker not found")
    return info


@app.get("/api/workers")
def list_workers():
    return registry.list_workers()


@app.post("/api/jobs")
async def create_job(job: JobRequest):
    try:
        result = await submit_job(job)
        return result
    except RuntimeError as exc:
        logger.exception("Job submission failed")
        raise HTTPException(status_code=503, detail=str(exc)) from exc

