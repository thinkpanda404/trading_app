from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from common.config import get_settings
from common.serializers import records_to_frame

settings = get_settings()
MASTER_API = os.getenv("MASTER_API_URL", f"{settings.master_url}")

st.set_page_config(page_title="Distributed Finance Dashboard", layout="wide")
st.title("Distributed Financial Analytics Platform")
st.caption("Master orchestrator + worker farm for stock & macro analytics")

if "last_result" not in st.session_state:
    st.session_state["last_result"] = None


@st.cache_data(ttl=30)
def get_workers() -> List[Dict]:
    try:
        resp = requests.get(f"{MASTER_API}/api/workers", timeout=5)
        resp.raise_for_status()
        # FastAPI automatically serializes dataclasses; ensure list
        return resp.json()
    except Exception:
        return []


default_start = date.today() - timedelta(days=365)
default_end = date.today()

nav_options = ["Dashboard", "Visualizations", "Worker Journal"]
submit = False
tickers: List[str] = []
macros: List[str] = []
start = default_start
end = default_end
analytics = ["returns", "moving_average", "volatility"]

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", nav_options, label_visibility="collapsed")
    if page == "Dashboard":
        st.header("Job Parameters")
        
        # Example presets
        st.subheader("📋 Quick Examples")
        preset_col1, preset_col2 = st.columns(2)
        with preset_col1:
            if st.button("Tech Stocks", use_container_width=True):
                st.session_state["preset"] = {
                    "tickers": ["AAPL", "MSFT", "GOOGL"],
                    "macros": ["CPIAUCSL"],
                    "start": date.today() - timedelta(days=365),
                    "end": date.today(),
                    "analytics": ["returns", "moving_average", "volatility", "rsi", "macd", "bollinger", "correlation"],
                }
                st.rerun()
        with preset_col2:
            if st.button("Mega Caps", use_container_width=True):
                st.session_state["preset"] = {
                    "tickers": ["AAPL", "MSFT", "AMZN", "TSLA"],
                    "macros": ["CPIAUCSL", "UNRATE"],
                    "start": date.today() - timedelta(days=730),
                    "end": date.today(),
                    "analytics": ["returns", "moving_average", "volatility", "rsi", "macd", "bollinger", "volume", "correlation"],
                }
                st.rerun()
        
        if st.button("Full Analysis", use_container_width=True):
            st.session_state["preset"] = {
                "tickers": ["AAPL", "MSFT", "GOOGL", "AMZN"],
                "macros": ["CPIAUCSL", "UNRATE", "FEDFUNDS"],
                "start": date.today() - timedelta(days=730),
                "end": date.today(),
                "analytics": ["returns", "moving_average", "volatility", "rsi", "macd", "bollinger", "volume", "correlation"],
            }
            st.rerun()
        
        # Apply preset if set
        preset = st.session_state.get("preset")
        if preset:
            tickers = st.multiselect("Stock Tickers", settings.default_tickers, default=preset["tickers"], key="preset_tickers")
            macros = st.multiselect("Macro Series (FRED)", settings.default_macros, default=preset["macros"], key="preset_macros")
            start = st.date_input("Start Date", preset["start"], key="preset_start")
            end = st.date_input("End Date", preset["end"], key="preset_end")
            analytics = st.multiselect(
                "Analytics",
                ["returns", "moving_average", "volatility", "rsi", "macd", "bollinger", "volume", "correlation"],
                default=preset["analytics"],
                key="preset_analytics",
            )
            if st.button("Clear Preset", use_container_width=True):
                st.session_state["preset"] = None
                st.rerun()
        else:
            tickers = st.multiselect("Stock Tickers", settings.default_tickers, default=settings.default_tickers[:2])
            macros = st.multiselect("Macro Series (FRED)", settings.default_macros, default=settings.default_macros[:1])
            start = st.date_input("Start Date", default_start)
            end = st.date_input("End Date", default_end)
            analytics = st.multiselect(
                "Analytics",
                ["returns", "moving_average", "volatility", "rsi", "macd", "bollinger", "volume", "correlation"],
                default=["returns", "moving_average", "volatility", "rsi", "macd"],
            )
        
        submit = st.button("🚀 Run Distributed Job", use_container_width=True, type="primary")
    else:
        st.info("Switch back to Dashboard to configure or run a new job.")

