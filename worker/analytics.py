from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from common.config import get_settings
from common.logger import init_logger
from common.serializers import records_to_frame

logger = init_logger("worker.analytics")
settings = get_settings()


def _compute_rsi(prices: pd.Series, period: int = 14) -> float:
    """Compute Relative Strength Index"""
    if len(prices) < period + 1:
        return 50.0
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not rsi.empty else 50.0


def _compute_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, float]:
    """Compute MACD (Moving Average Convergence Divergence)"""
    if len(prices) < slow + signal:
        return {"macd": 0.0, "signal": 0.0, "histogram": 0.0}
    ema_fast = prices.ewm(span=fast, adjust=False).mean()
    ema_slow = prices.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return {
        "macd": float(macd_line.iloc[-1]),
        "signal": float(signal_line.iloc[-1]),
        "histogram": float(histogram.iloc[-1]),
    }


def _compute_bollinger_bands(prices: pd.Series, period: int = 20, std_dev: float = 2.0) -> Dict[str, float]:
    """Compute Bollinger Bands"""
    if len(prices) < period:
        ma = prices.mean()
        return {"upper": float(ma), "middle": float(ma), "lower": float(ma)}
    ma = prices.rolling(window=period).mean()
    std = prices.rolling(window=period).std()
    return {
        "upper": float((ma + std_dev * std).iloc[-1]),
        "middle": float(ma.iloc[-1]),
        "lower": float((ma - std_dev * std).iloc[-1]),
    }


def _compute_for_ticker(args: Tuple[str, List[Dict], List[str]]) -> Tuple[str, Dict]:
    ticker, records, analytics = args
    frame = records_to_frame(records)
    metrics: Dict[str, float] = {}
    if frame.empty or "Close" not in frame.columns:
        return ticker, metrics

    close = frame["Close"]
    high = frame.get("High", close)
    low = frame.get("Low", close)
    volume = frame.get("Volume", pd.Series(dtype=float))

    # Basic price metrics
    if len(close) > 0:
        metrics["current_price"] = float(close.iloc[-1])
        metrics["high_52w"] = float(high.max()) if not high.empty else metrics["current_price"]
        metrics["low_52w"] = float(low.min()) if not low.empty else metrics["current_price"]
        metrics["price_change_pct"] = float(((close.iloc[-1] - close.iloc[0]) / close.iloc[0]) * 100) if len(close) > 1 else 0.0

    if "returns" in analytics:
        frame["returns"] = close.pct_change()
        metrics["last_return"] = float(frame["returns"].iloc[-1]) if frame["returns"].notna().any() else 0.0
        metrics["avg_return"] = float(frame["returns"].mean(skipna=True) or 0.0)
        metrics["volatility_annual"] = float(frame["returns"].std(skipna=True) * np.sqrt(252) * 100) if frame["returns"].notna().any() else 0.0

    if "moving_average" in analytics:
        metrics["ma_20"] = float(close.rolling(window=20, min_periods=1).mean().iloc[-1])
        metrics["ma_50"] = float(close.rolling(window=50, min_periods=1).mean().iloc[-1])
        metrics["ma_200"] = float(close.rolling(window=200, min_periods=1).mean().iloc[-1]) if len(close) >= 200 else metrics["ma_50"]

    if "volatility" in analytics:
        returns = close.pct_change().dropna()
        if not returns.empty:
            metrics["volatility_20"] = float(
                returns.rolling(window=20, min_periods=1).std().iloc[-1] * 100 if len(returns) >= 20 else returns.std() * 100
            )

    if "rsi" in analytics:
        metrics["rsi"] = _compute_rsi(close)

    if "macd" in analytics:
        macd_data = _compute_macd(close)
        metrics.update(macd_data)

    if "bollinger" in analytics:
        bb_data = _compute_bollinger_bands(close)
        metrics.update({f"bb_{k}": v for k, v in bb_data.items()})

    if "volume" in analytics and not volume.empty:
        metrics["avg_volume"] = float(volume.mean())
        metrics["volume_ratio"] = float(volume.iloc[-1] / volume.mean()) if volume.mean() > 0 else 1.0

    return ticker, metrics


def compute_analytics(stock_data: Dict[str, List[Dict]], macro_data: Dict[str, List[Dict]], analytics: List[str]) -> Dict:
    logger.info("Computing analytics for %d tickers", len(stock_data))
    per_ticker: Dict[str, Dict] = {}
    with ProcessPoolExecutor(max_workers=settings.max_workers) as executor:
        futures = executor.map(_compute_for_ticker, [(ticker, records, analytics) for ticker, records in stock_data.items()])
        for ticker, metrics in futures:
            per_ticker[ticker] = metrics

    correlations = {}
    if "correlation" in analytics and len(stock_data) > 1:
        close_frames = []
        for ticker, records in stock_data.items():
            frame = records_to_frame(records)
            if "Close" in frame.columns and not frame.empty:
                close_frames.append(frame[["Close"]].rename(columns={"Close": ticker}))
        if close_frames:
            merged = pd.concat(close_frames, axis=1).dropna()
            if not merged.empty:
                corr_matrix = merged.corr()
                correlations = corr_matrix.to_dict()

    macro_summary = {}
    if macro_data:
        for series_id, records in macro_data.items():
            frame = records_to_frame(records)
            column = frame.columns[-1]
            macro_summary[series_id] = {
                "latest": float(frame[column].iloc[-1]),
                "mean": float(frame[column].mean()),
            }

    return {"per_ticker": per_ticker, "correlations": correlations, "macro_summary": macro_summary}

