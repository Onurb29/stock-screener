import pandas as pd
import yfinance as yf


def fetch_daily_data(ticker: str, period: str = "6mo") -> pd.DataFrame:
    data = yf.download(
        ticker,
        period=period,
        interval="1d",
        progress=False,
        auto_adjust=False,
    )

    if data.empty:
        raise ValueError(f"No data returned for {ticker}")

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.dropna().copy()
    data["ticker"] = ticker

    return data