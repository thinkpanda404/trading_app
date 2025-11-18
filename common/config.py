from __future__ import annotations

import os
from functools import lru_cache
from typing import List, Optional

from pydantic import BaseModel, Field


class Settings(BaseModel):
    master_host: str = Field(default="127.0.0.1")
    master_port: int = Field(default=8000)
    master_url: str = Field(default="http://127.0.0.1:8000")
    worker_name: str = Field(default_factory=lambda: os.uname().nodename)
    fred_api_key: Optional[str] = Field(default=None)
    allowed_origins: List[str] = Field(default_factory=lambda: ["*"])
    default_tickers: List[str] = Field(default_factory=lambda: ["AAPL", "MSFT", "GOOGL"])
    default_macros: List[str] = Field(default_factory=lambda: ["CPIAUCSL", "UNRATE"])
    data_interval: str = Field(default="1d")
    max_workers: int = Field(default=4)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        master_host=os.getenv("MASTER_HOST", "127.0.0.1"),
        master_port=int(os.getenv("MASTER_PORT", "8000")),
        master_url=os.getenv("MASTER_URL", "http://127.0.0.1:8000"),
        worker_name=os.getenv("WORKER_NAME", os.uname().nodename),
        fred_api_key=os.getenv("FRED_API_KEY"),
        allowed_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
        data_interval=os.getenv("DATA_INTERVAL", "1d"),
        max_workers=int(os.getenv("MAX_LOCAL_WORKERS", "4")),
    )

