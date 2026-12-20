import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from market_data import get_market_data


# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="DURJOY AI TRADING SYSTEM",
    page_icon="📈",
    layout="wide"
)


# =========================
# HEADER
# =========================

st.title("🚀 DURJOY AI TRADING SYSTEM")

st.caption(
    "Advanced Forex Technical Analysis & SMC Dashboard"
)

st.divider()


# =========================
# SIDEBAR
# =========================

st.sidebar.title("⚙️ Trading Settings")

pairs = {
    "EURUSD": "EURUSD",
    "GBPUSD": "GBPUSD",
    "USDJPY": "USDJPY",
    "XAUUSD": "XAUUSD"
}

pair = st.sidebar.selectbox(
    "Select Trading Pair",
    list(pairs.keys())
)

timeframe = st.sidebar.selectbox(
    "Select Timeframe",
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
    "Risk Reward Ratio",
    [2, 3, 4, 5],
    index=1
)


# =========================
# MARKET DATA
# =========================

st.subheader("📊 Market Overview")

try:

    data = get_market_data(pair, timeframe)

    if data is None or data.empty:

        st.error("Market data is not available.")

        st.stop()

    data = data.copy()

    required = ["Open", "High", "Low", "Close"]

    for col in required:

        if col not in data.columns:

            st.error(f"Missing market data column: {col}")

            st.stop()

    data = data.dropna(subset=required)

    if len(data) < 50:

        st.warning("Not enough market data for analysis.")

        st.stop()

except Exception as e:

    st.error(f"Market Data Error: {e}")

    st.stop()


# =========================
# INDICATORS
# =========================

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


# =========================
# MARKET STRUCTURE
# =========================

data["SwingHigh"] = False
data["SwingLow"] = False

data["BOS"] = ""
data["CHOCH"] = ""

last_high = None
last_low = None

trend = 0

for i in range(2, len(data) - 2):

    current_high = data["High"].iloc[i]

    current_low = data["Low"].iloc[i]

    previous_highs = data["High"].iloc[i-2:i]
    next_highs = data["High"].iloc[i+1:i+3]

    previous_lows = data["Low"].iloc[i-2:i]
    next_lows = data["Low"].iloc[i+1:i+3]

    is_swing_high = (
        current_high > previous_highs.max()
        and current_high > next_highs.max()
    )

    is_swing_low = (
        current_low < previous_lows.min()
        and current_low < next_lows.min()
    )

    if is_swing_high:

        data.iloc[
            i,
            data.columns.get_loc("SwingHigh")
        ] = True

    if is_swing_low:

        data.iloc[
            i,
            data.columns.get_loc("SwingLow")
        ] = True


# BOS / CHOCH

for i in range(len(data)):

    if i >= 2:

        if data["SwingHigh"].iloc[i-2]:

            last_high = data["High"].iloc[i-2]

        if data["SwingLow"].iloc[i-2]:

            last_low = data["Low"].iloc[i-2]

    close_price = data["Close"].iloc[i]

    if last_high is not None:

        if close_price > last_high:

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

    if last_low is not None:

        if close_price < last_low:

            if trend == 1:

                data.iloc[
                    i,
                    data.columns.get_loc("CHOCH")
                ] = "Bearish CHOCH"

            else:

                data.iloc[
                    i,
                    data.columns.get_loc("BOS")
                ] = "Bearish BOS"

            trend = -1

            last_low = None


# =========================
# LIQUIDITY SWEEP
# =========================

data["Liquidity"] = ""

for i in range(1, len(data)):

    previous_high = data["High"].iloc[i-1]

    previous_low = data["Low"].iloc[i-1]

    current_high = data["High"].iloc[i]

    current_low = data["Low"].iloc[i]

    current_close = data["Close"].iloc[i]

    if (
        current_high > previous_high
        and current_close < previous_high
    ):

        data.iloc[
            i,
            data.columns.get_loc("Liquidity")
        ] = "Buy Side Sweep"

    elif (
        current_low < previous_low
        and current_close > previous_low
    ):

        data.iloc[
            i,
            data.columns.get_loc("Liquidity")
        ] = "Sell Side Sweep"


# =========================
# FAIR VALUE GAP
# =========================

data["FVG"] = ""

data["FVG_Low"] = np.nan
data["FVG_High"] = np.nan

for i in range(2, len(data)):

    high_two = data["High"].iloc[i-2]

    low_two = data["Low"].iloc[i-2]

    current_high = data["High"].iloc[i]

    current_low = data["Low"].iloc[i]

    if current_low > high_two:

        data.iloc[
            i,
            data.columns.get_loc("FVG")
        ] = "Bullish FVG"

        data.iloc[
            i,
            data.columns.get_loc("FVG_Low")
        ] = high_two

        data.iloc[
            i,
            data.columns.get_loc("FVG_High")
        ] = current_low

    elif current_high < low_two:

        data.iloc[
            i,
            data.columns.get_loc("FVG")
        ] = "Bearish FVG"

        data.iloc[
            i,
            data.columns.get_loc("FVG_Low")
        ] = current_high

        data.iloc[
            i,
            data.columns.get_loc("FVG_High")
        ] = low_two


# =========================
# ORDER BLOCK
# =========================

