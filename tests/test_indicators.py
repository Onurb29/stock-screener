import pandas as pd

from stock_screener.indicators import add_breakout_levels, add_macd, add_relative_strength


def _build_ohlcv_frame(closes: list[float]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Open": closes,
            "High": [value + 0.2 for value in closes],
            "Low": [value - 0.2 for value in closes],
            "Close": closes,
            "Volume": [1_000_000] * len(closes),
        }
    )


def test_macd_bullish_cross_fires_only_on_transition() -> None:
    closes = [20.0] * 5 + [19.0] * 5 + [18.0] * 5 + [17.0] * 5 + [18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0]
    data = _build_ohlcv_frame(closes)

    result = add_macd(data)

    cross_indices = result.index[result["macd_bullish_cross"]].tolist()
    assert len(cross_indices) == 1

    first_cross_index = cross_indices[0]
    assert bool(result.loc[first_cross_index, "macd_bullish"])

    later_bullish = result.loc[first_cross_index + 1 :]
    later_bullish = later_bullish[later_bullish["macd_bullish"]]
    assert not later_bullish["macd_bullish_cross"].any()


def test_new_breakout_20d_fires_only_on_transition() -> None:
    closes = [10.0] * 20 + [11.0, 12.0]
    data = _build_ohlcv_frame(closes)

    result = add_breakout_levels(data)

    transition_index = 20
    next_index = 21

    assert bool(result.loc[transition_index, "breakout_20d"])
    assert bool(result.loc[next_index, "breakout_20d"])

    assert bool(result.loc[transition_index, "new_breakout_20d"])
    assert not bool(result.loc[next_index, "new_breakout_20d"])


def test_strong_relative_strength_turn_positive_fires_only_on_threshold_cross() -> None:
    stock_close = [100.0] * 20 + [111.0, 112.0]
    benchmark_close = [100.0] * 22

    stock_data = _build_ohlcv_frame(stock_close)
    benchmark_data = _build_ohlcv_frame(benchmark_close)

    result = add_relative_strength(
        data=stock_data,
        benchmark_data=benchmark_data,
        benchmark_name="spy",
    )

    transition_index = 20
    next_index = 21

    assert bool(result.loc[transition_index, "strong_relative_strength"])
    assert bool(result.loc[next_index, "strong_relative_strength"])

    assert bool(result.loc[transition_index, "strong_relative_strength_turn_positive"])
    assert not bool(result.loc[next_index, "strong_relative_strength_turn_positive"])
