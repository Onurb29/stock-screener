from __future__ import annotations

import math
from flask import Flask, jsonify, render_template, request
import pandas as pd

from stock_screener.database import initialize_database
from stock_screener.report_builder import (
    build_combined_report_tables,
    build_combined_signal_data,
)
from stock_screener.ticker_profile import (
    classify_market_cap,
    fetch_market_cap,
    format_market_cap,
)
from stock_screener.ticker_repository import (
    activate_ticker,
    add_ticker,
    deactivate_ticker,
    get_all_tickers,
    get_ticker_metadata,
    list_active_ticker_options,
)

PERIOD = "2y"
LOOKBACK_DAYS = 20
DEFAULT_BENCHMARK_TICKER = "SPY"
DEFAULT_BENCHMARK_NAME = "spy"
DEFAULT_RANGE = "90d"
VALID_RANGES = {"30d", "90d", "all"}
RANGE_DAYS = {"30d": 30, "90d": 90}
RANGE_FILTERED_TABLES = {"trade_signals", "watchlist_signals", "technical_setups"}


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


def _normalize_range(range_value: str | None) -> str:
    if range_value is None:
        return DEFAULT_RANGE

    normalized = range_value.lower().strip()
    if normalized in VALID_RANGES:
        return normalized

    return DEFAULT_RANGE


def _filter_table_by_range(dataframe: pd.DataFrame, range_value: str) -> pd.DataFrame:
    if dataframe.empty or range_value == "all":
        return dataframe

    if "date" not in dataframe.columns:
        return dataframe

    days = RANGE_DAYS.get(range_value)
    if days is None:
        return dataframe

    date_series = pd.to_datetime(dataframe["date"], errors="coerce")
    max_date = date_series.max()
    if pd.isna(max_date):
        return dataframe

    cutoff = max_date - pd.Timedelta(days=days)
    filtered = dataframe.loc[date_series >= cutoff]
    return filtered.reset_index(drop=True)


def create_app() -> Flask:
    app = Flask(__name__)
    initialize_database()

    @app.get("/")
    def dashboard_home():
        selected_range = _normalize_range(request.args.get("range", type=str))
        return render_template("dashboard.html", initial_range=selected_range)

    @app.get("/dashboard")
    def dashboard():
        selected_range = _normalize_range(request.args.get("range", type=str))
        return render_template("dashboard.html", initial_range=selected_range)

    @app.get("/api/tickers/options")
    def get_ticker_options():
        options = list_active_ticker_options()
        return jsonify(options)

    @app.get("/api/ticker-profile")
    def get_ticker_profile():
        ticker = request.args.get("ticker", type=str)
        if not ticker:
            return jsonify({"error": "Query parameter 'ticker' is required."}), 400

        normalized_ticker = ticker.strip().upper()
        options = list_active_ticker_options()
        active_tickers = {option["value"] for option in options}
        if normalized_ticker not in active_tickers:
            return jsonify({"error": f"Ticker '{normalized_ticker}' is not active."}), 404

        market_cap = fetch_market_cap(normalized_ticker)
        size_class = classify_market_cap(market_cap)
        market_cap_formatted = format_market_cap(market_cap)

        return jsonify(
            {
                "ticker": normalized_ticker,
                "market_cap": clean_json_value(market_cap),
                "market_cap_formatted": market_cap_formatted,
                "market_cap_class": size_class,
            }
        )

    @app.get("/api/tickers")
    def get_tickers():
        tickers = get_all_tickers()
        return jsonify({"rows": tickers})

    @app.post("/api/tickers")
    def create_or_update_ticker():
        payload = request.get_json(silent=True) or {}
        ticker = str(payload.get("ticker", "")).strip().upper()
        if not ticker:
            return jsonify({"error": "Field 'ticker' is required."}), 400

        name = payload.get("name")
        sector = payload.get("sector")
        benchmark = payload.get("benchmark")

        try:
            add_ticker(
                ticker=ticker,
                name=name,
                sector=sector,
                benchmark=benchmark,
            )
        except Exception as error:
            return jsonify({"error": str(error)}), 500

        return jsonify({"ok": True, "ticker": ticker})

    @app.post("/api/tickers/<ticker>/activate")
    def set_ticker_active(ticker: str):
        normalized_ticker = ticker.strip().upper()
        if not normalized_ticker:
            return jsonify({"error": "Ticker is required."}), 400

        try:
            activate_ticker(normalized_ticker)
        except Exception as error:
            return jsonify({"error": str(error)}), 500

        return jsonify({"ok": True, "ticker": normalized_ticker, "active": True})

    @app.post("/api/tickers/<ticker>/deactivate")
    def set_ticker_inactive(ticker: str):
        normalized_ticker = ticker.strip().upper()
        if not normalized_ticker:
            return jsonify({"error": "Ticker is required."}), 400

        try:
            deactivate_ticker(normalized_ticker)
        except Exception as error:
            return jsonify({"error": str(error)}), 500

        return jsonify({"ok": True, "ticker": normalized_ticker, "active": False})

    @app.get("/api/reports/<table_name>")
    def get_report_table(table_name: str):
        ticker = request.args.get("ticker", type=str)
        if not ticker:
            return jsonify({"error": "Query parameter 'ticker' is required."}), 400
        selected_range = _normalize_range(request.args.get("range", type=str))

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
            if table_key in RANGE_FILTERED_TABLES:
                table = _filter_table_by_range(table, selected_range)
        except Exception as error:
            return jsonify({"error": str(error)}), 500

        return jsonify(
            {
                "ticker": normalized_ticker,
                "table": table_key,
                "range": selected_range,
                "rows": dataframe_to_records(table),
            }
        )

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
