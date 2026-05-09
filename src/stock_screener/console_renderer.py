import pandas as pd


def print_volume_report_tables(tables: dict[str, pd.DataFrame]) -> None:
    historical = tables["historical"]
    latest = tables["latest"]
    trade_signals = tables["trade_signals"]
    watchlist_signals = tables["watchlist_signals"]

    print("\nLatest Daily Volume Summary")
    if not latest.empty:
        print(
            latest[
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
        print("No latest data available.")

    print("\nHistorical Volume Screener")
    if not historical.empty:
        print(historical.tail(20))
    else:
        print("No historical data available.")

    if not trade_signals.empty:
        print("\nRecent trade signals:")
        print(
            trade_signals.tail(30)[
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

    if not watchlist_signals.empty:
        print("\nRecent watchlist signals:")
        print(
            watchlist_signals.tail(30)[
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
                    "recent_absorption_count",
                    "range_10d_pct",
                ]
            ]
        )

    if trade_signals.empty and watchlist_signals.empty:
        print("\nNo notable historical signals found.")