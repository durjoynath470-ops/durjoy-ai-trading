import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from market_data import get_market_data

st.set_page_config(
    page_title="DURJOY AI TRADING SYSTEM",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 DURJOY AI TRADING SYSTEM")
st.caption("Multi-Agent Forex Trading Dashboard")

# Trading Pair
pairs = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

col1, col2 = st.columns(2)

with col1:
    pair = st.selectbox("Select Trading Pair", pairs)

with col2:
    timeframe = st.selectbox(
        "Select Timeframe",
        ["15m", "30m", "1h", "1d"]
    )

st.divider()

# Market Data
st.header("📊 Market Data")

@st.cache_data(ttl=60)
def load_data(pair, timeframe):
    return get_market_data(pair, timeframe)

if st.button("🔄 Refresh Market Data"):
    st.cache_data.clear()

try:
    data = load_data(pair, timeframe)

    if data is not None and not data.empty:

        latest = data.iloc[-1]

        price = float(latest["Close"])

        c1, c2, c3 = st.columns(3)

        c1.metric("Current Price", f"{price:.5f}")
        c2.metric("High", f"{float(latest['High']):.5f}")
        c3.metric("Low", f"{float(latest['Low']):.5f}")

        st.subheader(f"{pair} Candlestick Chart")

        fig = go.Figure(data=[
            go.Candlestick(
                x=data.index,
                open=data["Open"],
                high=data["High"],
                low=data["Low"],
                close=data["Close"]
            )
        ])

        fig.update_layout(
            height=500,
            xaxis_rangeslider_visible=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.success("Market Data Connected!")

    else:
        st.warning(
            "Market Data Unavailable. "
            "Try another pair or timeframe."
        )

except Exception as e:
    st.error(f"Market Data Error: {e}")

st.divider()

# AI Agents
st.header("🤖 DURJOY AI AGENTS")

agents = [
    "Forex Pair Selector",
    "Fundamental Analyst",
    "Strategy Research & Backtesting",
    "Technical Analyst",
    "Entry & Exit Signal",
    "Risk Management",
    "Final Decision Maker",
    "Performance Analyst"
]

for i in range(0, len(agents), 2):
    col1, col2 = st.columns(2)

    col1.info(f"Agent {i+1}: {agents[i]}")

    if i + 1 < len(agents):
        col2.info(f"Agent {i+2}: {agents[i+1]}")

st.divider()

# Risk Calculator
st.header("🛡️ Risk Management")

balance = st.number_input(
    "Account Balance ($)",
    min_value=1.0,
    value=100.0
)

risk = st.number_input(
    "Risk Per Trade (%)",
    min_value=0.1,
    max_value=10.0,
    value=1.0
)

risk_amount = balance * risk / 100

st.metric(
    "Planned Risk Amount",
    f"${risk_amount:.2f}"
)

# Trade Planner
st.header("🎯 Trade Planner")

entry = st.number_input("Entry Price", min_value=0.0)
sl = st.number_input("Stop Loss", min_value=0.0)
tp = st.number_input("Take Profit", min_value=0.0)

if entry > 0 and sl > 0 and tp > 0:

    sl_distance = abs(entry - sl)
    tp_distance = abs(tp - entry)

    if sl_distance > 0:

        rr = tp_distance / sl_distance

        st.metric(
            "Risk Reward Ratio",
            f"1:{rr:.2f}"
        )

        if rr >= 3:
            st.success("RR Target Achieved")
        else:
            st.warning("RR is below 1:3")

st.divider()

st.warning(
    "Educational system only. "
    "AI agents are not fully operational yet. "
    "No automatic trades are executed."
)

st.caption(
    "Yahoo Finance data may be delayed or unavailable. "
    "This is not verified broker live data."
)
