import pandas as pd

from stock_screener.data_fetcher import fetch_daily_data
from stock_screener.indicators import add_all_indicators
from stock_screener.signal_score import add_signal_score
from stock_screener.volume_signals import (
    add_volume_signals,
    analyze_historical_volume,
    get_trade_alerts,
    get_watchlist_alerts,
)


def build_daily_volume_data(
    tickers: list[str],
    period: str = "6mo",
    lookback_days: int = 20,
) -> pd.DataFrame:
    all_results = []

    for ticker in tickers:
        try:
            result = analyze_historical_volume(
                ticker=ticker,
                period=period,
                lookback_days=lookback_days,
            )
            all_results.append(result)
        except Exception as error:
            print(f"Error processing {ticker}: {error}")

    if not all_results:
        return pd.DataFrame()

    return pd.concat(all_results, ignore_index=True)


def build_volume_report_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    if df.empty:
        return {
            "historical": pd.DataFrame(),
            "latest": pd.DataFrame(),
            "trade_signals": pd.DataFrame(),
            "watchlist_signals": pd.DataFrame(),
        }

    latest = (
        df.sort_values(["ticker", "date"])
        .groupby("ticker", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )

    trade_signals = get_trade_alerts(df)
    watchlist_signals = get_watchlist_alerts(df)

    return {
        "historical": df.reset_index(drop=True),
        "latest": latest,
        "trade_signals": trade_signals.reset_index(drop=True),
        "watchlist_signals": watchlist_signals.reset_index(drop=True),
    }


def build_combined_signal_data(
    tickers: list[str],
    period: str = "2y",
    lookback_days: int = 20,
    benchmark_ticker: str = "SPY",
    benchmark_name: str = "spy",
) -> pd.DataFrame:
    benchmark_data = fetch_daily_data(
        ticker=benchmark_ticker,
        period=period,
    )

    all_results = []

    for ticker in tickers:
        try:
            data = fetch_daily_data(
                ticker=ticker,
                period=period,
            )

            data = add_volume_signals(
                data=data,
                lookback_days=lookback_days,
            )

            data = add_all_indicators(
                data=data,
                benchmark_data=benchmark_data,
                benchmark_name=benchmark_name,
            )

            data = add_signal_score(data)
            data = data.reset_index(drop=True)

            all_results.append(data)

        except Exception as error:
            print(f"Error processing {ticker}: {error}")

    if not all_results:
        return pd.DataFrame()

    return pd.concat(all_results, ignore_index=True)


def build_combined_report_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    if df.empty:
        return {
            "historical": pd.DataFrame(),
            "latest_summary": pd.DataFrame(),
            "trade_signals": pd.DataFrame(),
            "watchlist_signals": pd.DataFrame(),
            "technical_setups": pd.DataFrame(),
        }

    latest_summary = (
        df.sort_values(["ticker", "date"])
        .groupby("ticker", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )

    trade_signals = df[
        (df["volume_signal"].isin(["Volume spike", "Major volume spike"]))
        | (df["pressure_signal"].isin(["Bullish pressure", "Bearish pressure"]))
    ].reset_index(drop=True)

    watchlist_signals = df[
        (df["setup_signal"] == "Possible absorption")
        | (df["market_phase"] == "Possible accumulation zone")
    ].reset_index(drop=True)

    technical_setups = df[
        (df["new_breakout_20d"])
        | (df["new_breakout_50d"])
        | (df["macd_bullish_cross"])
        | (df["obv_trend_turn_positive"])
        | (df["strong_relative_strength_turn_positive"])
        | (
            (df["volume_multiple"] >= 1.5)
            & (df["pressure_signal"] == "Bullish pressure")
        )
    ].reset_index(drop=True)

    return {
        "historical": df.reset_index(drop=True),
        "latest_summary": latest_summary,
        "trade_signals": trade_signals,
        "watchlist_signals": watchlist_signals,
        "technical_setups": technical_setups,
    }


# Test function to run the module independently and verify the output.
# Run from project root:
# poetry run python -m stock_screener.report_builder

def test_report_builder() -> None:
    tickers = ["RKLB"]

    df = build_daily_volume_data(
        tickers=tickers,
        period="6mo",
        lookback_days=20,
    )

    print("\nReport builder test")

    if df.empty:
        print("No data returned.")
        return

    tables = build_volume_report_tables(df)

    expected_tables = [
        "historical",
        "latest",
        "trade_signals",
        "watchlist_signals",
    ]

    print("\nAvailable tables:")
    for table_name in expected_tables:
        table = tables.get(table_name)

        if table is None:
            print(f"{table_name}: MISSING")
        else:
            print(f"{table_name}: {len(table)} rows")

    print("\nLatest table:")
    print(
        tables["latest"][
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

    print("\nRecent trade signals:")
    print(
        tables["trade_signals"].tail(10)[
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

    print("\nRecent watchlist signals:")
    print(
        tables["watchlist_signals"].tail(10)[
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


if __name__ == "__main__":
    test_report_builder()
