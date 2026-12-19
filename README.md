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

# Trading pairs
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
st.header("📊 Live Market Data")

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

        # Candlestick Chart
        st.subheader(f"{pair} Chart")

        fig = go.Figure(data=[
            go.Candlestick(
                x=data.index,
                open=data["Open"],
                high=data["High"],
                low=data["Low"],
                close=data["Close"],
                name=pair
            )
        ])

        fig.update_layout(
            height=500,
            xaxis_title="Time",
            yaxis_title="Price",
            xaxis_rangeslider_visible=False
        )

        st.plotly_chart(fig, use_container_width=True)

        st.success("Market data received successfully!")

    else:
        st.warning(
            "Market data unavailable. "
            "Please try another pair or timeframe."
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
    a, b = st.columns(2)

    a.info(f"Agent {i+1}: {agents[i]} — Development Pending")

    if i + 1 < len(agents):
        b.info(f"Agent {i+2}: {agents[i+1]} — Development Pending")

st.divider()

# Risk Calculator
st.header("🛡️ Risk Management Calculator")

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

st.metric("Maximum Planned Risk", f"${risk_amount:.2f}")

# Trade Planner
st.header("🎯 Trade Planner")

entry = st.number_input("Entry Price", min_value=0.0, value=0.0)
stop_loss = st.number_input("Stop Loss", min_value=0.0, value=0.0)
take_profit = st.number_input("Take Profit", min_value=0.0, value=0.0)

if entry > 0 and stop_loss > 0 and take_profit > 0:

    sl_distance = abs(entry - stop_loss)
    tp_distance = abs(take_profit - entry)

    if sl_distance > 0:
        rr = tp_distance / sl_distance

        st.metric("Risk Reward Ratio", f"1:{rr:.2f}")

        if rr >= 3:
            st.success("Risk Reward target is 1:3 or better.")
        else:
            st.warning("Risk Reward is below 1:3.")

st.divider()

st.warning(
    "Educational system only. "
    "The 8 agents are placeholders, not functioning AI agents yet. "
    "No automatic trades are executed."
)

st.caption(
    "Market data is supplied by Yahoo Finance and may be delayed "
    "or unavailable. It is not verified broker live data."
)
