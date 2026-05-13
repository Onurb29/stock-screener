import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 300)
pd.set_option("display.max_colwidth", 160)

from stock_screener.database import initialize_database
from stock_screener.report_builder import (
    build_combined_signal_data,
    build_combined_report_tables,
)
from stock_screener.ticker_repository import get_active_tickers, get_ticker_metadata

SELECTED_TICKER: str | None = None

PERIOD = "2y"
LOOKBACK_DAYS = 20
DEFAULT_BENCHMARK_TICKER = "SPY"
DEFAULT_BENCHMARK_NAME = "spy"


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

    benchmark_ticker = DEFAULT_BENCHMARK_TICKER
    benchmark_name = DEFAULT_BENCHMARK_NAME

    if ticker_metadata is not None and ticker_metadata["benchmark"]:
        benchmark_ticker = ticker_metadata["benchmark"]
        benchmark_name = benchmark_ticker.lower().replace(".", "_").replace("-", "_")

    df = build_combined_signal_data(
        tickers=[ticker_to_run],
        period=PERIOD,
        lookback_days=LOOKBACK_DAYS,
        benchmark_ticker=benchmark_ticker,
        benchmark_name=benchmark_name,
    )

    if df.empty:
        print("No data to report.")
        return

    tables = build_combined_report_tables(df)

    output_file = save_report(
        df=tables["historical"],
        report_name="combined_signal_report",
    )

    print(f"\nSaved report to: {output_file}")

    latest_columns = [
        "date",
        "ticker",
        "Close",
        "Volume",
        "volume_multiple",
        "price_change_pct",
        "volume_signal",
        "pressure_signal",
        "setup_signal",
        "market_phase",
        "rsi_14",
        "stoch_rsi_k",
        "atr_14_pct",
        "macd_bullish",
        "obv_trend",
        "breakout_20d",
        "breakout_50d",
        "relative_strength_20d",
        "outperforming_benchmark_20d",
        "technical_score",
        "technical_rating",
        "risk_score",
        "risk_level",
        "what_matters",
        "why",
        "watch_next",
    ]

    print("\nLatest Summary")
    print(tables["latest_summary"][latest_columns])

    diagnosis_columns = [
        "date",
        "ticker",
        "technical_score",
        "technical_rating",
        "risk_score",
        "risk_level",
        "what_matters",
        "why",
        "watch_next",
    ]

    print("\nMachine Diagnosis")
    print(tables["latest_summary"][diagnosis_columns])

    if not tables["trade_signals"].empty:
        print("\nRecent Trade Signals")
        print(
            tables["trade_signals"].tail(30)[
                [
                    "date",
                    "ticker",
                    "Close",
                    "Volume",
                    "volume_multiple",
                    "price_change_pct",
                    "volume_signal",
                    "pressure_signal",
                    "setup_signal",
                ]
            ]
        )

    if not tables["watchlist_signals"].empty:
        print("\nRecent Watchlist Signals")
        print(
            tables["watchlist_signals"].tail(30)[
                [
                    "date",
                    "ticker",
                    "Close",
                    "Volume",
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

    if not tables["technical_setups"].empty:
        print("\nRecent Technical Setups")
        print(
            tables["technical_setups"].tail(30)[
                [
                    "date",
                    "ticker",
                    "Close",
                    "rsi_14",
                    "stoch_rsi_k",
                    "atr_14_pct",
                    "new_breakout_20d",
                    "new_breakout_50d",
                    "macd_bullish_cross",
                    "obv_trend_turn_positive",
                    "strong_relative_strength_turn_positive",
                    "relative_strength_20d",
                ]
            ]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run stock screener for one ticker.")
    parser.add_argument(
        "--ticker",
        type=str,
        help="Active watchlist ticker symbol to analyze (example: RKLB).",
    )
    args = parser.parse_args()

    main(selected_ticker=args.ticker)
