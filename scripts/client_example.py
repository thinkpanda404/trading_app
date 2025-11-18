#!/usr/bin/env python3
"""
Example Python client for interacting with the Distributed Financial Analytics Platform.

Usage:
    python scripts/client_example.py --master-url http://192.168.1.100:8000
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import requests

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


def submit_job(master_url: str, tickers: list, macros: list = None, start_date: str = None, end_date: str = None, analytics: list = None):
    """Submit a job to the distributed analytics platform."""
    if macros is None:
        macros = []
    if start_date is None:
        start_date = (date.today() - timedelta(days=365)).isoformat()
    if end_date is None:
        end_date = date.today().isoformat()
    if analytics is None:
        analytics = ["returns", "moving_average", "volatility", "rsi", "macd"]

    payload = {
        "tickers": tickers,
        "macro_series": macros,
        "start_date": start_date,
        "end_date": end_date,
        "analytics": analytics,
    }

    print(f"Submitting job to {master_url}/api/jobs...")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print()

    try:
        response = requests.post(f"{master_url}/api/jobs", json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()

        print("✅ Job completed successfully!")
        print()

        # Show worker journal
        journal = result.get("worker_journal", [])
        if journal:
            print("📋 Worker Journal:")
            print("-" * 80)
            task_types = ["fetch_stocks", "fetch_macros", "compute_analytics"]
            for i, entry in enumerate(journal):
                task_type = task_types[i] if i < len(task_types) else "unknown"
                print(f"Task: {task_type.replace('_', ' ').title()}")
                print(f"  Worker: {entry.get('worker_id', 'N/A')}")
                print(f"  Host: {entry.get('worker_host', 'N/A')}")
                print(f"  Status: {entry.get('status', 'N/A').upper()}")
                print(f"  Duration: {entry.get('duration_s', 0):.3f}s")
                if entry.get("error"):
                    print(f"  Error: {entry.get('error')}")
                print()

        # Show analytics summary
        analytics_result = result.get("analytics", {})
        per_ticker = analytics_result.get("per_ticker", {})
        if per_ticker:
            print("📊 Analytics Summary:")
            print("-" * 80)
            for ticker, metrics in per_ticker.items():
                print(f"\n{ticker}:")
                for key, value in metrics.items():
                    if isinstance(value, float):
                        print(f"  {key.replace('_', ' ').title()}: {value:.4f}")
                    else:
                        print(f"  {key.replace('_', ' ').title()}: {value}")

        # Show correlation matrix
        correlations = analytics_result.get("correlations", {})
        if correlations:
            print("\n🔗 Correlation Matrix:")
            print("-" * 80)
            import pandas as pd
            corr_df = pd.DataFrame(correlations)
            print(corr_df.to_string())

        return result

    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        if hasattr(e, "response") and e.response is not None:
            print(f"Response: {e.response.text}")
        return None


def list_workers(master_url: str):
    """List all registered workers."""
    try:
        response = requests.get(f"{master_url}/api/workers", timeout=5)
        response.raise_for_status()
        workers = response.json()

        print(f"👷 Registered Workers ({len(workers)}):")
        print("-" * 80)
        for worker in workers:
            print(f"  {worker['worker_id']}")
            print(f"    Host: {worker['host']}:{worker['port']}")
            print(f"    Last Heartbeat: {worker['last_heartbeat']:.0f}s ago")
            print()
        return workers
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Client for Distributed Financial Analytics Platform")
    parser.add_argument("--master-url", default="http://127.0.0.1:8000", help="Master API URL")
    parser.add_argument("--list-workers", action="store_true", help="List registered workers")
    parser.add_argument("--tickers", nargs="+", default=["AAPL", "MSFT"], help="Stock tickers to analyze")
    parser.add_argument("--macros", nargs="+", default=["CPIAUCSL"], help="Macro series (FRED)")
    parser.add_argument("--start-date", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", help="End date (YYYY-MM-DD)")
    parser.add_argument(
        "--analytics",
        nargs="+",
        default=["returns", "moving_average", "volatility", "rsi", "macd", "correlation"],
        help="Analytics to compute",
    )

    args = parser.parse_args()

    if args.list_workers:
        list_workers(args.master_url)
    else:
        submit_job(
            master_url=args.master_url,
            tickers=args.tickers,
            macros=args.macros,
            start_date=args.start_date,
            end_date=args.end_date,
            analytics=args.analytics,
        )


if __name__ == "__main__":
    main()

