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
st.header("FOREX MARKET ANALYSIS")

pairs = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

timeframes = ["M5", "M15", "M30", "H1", "D1"]

col1, col2 = st.columns(2)

with col1:
    pair = st.selectbox("Select Forex Pair", pairs)

with col2:
    timeframe = st.selectbox("Timeframe", timeframes)

st.divider()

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
            title=f"{pair} Market Chart",
            height=500,
            xaxis_rangeslider_visible=False
        )

        st.plotly_chart(fig, use_container_width=True)

        st.success("MARKET DATA CONNECTED")

    else:
        st.error("Market data unavailable")
        st.info("Try another timeframe or pair.")

except Exception as e:
    st.error("Market Data Error")
    st.exception(e)

st.divider()

st.header("🤖 DURJOY AI AGENTS")

agents = [
    "Forex Pair Selector",
    "Fundamental Analyst",
    "Strategy Research",
    "Technical Analyst",
    "Entry & Exit Signal",
    "Risk Management",
    "Final Decision Maker",
    "Performance Analyst"
]

for agent in agents:
    st.info(agent)

st.warning(
    "AI agents are not fully operational yet. "
    "No automatic trades are executed."
)