data["OrderBlock"] = ""

data["OB_Low"] = np.nan
data["OB_High"] = np.nan

for i in range(5, len(data)):

    bos = data["BOS"].iloc[i]

    choch = data["CHOCH"].iloc[i]

    signal = bos if bos else choch

    if signal == "Bullish BOS" or signal == "Bullish CHOCH":

        for j in range(i-1, max(i-6, -1), -1):

            if data["Close"].iloc[j] < data["Open"].iloc[j]:

                data.iloc[
                    j,
                    data.columns.get_loc("OrderBlock")
                ] = "Bullish OB"

                data.iloc[
                    j,
                    data.columns.get_loc("OB_Low")
                ] = data["Low"].iloc[j]

                data.iloc[
                    j,
                    data.columns.get_loc("OB_High")
                ] = data["High"].iloc[j]

                break

    elif signal == "Bearish BOS" or signal == "Bearish CHOCH":

        for j in range(i-1, max(i-6, -1), -1):

            if data["Close"].iloc[j] > data["Open"].iloc[j]:

                data.iloc[
                    j,
                    data.columns.get_loc("OrderBlock")
                ] = "Bearish OB"

                data.iloc[
                    j,
                    data.columns.get_loc("OB_Low")
                ] = data["Low"].iloc[j]

                data.iloc[
                    j,
                    data.columns.get_loc("OB_High")
                ] = data["High"].iloc[j]

                break


# =========================
# MARKET DIRECTION
# =========================

latest = data.iloc[-1]

price = float(latest["Close"])

ema20 = float(latest["EMA20"])

ema50 = float(latest["EMA50"])

ema200 = float(latest["EMA200"])

rsi = float(latest["RSI"]) if pd.notna(latest["RSI"]) else 50

macd = float(latest["MACD"])

macd_signal = float(latest["Signal"])


if ema20 > ema50 > ema200:

    market_trend = "BULLISH"

elif ema20 < ema50 < ema200:

    market_trend = "BEARISH"

else:

    market_trend = "SIDEWAYS"


# =========================
# TRADE SIGNAL
# =========================

buy_score = 0
sell_score = 0

if ema20 > ema50:
    buy_score += 1

if ema20 < ema50:
    sell_score += 1

if price > ema200:
    buy_score += 1

if price < ema200:
    sell_score += 1

if rsi > 50:
    buy_score += 1

if rsi < 50:
    sell_score += 1

if macd > macd_signal:
    buy_score += 1

if macd < macd_signal:
    sell_score += 1

if latest["BOS"] == "Bullish BOS":
    buy_score += 2

if latest["BOS"] == "Bearish BOS":
    sell_score += 2

if latest["CHOCH"] == "Bullish CHOCH":
    buy_score += 2

if latest["CHOCH"] == "Bearish CHOCH":
    sell_score += 2


if buy_score >= 4 and buy_score > sell_score:

    trade_signal = "BUY"

elif sell_score >= 4 and sell_score > buy_score:

    trade_signal = "SELL"

else:

    trade_signal = "WAIT"


# =========================
# ENTRY / SL / TP
# =========================

recent_high = float(data["High"].tail(10).max())

recent_low = float(data["Low"].tail(10).min())

if trade_signal == "BUY":

    entry = price

    sl = recent_low

    if sl >= entry:
        sl = entry - (data["ATR"].iloc[-1] if "ATR" in data.columns else entry * 0.005)

    risk_distance = entry - sl

    tp = entry + risk_distance * rr_ratio

elif trade_signal == "SELL":

    entry = price

    sl = recent_high

    if sl <= entry:
        sl = entry + entry * 0.005

    risk_distance = sl - entry

    tp = entry - risk_distance * rr_ratio

else:

    entry = price
    sl = np.nan
    tp = np.nan
    risk_distance = np.nan


risk_amount = capital * risk_percent / 100


# =========================
# MARKET DASHBOARD
# =========================

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Current Price",
    f"{price:.5f}"
)

c2.metric(
    "Market Trend",
    market_trend
)

c3.metric(
    "RSI",
    f"{rsi:.2f}"
)

c4.metric(
    "Trading Signal",
    trade_signal
)

st.divider()


# =========================
# CHART
# =========================

st.subheader("📈 Advanced Market Chart")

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

fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["EMA20"],
        name="EMA 20",
        mode="lines"
    )
)

fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["EMA50"],
        name="EMA 50",
        mode="lines"
    )
)

fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["EMA200"],
        name="EMA 200",
        mode="lines"
    )
)

swing_high = data[data["SwingHigh"]]

fig.add_trace(
    go.Scatter(
        x=swing_high.index,
        y=swing_high["High"],
        mode="markers",
        name="Swing High",
        marker=dict(symbol="triangle-down", size=9)
    )
)

swing_low = data[data["SwingLow"]]

fig.add_trace(
    go.Scatter(
        x=swing_low.index,
        y=swing_low["Low"],
        mode="markers",
        name="Swing Low",
        marker=dict(symbol="triangle-up", size=9)
    )
)

fig.update_layout(
    height=700,
    xaxis_rangeslider_visible=False,
    template="plotly_dark"
)

st.plotly_chart(
    fig,
    use_container_width=True
)
