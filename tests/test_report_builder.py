import pandas as pd

from stock_screener.report_builder import build_combined_report_tables


def test_build_combined_report_tables_returns_expected_tables() -> None:
    data = pd.DataFrame(
        {
            "ticker": ["AAA", "AAA", "BBB", "BBB", "BBB"],
            "date": pd.to_datetime(
                [
                    "2026-01-01",
                    "2026-01-02",
                    "2026-01-01",
                    "2026-01-02",
                    "2026-01-03",
                ]
            ),
            "volume_signal": [
                "Normal",
                "Volume spike",
                "Normal",
                "Normal",
                "Major volume spike",
            ],
            "pressure_signal": [
                "",
                "Bullish pressure",
                "",
                "Bearish pressure",
                "",
            ],
            "setup_signal": [
                "",
                "Possible absorption",
                "",
                "",
                "",
            ],
            "market_phase": [
                "",
                "",
                "",
                "Possible accumulation zone",
                "",
            ],
            "new_breakout_20d": [False, True, False, False, False],
            "new_breakout_50d": [False, False, False, False, False],
            "macd_bullish_cross": [False, False, True, False, False],
            "obv_trend_turn_positive": [False, False, False, False, True],
            "strong_relative_strength_turn_positive": [False, False, False, True, False],
        }
    )

    tables = build_combined_report_tables(data)

    expected_keys = {
        "historical",
        "latest_summary",
        "trade_signals",
        "watchlist_signals",
        "technical_setups",
    }
    assert set(tables.keys()) == expected_keys

    latest_summary = tables["latest_summary"].sort_values("ticker").reset_index(drop=True)
    assert latest_summary["ticker"].tolist() == ["AAA", "BBB"]
    assert latest_summary["date"].dt.strftime("%Y-%m-%d").tolist() == ["2026-01-02", "2026-01-03"]

    trade_signals = tables["trade_signals"]
    assert (trade_signals["volume_signal"].isin(["Volume spike", "Major volume spike"]).any())
    assert (trade_signals["pressure_signal"].isin(["Bullish pressure", "Bearish pressure"]).any())

    watchlist_signals = tables["watchlist_signals"]
    watchlist_mask = (
        (watchlist_signals["setup_signal"] == "Possible absorption")
        | (watchlist_signals["market_phase"] == "Possible accumulation zone")
    )
    assert watchlist_mask.all()

    technical_setups = tables["technical_setups"]
    technical_mask = (
        technical_setups["new_breakout_20d"]
        | technical_setups["new_breakout_50d"]
        | technical_setups["macd_bullish_cross"]
        | technical_setups["obv_trend_turn_positive"]
        | technical_setups["strong_relative_strength_turn_positive"]
    )
    assert technical_mask.all()
