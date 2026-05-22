# Stock Screener

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Poetry](https://img.shields.io/badge/Poetry-Dependency%20Management-60A5FA?logo=poetry&logoColor=white)](https://python-poetry.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

A modular Python stock screener focused on volume behavior, technical signals, and accumulation-style setups.

The project is currently focused on a clean analysis engine and console workflow, with a Flask dashboard/API path scaffolded for the next phase.

## Why This Project

- Analyze volume behavior (spikes, pressure, absorption context)
- Calculate core technical indicators (RSI, Stoch RSI, ATR, OBV, MACD, breakouts, relative strength)
- Generate structured reports for review and future UI consumption
- Keep analysis logic cleanly separated from presentation and web routing

## Snapshot

- `Purpose`: signal-first stock screening engine for daily analysis workflows
- `Status`: active development (console-first, Flask API stub in place)
- `Architecture`: modular `src/` package designed for future dashboard expansion

## Development Approach

This project was built with an AI-assisted workflow using ChatGPT Codex.

I used a custom `AGENTS.md` instruction file to enforce architecture boundaries, modular design, and coding standards while iterating quickly.
The goal was to strengthen practical AI-assisted programming skills while keeping human ownership of technical decisions and code quality.

See [`AGENTS.md`](./AGENTS.md) for the project-specific instruction set used during development.

## Features

- SQLite-backed watchlist (`data/stock_screener.db`)
- Ticker lifecycle management (add / activate / deactivate)
- Single-ticker analysis runs (`--ticker` CLI arg)
- Volume signal engine and setup context
- Technical indicator pipeline
- Combined technical scoring and diagnostics
- CSV report export to `reports/`
- Flask API stub for ticker option endpoints

## Tech Stack

- Python
- Pandas
- yfinance
- Flask (stubbed app layer)
- SQLite
- Poetry

## Project Structure

All source code lives under `src/stock_screener/`:

- `main.py` - temporary console entrypoint
- `data_fetcher.py` - market data retrieval
- `volume_signals.py` - volume/pressure/setup signal logic
- `indicators.py` - technical indicator calculations
- `signal_score.py` - scoring and diagnostics
- `report_builder.py` - DataFrame/table orchestration
- `console_renderer.py` - terminal output
- `database.py` - SQLite connection and schema init
- `ticker_repository.py` - watchlist CRUD/query helpers
- `web_app.py` - Flask app factory and API stub

Design principle: calculation modules stay independent from rendering and transport layers.

## Getting Started

### 1. Install dependencies

```bash
poetry install
```

### 2. Run the console screener

```bash
poetry run python -m stock_screener.main --ticker RKLB
```

If `--ticker` is omitted, the first active ticker from the database is used.

### 3. Run via installed script

```bash
poetry run stock-screener
```

### 4. Start the Flask API stub

```bash
poetry run flask --app src.stock_screener.web_app:create_app run --host 127.0.0.1 --port 5055 --debug
```

Example endpoint:

- `GET /api/tickers/options`

Example response:

```json
[
  { "value": "RKLB", "label": "RKLB - Rocket Lab" }
]
```

## CLI Usage

```bash
# Analyze a specific ticker
poetry run python -m stock_screener.main --ticker RKLB

# Use first active ticker in SQLite watchlist
poetry run python -m stock_screener.main
```

## Demo

![Stock Screener Dashboard Screenshot](docs/dashboard-screenshot.png)

![Stock Screener Demo](docs/demo.gif)

If the GIF does not render on your local clone yet, add your recording at `docs/demo.gif`.

Suggested quick capture flow:

```bash
poetry run flask --app src.stock_screener.web_app:create_app run --host 127.0.0.1 --port 5055 --debug
```

Then record a short walkthrough of:

1. Selecting a ticker
2. Switching report tabs
3. Viewing technical setup summary

## Sample Output

Latest report snapshot from `reports/combined_signal_report_2026-05-14.csv`:

```text
date        ticker  close  volume_signal  technical_rating  risk_level  what_matters
2024-05-14  RKLB    4.56   Normal         Neutral           Low         No major signal
2024-05-15  RKLB    4.34   Normal         Neutral           Low         No major signal
```

## Module Smoke Tests

```bash
poetry run python -m stock_screener.volume_signals
poetry run python -m stock_screener.indicators
poetry run python -m stock_screener.report_builder
```

## Development Notes

- Keep calculation logic separate from display/web logic.
- Future Flask routes should call `report_builder.py` rather than duplicate analysis logic.
- Do not commit generated artifacts from `reports/`.

## Example Workflow

1. Store/activate ticker in SQLite watchlist
2. Pull market data from `yfinance`
3. Apply volume and technical signal pipeline
4. Score setups and build report tables
5. Export CSV and review console output

## Roadmap

- Flask dashboard UI
- CSV watchlist import
- Scheduling for daily scans
- Alerting (email, Telegram, Discord)
- Chart generation
- Backtesting for signal quality
- Optional PostgreSQL migration path

## Contributing

1. Fork the repo
2. Create a feature branch
3. Make focused, modular changes
4. Run module checks and app workflow
5. Open a pull request with a clear summary

## License

This project is licensed under the MIT License. See `LICENSE` for details.
