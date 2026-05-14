from __future__ import annotations

import yfinance as yf


def fetch_market_cap(ticker: str) -> float | None:
    symbol = ticker.strip().upper()
    if not symbol:
        return None

    asset = yf.Ticker(symbol)

    fast_info = getattr(asset, "fast_info", None)
    if fast_info is not None:
        try:
            market_cap = fast_info.get("market_cap")
            if market_cap is None:
                market_cap = fast_info.get("marketCap")
            if market_cap is not None:
                return float(market_cap)
        except Exception:
            pass

    try:
        info = getattr(asset, "info", {}) or {}
        market_cap = info.get("marketCap")
        if market_cap is not None:
            return float(market_cap)
    except Exception:
        return None

    return None


def classify_market_cap(market_cap: float | None) -> str:
    if market_cap is None:
        return "Unknown"
    if market_cap < 300_000_000:
        return "Micro Cap"
    if market_cap < 2_000_000_000:
        return "Small Cap"
    if market_cap < 10_000_000_000:
        return "Mid Cap"
    if market_cap < 200_000_000_000:
        return "Large Cap"
    return "Mega Cap"


def format_market_cap(market_cap: float | None) -> str:
    if market_cap is None:
        return "Unknown"

    absolute = abs(market_cap)
    if absolute >= 1_000_000_000_000:
        return f"${market_cap / 1_000_000_000_000:.2f}T"
    if absolute >= 1_000_000_000:
        return f"${market_cap / 1_000_000_000:.2f}B"
    if absolute >= 1_000_000:
        return f"${market_cap / 1_000_000:.2f}M"
    return f"${market_cap:,.0f}"
