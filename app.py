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
st.caption("Technical Analysis Intelligence Engine V3.0")

# PAIR SELECTION
st.header("📊 FOREX MARKET ANALYSIS")

pairs = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

c1, c2 = st.columns(2)

with c1:
    pair = st.selectbox("Select Forex Pair", pairs)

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
        st.error("Market Data Unavailable")
        st.stop()

except Exception as e:
    st.error(f"Market Data Error: {e}")
    st.stop()


# TECHNICAL INDICATORS

def calculate_indicators(df):

    df = df.copy()

    close = df["Close"]

    # EMA
    df["EMA20"] = close.ewm(
        span=20,
        adjust=False
    ).mean()

    df["EMA50"] = close.ewm(
        span=50,
        adjust=False
    ).mean()

    df["EMA200"] = close.ewm(
        span=200,
        adjust=False
    ).mean()

    # RSI
    delta = close.diff()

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

    df["RSI"] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = close.ewm(
        span=12,
        adjust=False
    ).mean()

    ema26 = close.ewm(
        span=26,
        adjust=False
    ).mean()

    df["MACD"] = ema12 - ema26

    df["MACD_SIGNAL"] = df["MACD"].ewm(
        span=9,
        adjust=False
    ).mean()

    # SWING HIGH / LOW
    df["SWING_HIGH"] = df["High"].shift(1).rolling(10).max()
    df["SWING_LOW"] = df["Low"].shift(1).rolling(10).min()

    # BOS
    df["BULLISH_BOS"] = close > df["SWING_HIGH"]
    df["BEARISH_BOS"] = close < df["SWING_LOW"]

    # CHOCH (simplified)
    previous_bullish = (
        (df["EMA20"].shift(1) > df["EMA50"].shift(1))
    )

    previous_bearish = (
        (df["EMA20"].shift(1) < df["EMA50"].shift(1))
    )

    current_bullish = df["EMA20"] > df["EMA50"]
    current_bearish = df["EMA20"] < df["EMA50"]

    df["BULLISH_CHOCH"] = previous_bearish & current_bullish
    df["BEARISH_CHOCH"] = previous_bullish & current_bearish

    return df


data = calculate_indicators(data)

latest = data.iloc[-1]

# MARKET OVERVIEW

st.divider()
st.header("📈 MARKET OVERVIEW")

c1, c2, c3 = st.columns(3)

c1.metric("Current Price", f"{latest['Close']:.5f}")
c2.metric("EMA 20", f"{latest['EMA20']:.5f}")
c3.metric("EMA 50", f"{latest['EMA50']:.5f}")

c1, c2, c3 = st.columns(3)

c1.metric("EMA 200", f"{latest['EMA200']:.5f}")
c2.metric("RSI", f"{latest['RSI']:.2f}")
c3.metric("MACD", f"{latest['MACD']:.5f}")


# TREND DETECTION

if (
    latest["EMA20"] > latest["EMA50"]
    and latest["EMA50"] > latest["EMA200"]
):
    trend = "BULLISH 🟢"

elif (
    latest["EMA20"] < latest["EMA50"]
    and latest["EMA50"] < latest["EMA200"]
):
    trend = "BEARISH 🔴"

else:
    trend = "SIDEWAYS 🟡"


st.subheader("Market Trend")
st.info(trend)


# SIGNAL ENGINE

buy_conditions = (
    latest["EMA20"] > latest["EMA50"]
    and latest["Close"] > latest["EMA200"]
    and latest["RSI"] > 50
    and latest["MACD"] > latest["MACD_SIGNAL"]
)

sell_conditions = (
    latest["EMA20"] < latest["EMA50"]
    and latest["Close"] < latest["EMA200"]
    and latest["RSI"] < 50
    and latest["MACD"] < latest["MACD_SIGNAL"]
)

if buy_conditions:
    signal = "BUY 🟢"

elif sell_conditions:
    signal = "SELL 🔴"

else:
    signal = "WAIT 🟡"


# TECHNICAL ANALYSIS DASHBOARD

st.divider()
st.header("🧠 TECHNICAL ANALYST AI")

c1, c2 = st.columns(2)

c1.metric("Technical Signal", signal)
c2.metric("Market Trend", trend)

st.subheader("Market Structure")

if bool(latest["BULLISH_BOS"]):
    st.success("Bullish BOS detected")

elif bool(latest["BEARISH_BOS"]):
    st.error("Bearish BOS detected")

else:
    st.info("No new BOS detected")

if bool(latest["BULLISH_CHOCH"]):
    st.success("Bullish CHOCH detected")

elif bool(latest["BEARISH_CHOCH"]):
    st.error("Bearish CHOCH detected")

else:
    st.info("No new CHOCH detected")


# CHART

st.divider()
st.header("📉 TECHNICAL CHART")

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

for column, name in [
    ("EMA20", "EMA 20"),
    ("EMA50", "EMA 50"),
    ("EMA200", "EMA 200")
]:

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data[column],
            name=name
        )
    )

fig.update_layout(
    height=600,
    xaxis_rangeslider_visible=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# RSI CHART

st.subheader("RSI Indicator")

rsi_fig = go.Figure()

rsi_fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["RSI"],
        name="RSI 14"
    )
)

rsi_fig.add_hline(y=70)
rsi_fig.add_hline(y=30)

rsi_fig.update_layout(height=300)

st.plotly_chart(
    rsi_fig,
    use_container_width=True
)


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
    value=0.0
)

sl = st.number_input(
    "Stop Loss",
    min_value=0.0,
    value=0.0
)

tp = st.number_input(
    "Take Profit",
    min_value=0.0,
    value=0.0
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

st.metric("Risk Amount", f"${risk_amount:.2f}")

if entry > 0 and sl > 0 and tp > 0:

    valid = (
        (direction == "BUY" and sl < entry < tp)
        or
        (direction == "SELL" and tp < entry < sl)
    )

    if valid:

        rr = abs(tp - entry) / abs(entry - sl)

        st.metric("Risk Reward Ratio", f"1:{rr:.2f}")

    else:
        st.error("Invalid Entry / SL / TP")


# FINAL DECISION

st.divider()
st.header("📡 FINAL AI DECISION")

st.info(
    f"""
    Pair: {pair}

    Timeframe: {timeframe}

    Trend: {trend}

    Technical Signal: {signal}

    RSI: {latest['RSI']:.2f}

    MACD: {latest['MACD']:.5f}
    """
)

st.warning(
    "This is a rule-based technical analysis prototype, "
    "not a fully connected AI system. "
    "Signals are not guaranteed to be profitable. "
    "No real trades are executed."
)

st.caption("DURJOY AI TRADING SYSTEM | Version 3.0")
