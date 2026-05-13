# Stock Screener

Python stock screener focused on volume behavior, technical signals, and accumulation-style setups.

## Features

- SQLite watchlist storage (`data/stock_screener.db`)
- Add / activate / deactivate ticker workflows
- Single-ticker analysis run path (CLI `--ticker`)
- Volume signal engine (spikes, pressure, absorption context)
- Technical indicators (RSI, Stoch RSI, ATR, OBV, MACD, breakouts, relative strength)
- Combined technical scoring and report export to CSV
- Flask API stub for dropdown ticker options

## Project Structure

`src/stock_screener/`

- `database.py` - SQLite connection and schema init
- `ticker_repository.py` - watchlist CRUD/query helpers
- `data_fetcher.py` - market data retrieval
- `volume_signals.py` - volume/pressure/setup signal logic
- `indicators.py` - technical indicator calculations
- `signal_score.py` - scoring and diagnostics
- `report_builder.py` - DataFrame/table orchestration
- `console_renderer.py` - terminal report output
- `main.py` - temporary console entrypoint
- `web_app.py` - Flask API stub

## Setup

```bash
poetry install
```

## Run (Console)

```bash
poetry run python -m stock_screener.main --ticker RKLB
```

If `--ticker` is omitted, the first active ticker in the DB is used.

## Run (Flask API)

```bash
poetry run flask --app src.stock_screener.web_app:create_app run --host 127.0.0.1 --port 5055 --debug
```

Ticker dropdown endpoint:

- `GET /api/tickers/options`

Example response:

```json
[
  { "value": "RKLB", "label": "RKLB - Rocket Lab" }
]
```

## Notes

- Reports are written to `reports/`.
- Generated reports and `__pycache__` files should stay out of commits.
