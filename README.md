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
st.caption("Forex Market Analysis Dashboard")

pairs = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
timeframes = ["15m", "30m", "1h", "1d"]

col1, col2 = st.columns(2)

with col1:
pair = st.selectbox("Select Trading Pair", pairs)

with col2:
timeframe = st.selectbox("Select Timeframe", timeframes)

st.divider()
st.header("📊 LIVE MARKET DATA")

@st.cache_data(ttl=60)
def load_market(pair, timeframe):
return get_market_data(pair, timeframe)

if st.button("🔄 Refresh Market Data"):
st.cache_data.clear()

try:
data = load_market(pair, timeframe)

if data is not None and not data.empty:

    latest = data.iloc[-1]

    price = float(latest["Close"])
    high = float(latest["High"])
    low = float(latest["Low"])

    c1, c2, c3 = st.columns(3)

    c1.metric("Latest Price", f"{price:.5f}")
    c2.metric("High", f"{high:.5f}")
    c3.metric("Low", f"{low:.5f}")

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

    st.plotly_chart(fig, use_container_width=True)

    st.success("Market Data Connected!")

else:
    st.error("Market Data Unavailable")
    st.info("Try another pair or timeframe.")

except Exception as e:
st.error("Market Data Error")
st.code(str(e))

st.divider()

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

for i, agent in enumerate(agents):
st.info(f"Agent {i+1}: {agent}")

st.caption("These agents are currently dashboard placeholders.")

st.divider()

st.header("🛡️ RISK MANAGEMENT")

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

st.metric("Risk Amount", f"${risk_amount:.2f}")

st.divider()

st.header("🎯 TRADE PLANNER")

entry = st.number_input("Entry Price", min_value=0.0)
sl = st.number_input("Stop Loss", min_value=0.0)
tp = st.number_input("Take Profit", min_value=0.0)

if entry > 0 and sl > 0 and tp > 0:

sl_distance = abs(entry - sl)
tp_distance = abs(tp - entry)

if sl_distance > 0:

    rr = tp_distance / sl_distance

    st.metric("Risk Reward Ratio", f"1:{rr:.2f}")

    if rr >= 3:
        st.success("RR Target Achieved")
    else:
        st.warning("RR is below 1:3")

st.divider()

st.warning(
"Educational use only. "
"No automatic trading is enabled. "
"No guaranteed profits."
)

st.caption(
"Yahoo Finance data may be delayed or unavailable. "
"This is not verified broker live data."
)
