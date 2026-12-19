import yfinance as yf
import pandas as pd

PAIRS = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "XAUUSD": "XAUUSD=X"
}

def get_market_data(pair, timeframe="15m"):

    symbol = PAIRS.get(pair)

    if not symbol:
        return None

    try:
        data = yf.download(
            symbol,
            period="5d",
            interval=timeframe,
            progress=False
        )

        if data.empty:
            return None

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        return data.dropna()

    except Exception as e:
        print("Data Error:", e)
        return None


def get_all_pairs():

    results = {}

    for pair in PAIRS:

        data = get_market_data(pair)

        if data is not None and not data.empty:
            results[pair] = data

    return results
