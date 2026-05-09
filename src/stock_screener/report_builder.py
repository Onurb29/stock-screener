import pandas as pd

from stock_screener.volume_signals import (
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
        "historical": df,
        "latest": latest,
        "trade_signals": trade_signals.reset_index,
        "watchlist_signals": watchlist_signals.reset_index,
    }

# Test function to run the module independently and verify the output
# Run the script as module from the project root:
# poetry run python -m stock_screener.report_builder
# This test tells you:
# volume_signals.py is callable report_builder.py can combine the data
# the dictionary of tables is structured correctly
# latest/trade/watchlist tables are available for console or Flask rendering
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