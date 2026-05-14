from __future__ import annotations

import math
from flask import Flask, jsonify, render_template, request
import pandas as pd

from stock_screener.database import initialize_database
from stock_screener.report_builder import (
    build_combined_report_tables,
    build_combined_signal_data,
)
from stock_screener.ticker_repository import list_active_ticker_options
from stock_screener.ticker_repository import get_ticker_metadata

PERIOD = "2y"
LOOKBACK_DAYS = 20
DEFAULT_BENCHMARK_TICKER = "SPY"
DEFAULT_BENCHMARK_NAME = "spy"


def clean_json_value(value):
    if pd.isna(value):
        return None

    if isinstance(value, float) and not math.isfinite(value):
        return None

    return value


def dataframe_to_records(df: pd.DataFrame) -> list[dict]:
    if df.empty:
        return []

    serialized = df.copy()
    for column in serialized.columns:
        if pd.api.types.is_datetime64_any_dtype(serialized[column]):
            serialized[column] = serialized[column].astype(str)

    records = serialized.to_dict(orient="records")

    return [
        {
            key: clean_json_value(value)
            for key, value in row.items()
        }
        for row in records
    ]


def _resolve_report_context(ticker: str) -> tuple[str, str]:
    ticker_metadata = get_ticker_metadata(ticker)

    benchmark_ticker = DEFAULT_BENCHMARK_TICKER
    benchmark_name = DEFAULT_BENCHMARK_NAME

    if ticker_metadata is not None and ticker_metadata["benchmark"]:
        benchmark_ticker = ticker_metadata["benchmark"]
        benchmark_name = benchmark_ticker.lower().replace(".", "_").replace("-", "_")

    return benchmark_ticker, benchmark_name


def _build_tables_for_ticker(ticker: str) -> dict[str, pd.DataFrame]:
    benchmark_ticker, benchmark_name = _resolve_report_context(ticker)
    combined_data = build_combined_signal_data(
        tickers=[ticker],
        period=PERIOD,
        lookback_days=LOOKBACK_DAYS,
        benchmark_ticker=benchmark_ticker,
        benchmark_name=benchmark_name,
    )
    return build_combined_report_tables(combined_data)


def create_app() -> Flask:
    app = Flask(__name__)
    initialize_database()

    @app.get("/")
    def dashboard_home():
        return render_template("dashboard.html")

    @app.get("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.get("/api/tickers/options")
    def get_ticker_options():
        options = list_active_ticker_options()
        return jsonify(options)

    @app.get("/api/reports/<table_name>")
    def get_report_table(table_name: str):
        ticker = request.args.get("ticker", type=str)
        if not ticker:
            return jsonify({"error": "Query parameter 'ticker' is required."}), 400

        normalized_ticker = ticker.upper()
        options = list_active_ticker_options()
        active_tickers = {option["value"] for option in options}
        if normalized_ticker not in active_tickers:
            return jsonify({"error": f"Ticker '{normalized_ticker}' is not active."}), 404

        table_map = {
            "latest-summary": "latest_summary",
            "trade-signals": "trade_signals",
            "watchlist-signals": "watchlist_signals",
            "technical-setups": "technical_setups",
        }
        table_key = table_map.get(table_name)
        if table_key is None:
            return jsonify({"error": "Unknown report table."}), 404

        try:
            tables = _build_tables_for_ticker(normalized_ticker)
            table = tables.get(table_key, pd.DataFrame())
        except Exception as error:
            return jsonify({"error": str(error)}), 500

        return jsonify(
            {
                "ticker": normalized_ticker,
                "table": table_key,
                "rows": dataframe_to_records(table),
            }
        )

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
