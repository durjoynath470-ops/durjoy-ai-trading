import yfinance as yf
import pandas as pd

PAIRS = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "JPY=X",
    "XAUUSD": "GC=F"
}

TIMEFRAMES = {
    "M5": "5m",
    "M15": "15m",
    "M30": "30m",
    "H1": "60m",
    "D1": "1d"
}

def get_market_data(pair, timeframe="M15"):

    symbol = PAIRS.get(pair)
    interval = TIMEFRAMES.get(timeframe, timeframe)

    if not symbol:
        return None

    try:
        data = yf.download(
            symbol,
            period="5d",
            interval=interval,
            progress=False,
            auto_adjust=False
        )

        if data.empty:
            return None

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        return data.dropna()

    except Exception as e:
        print("ERROR:", e)
        return None
