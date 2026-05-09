from datetime import datetime
from pathlib import Path

import pandas as pd

from stock_screener.console_renderer import print_volume_report_tables
from stock_screener.report_builder import (
    build_daily_volume_data,
    build_volume_report_tables,
)


TICKERS = [
    "RKLB",
    # "MGA.TO",
    # "DEFI.NE",
    # "TEC.TO",
]

PERIOD = "6mo"
LOOKBACK_DAYS = 20


def save_report(df: pd.DataFrame, report_name: str) -> Path:
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    run_date = datetime.now().strftime("%Y-%m-%d")
    output_file = reports_dir / f"{report_name}_{run_date}.csv"

    df.to_csv(output_file, index=False)

    return output_file


def main() -> None:
    df = build_daily_volume_data(
        tickers=TICKERS,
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
    main()