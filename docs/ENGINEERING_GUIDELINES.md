# Engineering Guidelines

## Project Goal

This project is a Python stock screener and signal engine.

The current goal is to build a clean backend that can:

- Fetch market data
- Calculate technical indicators
- Detect volume and price signals
- Score setups
- Store ticker configuration in SQLite
- Produce structured report tables
- Later expose the results through a Flask dashboard
- Later generate AI-assisted reports from structured data

The project should stay modular and easy to reason about.

---

## Architecture Principles

Keep the project split into clear layers:

```text
data_fetcher.py        Fetch raw market data
database.py            SQLite connection and initialization
ticker_repository.py   Ticker storage and retrieval
volume_signals.py      Volume, pressure, absorption, accumulation logic
indicators.py          Technical indicators
signal_score.py        Technical score, risk score, diagnosis, watch-next logic
report_builder.py      Combines data into report tables
main.py                Temporary command-line runner
```
Do not mix these responsibilities.

For example:

* Do not put indicator calculations in main.py
* Do not put console printing inside indicators.py
* Do not put Flask routes inside report_builder.py
* Do not let AI reporting calculate trading indicators
* Do not let database code leak into every module

---

## Current Data Flow

```text
SQLite watchlist
↓
get active ticker
↓
fetch market data
↓
add volume signals
↓
add technical indicators
↓
add signal score and diagnosis
↓
build report tables
↓
print console report / save CSV
↓
future Flask dashboard
↓
future AI report writer
```

---

## Selected 12-Factor Principles

This project is not yet a deployed SaaS app, but it should follow useful 12-factor principles where practical.

1. Codebase

One codebase tracked in Git.

All source code should live under:

```text
src/stock_screener/
```

Generated outputs should not be treated as source code.

2. Dependencies

Dependencies are managed with Poetry.

Use:
```text
poetry add package-name
```





