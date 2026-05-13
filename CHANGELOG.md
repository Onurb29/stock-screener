# Changelog

## 2026-05-12

### Added

- Flask API stub in `src/stock_screener/web_app.py` with `GET /api/tickers/options`.
- Watchlist dropdown formatter helper `list_active_ticker_options()`.
- Active ticker metadata helper `get_ticker_metadata()`.
- Active watchlist metadata helper `list_active_tickers_with_metadata()`.
- CLI ticker selection flow in `main.py` via `--ticker`.
- Ticker resolution helper for single-ticker execution path.

### Changed

- `main.py` now runs analysis for one selected active ticker at a time.
- Ticker metadata is printed before analysis (name, sector, benchmark).
- `add_ticker()` now upserts, reactivates existing tickers, and updates metadata when provided.
- Active ticker option ordering now follows insertion order.
- Dropdown options now return only `value` and `label`.
- SQLite connection hardened with timeout/WAL/busy_timeout for reduced lock contention.
- DB initialization moved from per-request route execution to Flask app startup.
- Added `strong_relative_strength_turn_positive` in `add_relative_strength()`.
- Updated indicator self-test output to include the new relative-strength turn signal.

### Fixed

- Resolved `KeyError: strong_relative_strength_turn_positive` in combined report filtering.
- Fixed SQL statement issue in `add_ticker()` (`ON CONFLICT` placement).
