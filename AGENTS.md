# AGENTS.md

## Project Overview

This project is a Python stock screener focused on detecting volume behavior, technical signals, and potential accumulation setups.

The current goal is to build a clean data engine first, then later expose the results through a Flask web dashboard.

Do not turn this into one large script. Keep the code modular.

## Architecture

The project uses a `src/` layout.

#### Main package:

src/stock_screener/

#### Current modules:

main.py              Temporary console entry point
data_fetcher.py      Fetches market data from yfinance
volume_signals.py    Detects volume spikes, pressure signals, absorption, and accumulation zones
indicators.py        Calculates RSI, stochastic RSI, moving averages, ATR, OBV, MACD, breakout levels, and relative strength
report_builder.py    Builds DataFrames/tables used by console output and future Flask views
console_renderer.py  Prints report tables to the terminal

### Design Rules

Keep calculation logic separate from display logic.

Use this separation:
data_fetcher.py       Data retrieval
volume_signals.py     Volume signal calculations
indicators.py         Technical indicator calculations
report_builder.py     DataFrame/table orchestration
console_renderer.py   Terminal output only
main.py               Temporary runner / entry point

Future Flask routes should call report_builder.py, not duplicate analysis logic.

## Current Run Commands

Run the main console app:
`poetry run python -m stock_screener.main`
Run the installed script:
`poetry run stock-screener`
Test the volume signal module:
`poetry run python -m stock_screener.volume_signals`
Test the indicator module:
`poetry run python -m stock_screener.indicators`
Test the report builder module:
`poetry run python -m stock_screener.report_builder`

## Package Management

Use Poetry.
Do not manually edit dependency versions unless needed.

Install dependencies:
 `poetry install`
Add a dependency:
 `poetry add package-name`
Add a development dependency:
 `poetry add --group dev package-name`

## Code Style

- Prefer simple, readable Python.
- Use type hints where practical.
- Use pandas for DataFrame calculations.
- Avoid unnecessary abstraction.
- Avoid large functions that mix multiple responsibilities.
- Do not add web framework logic directly into analysis modules.

## Signal Philosophy

Volume behavior should remain separated into clear layers:
    volume_signal     Raw volume event
    pressure_signal   Directional price + volume pressure
    setup_signal      Contextual market behavior pattern
    market_phase      Broader market structure interpretation

Example:
    Major volume spike + Possible absorption

A single candle can have more than one meaning. Do not overwrite one signal with another if both are useful.

## Future Direction

The project will likely evolve toward:
- Flask dashboard
- CSV watchlist input
- SQLite or PostgreSQL storage
- Scheduled daily runs
- Alerting by email, Telegram, or Discord
- Chart generation
- Backtesting signal quality

Build toward this without overengineering too early.

## Safety Rules

- Do not delete existing modules unless explicitly requested.
- Do not rename public functions without updating all imports.
- Do not remove the console workflow while the Flask dashboard is not built yet.
- Do not commit generated reports from the reports/ folder unless explicitly requested.
- Do not store API keys or secrets in code.

Use .env for secrets when needed.



