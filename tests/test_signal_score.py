import pandas as pd

from stock_screener.signal_score import add_signal_score


def test_add_signal_score_creates_diagnosis_columns() -> None:
    data = pd.DataFrame(
        {
            "volume_signal": ["Normal", "Volume spike", "Major volume spike"],
            "pressure_signal": ["", "Bullish pressure", "Bearish pressure"],
            "setup_signal": ["", "Possible absorption", ""],
            "market_phase": ["", "Possible accumulation zone", ""],
            "breakout_20d": [False, True, False],
            "breakout_50d": [False, False, True],
            "macd_bullish": [False, True, True],
            "obv_trend": [False, True, False],
            "outperforming_benchmark_20d": [False, True, False],
            "rsi_14": [45.0, 72.0, 88.0],
            "stoch_rsi_k": [20.0, 65.0, 95.0],
            "atr_14_pct": [2.0, 4.0, 9.0],
            "price_change_pct": [0.5, 4.5, 16.0],
            "volume_multiple": [1.0, 2.2, 3.4],
            "relative_strength_20d": [-2.0, 12.0, 8.0],
        }
    )

    result = add_signal_score(data)

    expected_columns = [
        "technical_score",
        "risk_score",
        "technical_rating",
        "risk_level",
        "what_matters",
        "why",
        "watch_next",
    ]

    for column in expected_columns:
        assert column in result.columns

    assert pd.api.types.is_numeric_dtype(result["technical_score"])
    assert result["risk_level"].notna().all()

    assert result["what_matters"].apply(lambda value: isinstance(value, str) and value.strip() != "").all()
    assert result["why"].apply(lambda value: isinstance(value, str) and value.strip() != "").all()
    assert result["watch_next"].apply(lambda value: isinstance(value, str) and value.strip() != "").all()
