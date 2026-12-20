import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from market_data import get_market_data


# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="DURJOY AI TRADING SYSTEM",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 DURJOY AI TRADING SYSTEM")
st.caption("Advanced Forex Technical & SMC Analysis")

st.divider()


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("⚙️ Trading Settings")

pair = st.sidebar.selectbox(
    "Trading Pair",
    ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
)

timeframe = st.sidebar.selectbox(
    "Timeframe",
    ["15m", "30m", "1h", "1d"]
)

capital = st.sidebar.number_input(
    "Account Balance ($)",
    min_value=10.0,
    value=100.0
)

risk_percent = st.sidebar.slider(
    "Risk Per Trade (%)",
    0.1,
    3.0,
    1.0
)

rr_ratio = st.sidebar.selectbox(
    "Risk Reward",
    [2, 3, 4, 5],
    index=1
)


# =====================================
# MARKET DATA
# =====================================

st.header("📊 Market Data")

try:

    data = get_market_data(pair, timeframe)

    if data is None or data.empty:
        st.error("Market data is unavailable.")
        st.stop()

    data = data.copy()

    required = ["Open", "High", "Low", "Close"]

    for col in required:

        if col not in data.columns:
            st.error(f"Missing column: {col}")
            st.stop()

        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    data = data.dropna(subset=required)

    if len(data) < 30:
        st.warning("Not enough market data.")
        st.stop()

except Exception as e:

    st.error(f"Market Data Error: {e}")
    st.stop()


# =====================================
# TECHNICAL INDICATORS
# =====================================

data["EMA20"] = data["Close"].ewm(
    span=20,
    adjust=False
).mean()

data["EMA50"] = data["Close"].ewm(
    span=50,
    adjust=False
).mean()

data["EMA200"] = data["Close"].ewm(
    span=200,
    adjust=False
).mean()


# RSI

delta = data["Close"].diff()

gain = delta.clip(lower=0)

loss = -delta.clip(upper=0)

avg_gain = gain.ewm(
    alpha=1/14,
    adjust=False
).mean()

avg_loss = loss.ewm(
    alpha=1/14,
    adjust=False
).mean()

rs = avg_gain / avg_loss.replace(0, np.nan)

data["RSI"] = 100 - (100 / (1 + rs))

data["RSI"] = data["RSI"].fillna(50)


# MACD

ema12 = data["Close"].ewm(
    span=12,
    adjust=False
).mean()

ema26 = data["Close"].ewm(
    span=26,
    adjust=False
).mean()

data["MACD"] = ema12 - ema26

data["Signal"] = data["MACD"].ewm(
    span=9,
    adjust=False
).mean()


# =====================================
# SWING HIGH / LOW
# =====================================

data["SwingHigh"] = False
data["SwingLow"] = False

for i in range(2, len(data) - 2):

    high = data["High"].iloc[i]
    low = data["Low"].iloc[i]

    left_high = data["High"].iloc[i-2:i].max()
    right_high = data["High"].iloc[i+1:i+3].max()

    left_low = data["Low"].iloc[i-2:i].min()
    right_low = data["Low"].iloc[i+1:i+3].min()

    if high > left_high and high > right_high:
        data.loc[data.index[i], "SwingHigh"] = True

    if low < left_low and low < right_low:
        data.loc[data.index[i], "SwingLow"] = True


# =====================================
# BOS / CHOCH
# =====================================

data["BOS"] = ""
data["CHOCH"] = ""

last_high = None
last_low = None
trend = 0

for i in range(2, len(data)):

    pivot = i - 2

    if data["SwingHigh"].iloc[pivot]:
        last_high = data["High"].iloc[pivot]

    if data["SwingLow"].iloc[pivot]:
        last_low = data["Low"].iloc[pivot]

    close = data["Close"].iloc[i]

    if last_high is not None and close > last_high:

        if trend == -1:

            data.iloc[
                i,
                data.columns.get_loc("CHOCH")
            ] = "Bullish CHOCH"

        else:

            data.iloc[
                i,
                data.columns.get_loc("BOS")
            ] = "Bullish BOS"

        trend = 1
        last_high = None

    elif last_low is not None and close < last_low:

        if trend == 1:

            data