workers = get_workers()


def render_worker_status(worker_list: List[Dict]):
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Worker Pool")
        if worker_list:
            for worker in worker_list:
                st.write(
                    f"✅ `{worker['worker_id']}` @ {worker['host']}:{worker['port']} • last heartbeat {worker['last_heartbeat']:.0f}"
                )
        else:
            st.warning("No workers registered. Start at least one worker service.")
    with col2:
        st.subheader("Instructions")
        st.write("1. Start master API (`uvicorn master.api:app`).")
        st.write("2. Start worker(s) (`uvicorn worker.service:app --port 9001`).")
        st.write("3. Start this Streamlit app.")


def trigger_job() -> Optional[Dict]:
    if not workers:
        st.error("Cannot submit job without active workers.")
        return None
    if not tickers:
        st.error("Select at least one ticker.")
        return None
    payload = {
        "tickers": tickers,
        "macro_series": macros,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "analytics": analytics,
    }
    with st.spinner("Dispatching tasks to workers..."):
        try:
            resp = requests.post(f"{MASTER_API}/api/jobs", json=payload, timeout=120)
            resp.raise_for_status()
            result = resp.json()
            st.session_state["last_result"] = result
            return result
        except Exception as exc:
            st.exception(exc)
            return None


def render_dashboard():
    render_worker_status(workers)
    st.divider()
    st.subheader("Job Control")
    st.markdown(
        "Use the sidebar to configure tickers, macro series, date range, and analytics. "
        "After a job finishes, visit the **Visualizations** or **Worker Journal** pages via the navbar."
    )
    if submit:
        result = trigger_job()
        if result:
            st.success("Job completed successfully. Head to the Visualizations or Worker Journal pages to explore results.")
            st.json({"tickers": tickers, "macros": macros, "analytics": analytics})
    elif st.session_state["last_result"]:
        st.info("A previous job result is cached. Switch to the other pages to view it, or run a new job.")


