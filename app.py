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
st.caption("Multi-Agent Forex Intelligence Platform")

# PAIR SELECTION
st.header("📊 FOREX MARKET ANALYSIS")

pairs = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

col1, col2 = st.columns(2)

with col1:
    pair = st.selectbox(
        "Select Forex Pair",
        pairs
    )

with col2:
    timeframe = st.selectbox(
        "Timeframe",
        ["15m", "30m", "1h", "1d"]
    )

# MARKET DATA
st.divider()

@st.cache_data(ttl=60)
def load_market_data(pair, timeframe):
    return get_market_data(pair, timeframe)

if st.button("🔄 Refresh Market Data"):
    st.cache_data.clear()

try:
    with st.spinner("Connecting to market data..."):
        data = load_market_data(pair, timeframe)

    if data is not None and not data.empty:

        latest = data.iloc[-1]

        price = float(latest["Close"])
        high = float(latest["High"])
        low = float(latest["Low"])

        c1, c2, c3 = st.columns(3)

        c1.metric("Current Price", f"{price:.5f}")
        c2.metric("High", f"{high:.5f}")
        c3.metric("Low", f"{low:.5f}")

        st.subheader(f"{pair} Candlestick Chart")

        fig = go.Figure(
            data=[
                go.Candlestick(
                    x=data.index,
                    open=data["Open"],
                    high=data["High"],
                    low=data["Low"],
                    close=data["Close"]
                )
            ]
        )

        fig.update_layout(
            height=500,
            xaxis_rangeslider_visible=False,
            template="plotly_dark"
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

# AI AGENTS
st.divider()

st.header("🤖 AI AGENT CONTROL CENTER")

agents = [
    "Forex Pair Selector",
    "Strategy Research AI",
    "Entry Signal AI",
    "Final Decision AI",
    "Fundamental Analyst",
    "Technical Analyst",
    "Risk Management AI",
    "Performance Analyst"
]

for i in range(0, len(agents), 2):

    col1, col2 = st.columns(2)

    col1.info(f"🟢 {agents[i]}")

    if i + 1 < len(agents):
        col2.info(f"🟢 {agents[i+1]}")

# TRADE PLANNER
st.divider()

st.header("🎯 TRADE PLANNER")

direction = st.selectbox(
    "Trade Direction",
    ["BUY", "SELL"]
)

entry = st.number_input(
    "Entry Price",
    min_value=0.0,
    value=0.0,
    format="%.5f"
)

sl = st.number_input(
    "Stop Loss",
    min_value=0.0,
    value=0.0,
    format="%.5f"
)

tp = st.number_input(
    "Take Profit",
    min_value=0.0,
    value=0.0,
    format="%.5f"
)

balance = st.number_input(
    "Account Balance ($)",
    min_value=1.0,
    value=100.0
)

risk = st.number_input(
    "Risk Percentage",
    min_value=0.1,
    max_value=10.0,
    value=1.0
)

risk_amount = balance * risk / 100

st.metric(
    "Risk Amount",
    f"${risk_amount:.2f}"
)

# RISK REWARD
if entry > 0 and sl > 0 and tp > 0:

    valid = (
        (direction == "BUY" and sl < entry < tp)
        or
        (direction == "SELL" and tp < entry < sl)
    )

    if valid:

        sl_distance = abs(entry - sl)
        tp_distance = abs(tp - entry)

        rr = tp_distance / sl_distance

        st.metric(
            "Risk Reward Ratio",
            f"1:{rr:.2f}"
        )

        if rr >= 3:
            st.success("✅ RR Target Achieved")
        else:
            st.warning("RR is below 1:3")

    else:
        st.error("Check your Entry, Stop Loss and Take Profit prices.")

# FINAL DECISION
st.divider()

st.header("📡 FINAL AI DECISION")

if data is not None and not data.empty:

    st.success("Market data is available.")

    st.info(
        "Market data connection is working. "
        "AI analysis engine is not connected yet."
    )

else:

    st.warning(
        "WAITING FOR MARKET DATA CONNECTION"
    )

# DISCLAIMER
st.divider()

st.warning(
    "Educational dashboard only. "
    "AI agents are not fully operational yet. "
    "No real trades are executed."
)

st.caption(
    "Version 2.0 | DURJOY AI TRADING SYSTEM"
)

st.caption(
    "Yahoo Finance data may be delayed or unavailable. "
    "This is not verified broker live data."
)
