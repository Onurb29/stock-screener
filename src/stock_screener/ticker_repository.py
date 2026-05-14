from stock_screener.database import get_connection


def add_ticker(
    ticker: str,
    name: str | None = None,
    sector: str | None = None,
    benchmark: str | None = None,
) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO ticker_watchlist (
                ticker,
                name,
                sector,
                benchmark
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(ticker) DO UPDATE SET
                name = COALESCE(excluded.name, ticker_watchlist.name),
                sector = COALESCE(excluded.sector, ticker_watchlist.sector),
                benchmark = COALESCE(excluded.benchmark, ticker_watchlist.benchmark),
                active = 1,
                updated_at = CURRENT_TIMESTAMP;
            """,
            (
                ticker.upper().strip(),
                name.strip() if name else None,
                sector.strip() if sector else None,
                benchmark.upper().strip() if benchmark else None,
            ),
        )


def get_active_tickers() -> list[str]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT ticker
            FROM ticker_watchlist
            WHERE active = 1
            ORDER BY ticker;
            """
        ).fetchall()

    return [row["ticker"] for row in rows]


def list_active_tickers_with_metadata() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT ticker, name, sector, benchmark
            FROM ticker_watchlist
            WHERE active = 1
            ORDER BY id;
            """
        ).fetchall()

    return [dict(row) for row in rows]


def list_active_ticker_options() -> list[dict]:
    ticker_rows = list_active_tickers_with_metadata()
    options: list[dict] = []

    for row in ticker_rows:
        ticker = row["ticker"]
        name = row["name"]
        label = f"{ticker} - {name}" if name else ticker
        options.append(
            {
                "value": ticker,
                "label": label,
            }
        )

    return options


def get_ticker_metadata(ticker: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT ticker, name, sector, benchmark, active
            FROM ticker_watchlist
            WHERE ticker = ?;
            """,
            (ticker.upper().strip(),),
        ).fetchone()

    return dict(row) if row is not None else None


def deactivate_ticker(ticker: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE ticker_watchlist
            SET active = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE ticker = ?;
            """,
            (ticker.upper().strip(),),
        )


def activate_ticker(ticker: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE ticker_watchlist
            SET active = 1,
                updated_at = CURRENT_TIMESTAMP
            WHERE ticker = ?;
            """,
            (ticker.upper().strip(),),
        )


def get_all_tickers() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, ticker, name, sector, benchmark, active, created_at, updated_at
            FROM ticker_watchlist
            ORDER BY ticker;
            """
        ).fetchall()

    return [dict(row) for row in rows]
