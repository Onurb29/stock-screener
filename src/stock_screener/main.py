import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

from stock_screener.console_renderer import print_volume_report_tables
from stock_screener.database import initialize_database
from stock_screener.report_builder import (
    build_daily_volume_data,
    build_volume_report_tables,
)
from stock_screener.ticker_repository import get_active_tickers, get_ticker_metadata

SELECTED_TICKER: str | None = None

PERIOD = "6mo"
LOOKBACK_DAYS = 20


def save_report(df: pd.DataFrame, report_name: str) -> Path:
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    run_date = datetime.now().strftime("%Y-%m-%d")
    output_file = reports_dir / f"{report_name}_{run_date}.csv"

    df.to_csv(output_file, index=False)
    return output_file


def resolve_selected_ticker(
    active_tickers: list[str],
    requested_ticker: str | None = None,
) -> str | None:
    if not active_tickers:
        return None

    candidate_ticker = requested_ticker or SELECTED_TICKER or active_tickers[0]
    selected_ticker = candidate_ticker.upper()

    if selected_ticker not in active_tickers:
        return None

    return selected_ticker


def main(selected_ticker: str | None = None) -> None:
    initialize_database()

    active_tickers = get_active_tickers()
    if not active_tickers:
        print("No active tickers in watchlist. Add one first.")
        return

    ticker_to_run = resolve_selected_ticker(
        active_tickers=active_tickers,
        requested_ticker=selected_ticker,
    )
    if ticker_to_run is None:
        candidate_ticker = selected_ticker or SELECTED_TICKER
        if candidate_ticker:
            print(f"Ticker '{candidate_ticker}' is not active in the watchlist.")
        else:
            print("No ticker selected.")
        return

    ticker_metadata = get_ticker_metadata(ticker_to_run)
    if ticker_metadata is not None:
        display_name = ticker_metadata["name"] or "Unknown name"
        display_sector = ticker_metadata["sector"] or "Unknown sector"
        display_benchmark = ticker_metadata["benchmark"] or "No benchmark"
        print(
            f"Running analysis for {ticker_to_run} ({display_name}) | "
            f"Sector: {display_sector} | Benchmark: {display_benchmark}"
        )

    df = build_daily_volume_data(
        tickers=[ticker_to_run],
        period=PERIOD,
        lookback_days=LOOKBACK_DAYS,
    )

    if df.empty:
        print("No data to report.")
        return

    tables = build_volume_report_tables(df)

    output_file = save_report(
        df=tables["historical"],
        report_name="historical_volume_screener",
    )

    print(f"\nSaved report to: {output_file}")
    print_volume_report_tables(tables)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run stock screener for one ticker.")
    parser.add_argument(
        "--ticker",
        type=str,
        help="Active watchlist ticker symbol to analyze (example: RKLB).",
    )
    args = parser.parse_args()

    main(selected_ticker=args.ticker)
