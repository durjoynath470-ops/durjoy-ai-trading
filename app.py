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
st.caption("ADVANCED SMART MONEY CONCEPTS ENGINE V4.0")

# =========================
# MARKET SELECTION
# =========================

pairs = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

c1, c2 = st.columns(2)

with c1:
    pair = st.selectbox("Forex Pair", pairs)

with c2:
    timeframe = st.selectbox(
        "Timeframe",
        ["15m", "30m", "1h", "1d"]
    )

@st.cache_data(ttl=60)
def load_data(pair, timeframe):
    return get_market_data(pair, timeframe)

if st.button("🔄 Refresh Market Data"):
    st.cache_data.clear()

try:
    data = load_data(pair, timeframe)

    if data is None or data.empty:
        st.error("Market data unavailable")
        st.stop()

except Exception as e:
    st.error(f"Data Error: {e}")
    st.stop()

data = data.copy()

# =========================
# INDICATORS
# =========================

data["EMA20"] = data["Close"].ewm(span=20).mean()
data["EMA50"] = data["Close"].ewm(span=50).mean()
data["EMA200"] = data["Close"].ewm(span=200).mean()

delta = data["Close"].diff()

gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)

avg_gain = gain.ewm(
    alpha=1/14,
    min_periods=14,
    adjust=False
).mean()

avg_loss = loss.ewm(
    alpha=1/14,
    min_periods=14,
    adjust=False
).mean()

rs = avg_gain / avg_loss.replace(0, float("nan"))

data["RSI"] = 100 - (100 / (1 + rs))

# =========================
# SWING DETECTION
# =========================

data["SwingHigh"] = False
data["SwingLow"] = False

highs = data["High"].values
lows = data["Low"].values

for i in range(2, len(data) - 2):

    if (
        highs[i] > max(highs[i-2:i])
        and highs[i] > max(highs[i+1:i+3])
    ):
        data.iloc[
            i, data.columns.get_loc("SwingHigh")
        ] = True

    if (
        lows[i] < min(lows[i-2:i])
        and lows[i] < min(lows[i+1:i+3])
    ):
        data.iloc[
            i, data.columns.get_loc("SwingLow")
        ] = True

# =========================
# BOS AND CHOCH
# =========================

data["BOS"] = ""
data["CHOCH"] = ""

last_high = None
last_low = None

trend = "UNKNOWN"

for i in range(len(data)):

    row = data.iloc[i]

    if row["SwingHigh"]:
        last_high = row["High"]

    if row["SwingLow"]:
        last_low = row["Low"]

    if last_high is not None:

        if row["Close"] > last_high:

            if trend == "BEARISH":
                data.iloc[
                    i, data.columns.get_loc("CHOCH")
                ] = "Bullish CHOCH"

            else:
                data.iloc[
                    i, data.columns.get_loc("BOS")
                ] = "Bullish BOS"

            trend = "BULLISH"
            last_high = None

    if last_low is not None:

        if row["Close"] < last_low:

            if trend == "BULLISH":
                data.iloc[
                    i, data.columns.get_loc("CHOCH")
                ] = "Bearish CHOCH"

            else:
                data.iloc[
                    i, data.columns.get_loc("BOS")
                ] = "Bearish BOS"

            trend = "BEARISH"
            last_low = None

# =========================
# LIQUIDITY SWEEP
# =========================

data["Liquidity"] = ""

for i in range(1, len(data)):

    previous_high = data["High"].iloc[i-1]
    previous_low = data["Low"].iloc[i-1]

    row = data.iloc[i]

    if (
        row["High"] > previous_high
        and row["Close"] < previous_high
    ):
        data.iloc[
            i, data.columns.get_loc("Liquidity")
        ] = "Buy-side Sweep"

    elif (
        row["Low"] < previous_low
        and row["Close"] > previous_low
    ):
        data.iloc[
            i, data.columns.get_loc("Liquidity")
        ] = "Sell-side Sweep"

# =========================
# FAIR VALUE GAP
# =========================

data["FVG"] = ""

