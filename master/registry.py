from __future__ import annotations

import time
from threading import Lock
from typing import Dict, List, Optional

from common.logger import init_logger
from common.models import WorkerInfo, WorkerRegistration

logger = init_logger("master.registry")


class WorkerRegistry:
    def __init__(self, heartbeat_timeout: float = 60.0):
        self._workers: Dict[str, WorkerInfo] = {}
        self._lock = Lock()
        self._heartbeat_timeout = heartbeat_timeout
        self._rr_counter = 0

    def register(self, registration: WorkerRegistration) -> WorkerInfo:
        with self._lock:
            worker = WorkerInfo(**registration.model_dump(), last_heartbeat=time.time())
            self._workers[registration.worker_id] = worker
            logger.info("Registered worker %s (%s:%s)", registration.worker_id, registration.host, registration.port)
            return worker

    def heartbeat(self, worker_id: str) -> Optional[WorkerInfo]:
        with self._lock:
            worker = self._workers.get(worker_id)
            if worker:
                worker.last_heartbeat = time.time()
            return worker

    def list_workers(self) -> List[WorkerInfo]:
        with self._lock:
            now = time.time()
            expired = [wid for wid, info in self._workers.items() if now - info.last_heartbeat > self._heartbeat_timeout]
            for wid in expired:
                logger.warning("Removing stale worker %s", wid)
                self._workers.pop(wid)
            return list(self._workers.values())

    def pick_worker(self) -> Optional[WorkerInfo]:
        workers = self.list_workers()
        if not workers:
            return None
        with self._lock:
            worker = workers[self._rr_counter % len(workers)]
            self._rr_counter += 1
            return worker


registry = WorkerRegistry()