def create_candlestick_chart(frame: pd.DataFrame, ticker: str, metrics: Dict) -> go.Figure:
    """Create Bloomberg-style candlestick chart with technical indicators"""
    has_ohlc = all(col in frame.columns for col in ["Open", "High", "Low", "Close"])
    has_volume = "Volume" in frame.columns
    
    # Determine subplot rows
    rows = 1
    if has_volume:
        rows += 1
    if "macd" in metrics:
        rows += 1
    if "rsi" in metrics:
        rows += 1
    
    fig = make_subplots(
        rows=rows,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.6] + [0.4 / (rows - 1)] * (rows - 1) if rows > 1 else [1.0],
        subplot_titles=([f"{ticker} Price"] + (["Volume"] if has_volume else []) + 
                       (["MACD"] if "macd" in metrics else []) + 
                       (["RSI"] if "rsi" in metrics else []))
    )
    
    # Main price chart
    if has_ohlc:
        fig.add_trace(
            go.Candlestick(
                x=frame.index,
                open=frame["Open"],
                high=frame["High"],
                low=frame["Low"],
                close=frame["Close"],
                name="Price",
                increasing_line_color="#00ff88",
                decreasing_line_color="#ff4444",
            ),
            row=1,
            col=1,
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=frame.index,
                y=frame["Close"],
                mode="lines",
                name="Close",
                line=dict(color="#00ff88", width=2),
            ),
            row=1,
            col=1,
        )
    
    # Add moving averages
    if "ma_20" in metrics:
        ma20 = frame["Close"].rolling(window=20, min_periods=1).mean()
        fig.add_trace(
            go.Scatter(x=frame.index, y=ma20, name="MA20", line=dict(color="#ffaa00", width=1, dash="dash")),
            row=1,
            col=1,
        )
    if "ma_50" in metrics:
        ma50 = frame["Close"].rolling(window=50, min_periods=1).mean()
        fig.add_trace(
            go.Scatter(x=frame.index, y=ma50, name="MA50", line=dict(color="#00aaff", width=1, dash="dash")),
            row=1,
            col=1,
        )
    
    # Bollinger Bands
    if "bb_upper" in metrics:
        bb_upper = pd.Series([metrics["bb_upper"]] * len(frame), index=frame.index)
        bb_lower = pd.Series([metrics["bb_lower"]] * len(frame), index=frame.index)
        fig.add_trace(go.Scatter(x=frame.index, y=bb_upper, name="BB Upper", line=dict(color="#888", width=1), showlegend=False), row=1, col=1)
        fig.add_trace(go.Scatter(x=frame.index, y=bb_lower, name="BB Lower", line=dict(color="#888", width=1), fill="tonexty", fillcolor="rgba(128,128,128,0.1)", showlegend=False), row=1, col=1)
    
    row_idx = 2
    
    # Volume
    if has_volume and not frame["Volume"].empty:
        colors = []
        for i in range(len(frame)):
            if has_ohlc:
                colors.append("#00ff88" if frame["Close"].iloc[i] >= frame["Open"].iloc[i] else "#ff4444")
            else:
                colors.append("#00ff88")
        fig.add_trace(
            go.Bar(x=frame.index, y=frame["Volume"], name="Volume", marker_color=colors, showlegend=False),
            row=row_idx,
            col=1,
        )
        row_idx += 1
    
    # MACD
    if "macd" in metrics and len(frame) > 26:
        close = frame["Close"]
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        
        fig.add_trace(go.Scatter(x=frame.index, y=macd, name="MACD", line=dict(color="#00ff88")), row=row_idx, col=1)
        fig.add_trace(go.Scatter(x=frame.index, y=signal, name="Signal", line=dict(color="#ff4444")), row=row_idx, col=1)
        fig.add_trace(go.Bar(x=frame.index, y=histogram, name="Histogram", marker_color=["#00ff88" if h >= 0 else "#ff4444" for h in histogram]), row=row_idx, col=1)
        fig.add_hline(y=0, line_dash="dash", line_color="gray", row=row_idx, col=1)
        row_idx += 1
    
    # RSI
    if "rsi" in metrics and len(frame) > 14:
        delta = frame["Close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        fig.add_trace(go.Scatter(x=frame.index, y=rsi, name="RSI", line=dict(color="#ffaa00")), row=row_idx, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought", row=row_idx, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold", row=row_idx, col=1)
        fig.add_hline(y=50, line_dash="dot", line_color="gray", row=row_idx, col=1)
    
    # Bloomberg-style dark theme
    fig.update_layout(
        template="plotly_dark",
        height=800,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font=dict(color="#ffffff", family="Arial"),
    )
    
    return fig


def render_visualizations():
    render_worker_status(workers)
    st.divider()
    st.subheader("📊 Market Analytics Dashboard")
    result = st.session_state.get("last_result")
    if not result:
        st.info("Run a job on the Dashboard first to generate visualizations.")
        return
    
    stocks = result.get("stocks", {})
    macros_data = result.get("macros", {})
    analytics_result = result.get("analytics", {})
    per_ticker = analytics_result.get("per_ticker", {})
    
    # Stock visualizations
    if stocks:
        for ticker, records in stocks.items():
            frame = records_to_frame(records)
            if frame.empty or "Close" not in frame.columns:
                st.warning(f"No data available for {ticker}.")
                continue
            
            metrics = per_ticker.get(ticker, {})
            
            # Key metrics cards
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                price = metrics.get("current_price", frame["Close"].iloc[-1] if not frame.empty else 0)
                change_pct = metrics.get("price_change_pct", 0)
                color = "#00ff88" if change_pct >= 0 else "#ff4444"
                st.metric(f"{ticker} Price", f"${price:.2f}", f"{change_pct:+.2f}%", delta_color="normal")
            
            with col2:
                st.metric("52W High", f"${metrics.get('high_52w', 0):.2f}")
            with col3:
                st.metric("52W Low", f"${metrics.get('low_52w', 0):.2f}")
            with col4:
                rsi = metrics.get("rsi", 50)
                rsi_color = "#ff4444" if rsi > 70 else "#00ff88" if rsi < 30 else "#ffaa00"
                st.metric("RSI", f"{rsi:.1f}", delta_color="off")
            with col5:
                vol = metrics.get("volatility_annual", 0)
                st.metric("Volatility", f"{vol:.1f}%")
            
            # Main chart
            fig = create_candlestick_chart(frame, ticker, metrics)
            st.plotly_chart(fig, use_container_width=True)
            
            # Technical metrics table
            with st.expander(f"📈 {ticker} Technical Indicators", expanded=False):
                tech_data = {
                    "Metric": [],
                    "Value": [],
                }
                for key, value in metrics.items():
                    if key not in ["current_price", "high_52w", "low_52w", "price_change_pct"]:
                        tech_data["Metric"].append(key.replace("_", " ").title())
                        if isinstance(value, float):
                            tech_data["Value"].append(f"{value:.4f}")
                        else:
                            tech_data["Value"].append(str(value))
                st.dataframe(pd.DataFrame(tech_data), use_container_width=True, hide_index=True)
            
            st.divider()
    
    # Correlation matrix
    if "correlations" in analytics_result and analytics_result["correlations"]:
        st.subheader("🔗 Correlation Matrix")
        corr_df = pd.DataFrame(analytics_result["correlations"])
        # Create heatmap
        fig_corr = go.Figure(
            data=go.Heatmap(
                z=corr_df.values,
                x=corr_df.columns,
                y=corr_df.index,
                colorscale="RdYlGn",
                zmid=0,
                text=corr_df.values,
                texttemplate="%{text:.2f}",
                textfont={"size": 12},
            )
        )
        fig_corr.update_layout(
            template="plotly_dark",
            height=400,
            plot_bgcolor="#0e1117",
            paper_bgcolor="#0e1117",
        )
        st.plotly_chart(fig_corr, use_container_width=True)
    
    # Macro series
    if macros_data:
        st.subheader("🌍 Macroeconomic Indicators")
        for series_id, records in macros_data.items():
            frame = records_to_frame(records)
            if frame.empty:
                continue
            value_column = frame.columns[-1]
            macro_summary = analytics_result.get("macro_summary", {}).get(series_id, {})
            
            col1, col2 = st.columns([3, 1])
            with col1:
                fig_macro = go.Figure()
                fig_macro.add_trace(
                    go.Scatter(
                        x=frame.index,
                        y=frame[value_column],
                        mode="lines",
                        name=series_id,
                        line=dict(color="#00aaff", width=2),
                    )
                )
                fig_macro.update_layout(
                    template="plotly_dark",
                    height=300,
                    title=series_id,
                    plot_bgcolor="#0e1117",
                    paper_bgcolor="#0e1117",
                    showlegend=False,
                )
                st.plotly_chart(fig_macro, use_container_width=True)
            with col2:
                st.metric("Latest", f"{macro_summary.get('latest', 0):.2f}")
                st.metric("Mean", f"{macro_summary.get('mean', 0):.2f}")


def render_worker_journal():
    render_worker_status(workers)
    st.divider()
    st.subheader("Worker Journal")
    result = st.session_state.get("last_result")
    if not result:
        st.info("Run a job on the Dashboard first to see worker activity.")
        return
    journal = result.get("worker_journal", [])
    if not journal:
        st.info("No journal entries for the last job.")
        return
    journal_summary = []
    task_types = ["fetch_stocks", "fetch_macros", "compute_analytics"]
    for i, entry in enumerate(journal):
        task_type = task_types[i] if i < len(task_types) else "unknown"
        journal_summary.append(
            {
                "Task": task_type.replace("_", " ").title(),
                "Worker": entry.get("worker_id", ""),
                "Status": entry.get("status", "").upper(),
                "Duration (s)": f"{entry.get('duration_s', 0):.3f}",
                "Error": entry.get("error", "")[:80] + "..." if entry.get("error") else "—",
            }
        )
    st.dataframe(pd.DataFrame(journal_summary), use_container_width=True)


if page == "Dashboard":
    render_dashboard()
elif page == "Visualizations":
    render_visualizations()
else:
    render_worker_journal()

