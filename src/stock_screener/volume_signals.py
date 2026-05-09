import pandas as pd

from stock_screener.data_fetcher import fetch_daily_data

# Run the script as module from the project root:
# poetry run python -m stock_screener.volume_signals 

DEFAULT_LOOKBACK_DAYS = 20

VOLUME_SIGNAL_COLUMNS = [
    "date",
    "ticker",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume",
    "avg_volume_20d",
    "volume_multiple",
    "previous_close",
    "price_change_pct",
    "daily_range_pct",
    "close_position",
    "volume_signal",
    "pressure_signal",
    "setup_signal",
    "market_phase",
    "recent_absorption_count",
    "range_10d_pct",
]

ROUNDING_RULES = {
    "open": 4,
    "high": 4,
    "low": 4,
    "close": 4,
    "avg_volume_20d": 0,
    "volume_multiple": 2,
    "previous_close": 4,
    "price_change_pct": 2,
    "daily_range_pct": 2,
    "close_position": 2,
    "recent_absorption_count": 0,
    "range_10d_pct": 2,
}


def add_volume_signals(
    data: pd.DataFrame,
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
) -> pd.DataFrame:
    data = data.copy()

    data["date"] = data.index.strftime("%Y-%m-%d")

    add_volume_metrics(data, lookback_days)
    add_pressure_metrics(data)
    add_absorption_signals(data)
    add_accumulation_phase(data)

    return data


def add_volume_metrics(data: pd.DataFrame, lookback_days: int) -> None:
    data["avg_volume_20d"] = data["Volume"].rolling(lookback_days).mean()
    data["volume_multiple"] = data["Volume"] / data["avg_volume_20d"]

    data["previous_close"] = data["Close"].shift(1)
    data["price_change_pct"] = (
        (data["Close"] - data["previous_close"]) / data["previous_close"]
    ) * 100

    data["daily_range_pct"] = ((data["High"] - data["Low"]) / data["Close"]) * 100

    data["close_position"] = (
        (data["Close"] - data["Low"]) / (data["High"] - data["Low"])
    )

    data["volume_signal"] = "Normal"

    data.loc[data["volume_multiple"] >= 1.5, "volume_signal"] = "Elevated volume"
    data.loc[data["volume_multiple"] >= 2.0, "volume_signal"] = "Volume spike"
    data.loc[data["volume_multiple"] >= 3.0, "volume_signal"] = "Major volume spike"


def add_pressure_metrics(data: pd.DataFrame) -> None:
    data["pressure_signal"] = ""

    data.loc[
        (data["volume_multiple"] >= 1.5) & (data["price_change_pct"] > 3),
        "pressure_signal",
    ] = "Bullish pressure"

    data.loc[
        (data["volume_multiple"] >= 1.5) & (data["price_change_pct"] < -3),
        "pressure_signal",
    ] = "Bearish pressure"


def add_absorption_signals(data: pd.DataFrame) -> None:
    data["setup_signal"] = ""

    data["previous_pressure_signal"] = data["pressure_signal"].shift(1)
    data["previous_low"] = data["Low"].shift(1)

    data.loc[
        (
            (data["previous_pressure_signal"] == "Bearish pressure")
            & (data["volume_multiple"] >= 3.0)
            & (data["price_change_pct"].between(-1.5, 1.5))
            & (data["Close"] >= data["previous_low"])
        ),
        "setup_signal",
    ] = "Possible absorption"


def add_accumulation_phase(data: pd.DataFrame) -> None:
    data["market_phase"] = ""

    data["absorption_flag"] = data["setup_signal"].eq("Possible absorption")

    data["recent_absorption_count"] = data["absorption_flag"].rolling(10).sum()

    data["range_10d_pct"] = (
        (data["High"].rolling(10).max() - data["Low"].rolling(10).min())
        / data["Close"]
    ) * 100

    data.loc[
        (
            (data["recent_absorption_count"] >= 1)
            & (data["range_10d_pct"] <= 20)
            & (data["Close"] >= data["Low"].rolling(10).min())
        ),
        "market_phase",
    ] = "Possible accumulation zone"


def analyze_historical_volume(
    ticker: str,
    period: str = "6mo",
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
) -> pd.DataFrame:
    data = fetch_daily_data(ticker=ticker, period=period)

    data = add_volume_signals(
        data=data,
        lookback_days=lookback_days,
    )

    return format_volume_signal_report(data)


def format_volume_signal_report(data: pd.DataFrame) -> pd.DataFrame:
    result = data[VOLUME_SIGNAL_COLUMNS].copy()

    result = result.rename(
        columns={
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume",
        }
    )

    result = result.round(ROUNDING_RULES)

    return result.dropna()


def get_trade_alerts(df: pd.DataFrame) -> pd.DataFrame:
    return df[
        (df["volume_signal"].isin(["Volume spike", "Major volume spike"]))
        | (df["pressure_signal"].isin(["Bullish pressure", "Bearish pressure"]))
    ]


def get_watchlist_alerts(df: pd.DataFrame) -> pd.DataFrame:
    return df[
        (df["setup_signal"] == "Possible absorption")
        | (df["market_phase"] == "Possible accumulation zone")
    ]
 
 # Test function to run the module independently and verify the output
def test_volume_signals() -> None:
    ticker = "RKLB"

    df = analyze_historical_volume(
        ticker=ticker,
        period="6mo",
        lookback_days=20,
    )

    print("\nVolume signal module test")
    print(df.tail(20))

    trade_alerts = get_trade_alerts(df)
    watchlist_alerts = get_watchlist_alerts(df)

    if not trade_alerts.empty:
        print("\nTrade alerts")
        print(
            trade_alerts.tail(20)[
                [
                    "date",
                    "ticker",
                    "close",
                    "volume",
                    "volume_multiple",
                    "price_change_pct",
                    "volume_signal",
                    "pressure_signal",
                    "setup_signal",
                ]
            ]
        )
    else:
        print("\nNo trade alerts found.")

    if not watchlist_alerts.empty:
        print("\nWatchlist alerts")
        print(
            watchlist_alerts.tail(20)[
                [
                    "date",
                    "ticker",
                    "close",
                    "volume",
                    "volume_multiple",
                    "price_change_pct",
                    "volume_signal",
                    "pressure_signal",
                    "setup_signal",
                    "market_phase",
                ]
            ]
        )
    else:
        print("\nNo watchlist alerts found.")


if __name__ == "__main__":
    test_volume_signals()