for i in range(2, len(data)):

    # Bullish FVG
    if data["Low"].iloc[i] > data["High"].iloc[i-2]:

        data.iloc[
            i, data.columns.get_loc("FVG")
        ] = "Bullish FVG"

    # Bearish FVG
    elif data["High"].iloc[i] < data["Low"].iloc[i-2]:

        data.iloc[
            i, data.columns.get_loc("FVG")
        ] = "Bearish FVG"

# =========================
# ORDER BLOCK
# =========================

data["OrderBlock"] = ""

for i in range(2, len(data)):

    bos = data["BOS"].iloc[i]
    choch = data["CHOCH"].iloc[i]

    direction = bos or choch

    if direction == "Bullish BOS" or direction == "Bullish CHOCH":

        for j in range(i-1, max(i-6, -1), -1):

            if data["Close"].iloc[j] < data["Open"].iloc[j]:

                data.iloc[
                    j, data.columns.get_loc("OrderBlock")
                ] = "Bullish OB"

                break

    elif direction == "Bearish BOS" or direction == "Bearish CHOCH":

        for j in range(i-1, max(i-6, -1), -1):

            if data["Close"].iloc[j] > data["Open"].iloc[j]:

                data.iloc[
                    j, data.columns.get_loc("OrderBlock")
                ] = "Bearish OB"

                break

# =========================
# MARKET DASHBOARD
# =========================

latest = data.iloc[-1]

st.divider()
st.header("📊 MARKET ANALYSIS")

c1, c2, c3 = st.columns(3)

c1.metric("Current Price", f"{latest['Close']:.5f}")
c2.metric("RSI", f"{latest['RSI']:.2f}")
c3.metric("EMA 20", f"{latest['EMA20']:.5f}")

# =========================
# SMC CHART
# =========================

st.divider()
st.header("🧠 ADVANCED SMC CHART")

fig = go.Figure()

fig.add_trace(
    go.Candlestick(
        x=data.index,
        open=data["Open"],
        high=data["High"],
        low=data["Low"],
        close=data["Close"],
        name="Price"
    )
)

# EMA
for col in ["EMA20", "EMA50", "EMA200"]:

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data[col],
            name=col
        )
    )

# Swing High
sh = data[data["SwingHigh"]]

fig.add_trace(
    go.Scatter(
        x=sh.index,
        y=sh["High"],
        mode="markers",
        name="Swing High",
        marker=dict(symbol="triangle-down", size=9)
    )
)

# Swing Low
sl = data[data["SwingLow"]]

fig.add_trace(
    go.Scatter(
        x=sl.index,
        y=sl["Low"],
        mode="markers",
        name="Swing Low",
        marker=dict(symbol="triangle-up", size=9)
    )
)

# BOS
bos = data[data["BOS"] != ""]

for idx, row in bos.iterrows():

    fig.add_annotation(
        x=idx,
        y=row["Close"],
        text=row["BOS"],
        showarrow=True,
        arrowhead=2
    )

# CHOCH
choch = data[data["CHOCH"] != ""]

for idx, row in choch.iterrows():

    fig.add_annotation(
        x=idx,
        y=row["Close"],
        text=row["CHOCH"],
        showarrow=True,
        arrowhead=2
    )

# FVG ZONES
for idx, row in data.iterrows():

    if row["FVG"] == "Bullish FVG":

        position = data.index.get_loc(idx)

        if position >= 2:
            fig.add_hrect(
                y0=data["High"].iloc[position-2],
                y1=row["Low"],
                opacity=0.15,
                line_width=0
            )

    elif row["FVG"] == "Bearish FVG":

        position = data.index.get_loc(idx)

        if position >= 2:
            fig.add_hrect(
                y0=row["High"],
                y1=data["Low"].iloc[position-2],
                opacity=0.15,
                line_width=0
            )

fig.update_layout(
    height=700,
    xaxis_rangeslider_visible=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =========================
# SMC RESULTS
# =========================

st.divider()
st.header("🎯 SMART MONEY ANALYSIS")

c1, c2 = st.columns(2)

with c1:

    st.subheader("BOS")

    if
