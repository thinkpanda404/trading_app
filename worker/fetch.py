from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Dict, List

import numpy as np
import pandas as pd
import yfinance as yf
from fredapi import Fred

from common.config import get_settings
from common.logger import init_logger
from common.serializers import frame_to_records

logger = init_logger("worker.fetch")
settings = get_settings()

fred_client = Fred(api_key=settings.fred_api_key) if settings.fred_api_key else None


def _synthesize_stock(ticker: str, start_date: str, end_date: str, interval: str) -> Dict:
    logger.warning("Synthesizing stock data for %s (%s - %s)", ticker, start_date, end_date)
    freq = "1D" if interval.endswith("d") else "1H"
    idx = pd.date_range(start=start_date, end=end_date, freq=freq)
    prices = 100 + np.cumsum(np.random.randn(len(idx)))
    frame = pd.DataFrame(
        {
            "Open": prices,
            "High": prices + np.random.rand(len(idx)),
            "Low": prices - np.random.rand(len(idx)),
            "Close": prices + np.random.randn(len(idx)) * 0.5,
            "Adj Close": prices,
            "Volume": np.random.randint(1_000_000, 5_000_000, size=len(idx)),
        },
        index=idx,
    )
    frame = frame.rename_axis("index")
    frame["Ticker"] = ticker
    return frame_to_records(frame)


def _fetch_single_ticker(ticker: str, start_date: str, end_date: str, interval: str) -> Dict:
    try:
        frame = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False, auto_adjust=False)
        if frame.empty or "Close" not in frame.columns:
            raise ValueError("No Close data returned")
        frame = frame.rename_axis("index")
        frame["Ticker"] = ticker
        return frame_to_records(frame)
    except Exception as exc:
        logger.error("Failed to fetch %s from Yahoo (%s). Falling back to synthetic data.", ticker, exc)
        return _synthesize_stock(ticker, start_date, end_date, interval)


def fetch_stocks_bundle(tickers: List[str], start_date: str, end_date: str, interval: str = "1d") -> Dict[str, List[Dict]]:
    logger.info("Fetching stocks %s", tickers)
    results: Dict[str, List[Dict]] = {}
    with ThreadPoolExecutor(max_workers=min(len(tickers), settings.max_workers)) as executor:
        futures = {
            executor.submit(_fetch_single_ticker, ticker, start_date, end_date, interval): ticker for ticker in tickers
        }
        for future, ticker in futures.items():
            try:
                records = future.result()
                results[ticker] = records
            except Exception as exc:
                logger.exception("Failed to fetch %s", ticker)
                raise RuntimeError(f"Failed to fetch {ticker}: {exc}") from exc
    return results


def _synthesize_macro(series_id: str, start_date: str, end_date: str) -> List[Dict]:
    logger.warning("FRED API key not configured; synthesizing macro series %s", series_id)
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    idx = pd.date_range(start=start, end=end, freq="MS")
    values = np.cumsum(np.random.randn(len(idx))) + 100
    frame = pd.DataFrame({series_id: values}, index=idx)
    frame = frame.rename_axis("index")
    return frame_to_records(frame)


def _fetch_macro_series(series_id: str, start_date: str, end_date: str) -> List[Dict]:
    if fred_client is None:
        return _synthesize_macro(series_id, start_date, end_date)
    series = fred_client.get_series(series_id, observation_start=start_date, observation_end=end_date)
    frame = series.to_frame(name=series_id)
    frame = frame.rename_axis("index")
    return frame_to_records(frame)


def fetch_macro_bundle(series: List[str], start_date: str, end_date: str) -> Dict[str, List[Dict]]:
    logger.info("Fetching macro series %s", series)
    results: Dict[str, List[Dict]] = {}
    with ThreadPoolExecutor(max_workers=min(len(series), settings.max_workers)) as executor:
        futures = {executor.submit(_fetch_macro_series, s, start_date, end_date): s for s in series}
        for future, series_id in futures.items():
            try:
                results[series_id] = future.result()
            except Exception as exc:
                logger.exception("Failed to fetch macro %s", series_id)
                raise RuntimeError(f"Failed to fetch macro {series_id}: {exc}") from exc
    return results

