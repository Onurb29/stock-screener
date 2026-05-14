import pandas as pd

# To test run the script as module from the project root:
# poetry run python -m stock_screener.indicators

# Technical indicators for stock analysis.
def add_sma(
    data: pd.DataFrame,
    column: str = "Close",
    periods: list[int] | None = None,
) -> pd.DataFrame:
    if periods is None:
        periods = [20, 50, 200]

    data = data.copy()

    for period in periods:
        data[f"sma_{period}"] = data[column].rolling(period).mean()

    return data


def add_ema(
    data: pd.DataFrame,
    column: str = "Close",
    periods: list[int] | None = None,
) -> pd.DataFrame:
    if periods is None:
        periods = [12, 26]

    data = data.copy()

    for period in periods:
        data[f"ema_{period}"] = data[column].ewm(span=period, adjust=False).mean()

    return data


def add_rsi(
    data: pd.DataFrame,
    column: str = "Close",
    period: int = 14,
) -> pd.DataFrame:
    data = data.copy()

    delta = data[column].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()

    rs = avg_gain / avg_loss
    data[f"rsi_{period}"] = 100 - (100 / (1 + rs))

    return data


def add_stochastic_rsi(
    data: pd.DataFrame,
    rsi_column: str = "rsi_14",
    period: int = 14,
    smooth_k: int = 3,
    smooth_d: int = 3,
) -> pd.DataFrame:
    data = data.copy()

    if rsi_column not in data.columns:
        raise ValueError(f"{rsi_column} does not exist. Add RSI first.")

    min_rsi = data[rsi_column].rolling(period).min()
    max_rsi = data[rsi_column].rolling(period).max()

    denominator = max_rsi - min_rsi
    data["stoch_rsi"] = (
        (data[rsi_column] - min_rsi) / denominator.replace(0, float("nan"))
    )

    data["stoch_rsi_k"] = data["stoch_rsi"].rolling(smooth_k).mean() * 100
    data["stoch_rsi_d"] = data["stoch_rsi_k"].rolling(smooth_d).mean()

    return data


def add_atr(data: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """
    ATR = Average True Range.
    Useful for stop placement and volatility expansion.
    """
    data = data.copy()

    previous_close = data["Close"].shift(1)

    high_low = data["High"] - data["Low"]
    high_previous_close = (data["High"] - previous_close).abs()
    low_previous_close = (data["Low"] - previous_close).abs()

    true_range = pd.concat(
        [high_low, high_previous_close, low_previous_close],
        axis=1,
    ).max(axis=1)

    data[f"atr_{period}"] = true_range.ewm(alpha=1 / period, adjust=False).mean()
    data[f"atr_{period}_pct"] = (data[f"atr_{period}"] / data["Close"]) * 100

    return data


def add_breakout_levels(data: pd.DataFrame) -> pd.DataFrame:
    """
    Adds 20-day and 50-day breakout levels.
    Uses previous rolling high/low to avoid lookahead bias.
    """
    data = data.copy()

    data["high_20d"] = data["High"].rolling(20).max()
    data["low_20d"] = data["Low"].rolling(20).min()
    data["high_50d"] = data["High"].rolling(50).max()
    data["low_50d"] = data["Low"].rolling(50).min()

    data["previous_high_20d"] = data["high_20d"].shift(1)
    data["previous_low_20d"] = data["low_20d"].shift(1)
    data["previous_high_50d"] = data["high_50d"].shift(1)
    data["previous_low_50d"] = data["low_50d"].shift(1)

    data["breakout_20d"] = data["Close"] > data["previous_high_20d"]
    data["breakdown_20d"] = data["Close"] < data["previous_low_20d"]

    data["breakout_50d"] = data["Close"] > data["previous_high_50d"]
    data["breakdown_50d"] = data["Close"] < data["previous_low_50d"]

    previous_breakout_20d = data["breakout_20d"].astype(bool).shift(1, fill_value=False)
    previous_breakout_50d = data["breakout_50d"].astype(bool).shift(1, fill_value=False)

    data["new_breakout_20d"] = (
        data["breakout_20d"].astype(bool)
        & ~previous_breakout_20d
    )
    data["new_breakout_50d"] = (
        data["breakout_50d"].astype(bool)
        & ~previous_breakout_50d
    )

    return data


def add_obv(data: pd.DataFrame) -> pd.DataFrame:
    """
    OBV = On-Balance Volume.
    Helps detect accumulation/distribution.
    """
    data = data.copy()

    price_change = data["Close"].diff()

    volume_direction = pd.Series(0, index=data.index)
    volume_direction[price_change > 0] = data["Volume"]
    volume_direction[price_change < 0] = -data["Volume"]

    data["obv"] = volume_direction.cumsum()
    data["obv_sma_20"] = data["obv"].rolling(20).mean()
    data["obv_trend"] = data["obv"] > data["obv_sma_20"]

    previous_obv_trend = data["obv_trend"].astype(bool).shift(1, fill_value=False)
    data["obv_trend_turn_positive"] = (
        data["obv_trend"].astype(bool)
        & ~previous_obv_trend
    )

    return data


def add_52_week_distance(data: pd.DataFrame) -> pd.DataFrame:
    """
    Adds distance from 52-week high and low.
    Assumes enough data is available, ideally 2 years.
    """
    data = data.copy()

    trading_days = 252

    data["high_52w"] = data["High"].rolling(trading_days).max()
    data["low_52w"] = data["Low"].rolling(trading_days).min()

    data["distance_from_52w_high_pct"] = (
        (data["Close"] - data["high_52w"]) / data["high_52w"]
    ) * 100

    data["distance_from_52w_low_pct"] = (
        (data["Close"] - data["low_52w"]) / data["low_52w"]
    ) * 100

    return data


def add_macd(data: pd.DataFrame) -> pd.DataFrame:
    """
    MACD using standard 12 / 26 / 9 settings.
    """
    data = data.copy()

    ema_12 = data["Close"].ewm(span=12, adjust=False).mean()
    ema_26 = data["Close"].ewm(span=26, adjust=False).mean()

    data["macd"] = ema_12 - ema_26
    data["macd_signal"] = data["macd"].ewm(span=9, adjust=False).mean()
    data["macd_histogram"] = data["macd"] - data["macd_signal"]

    data["macd_bullish"] = data["macd"] > data["macd_signal"]
    previous_macd_bullish = data["macd_bullish"].astype(bool).shift(1, fill_value=False)
    data["macd_bullish_cross"] = (
        data["macd_bullish"].astype(bool)
        & ~previous_macd_bullish
    )

    return data


def add_price_vs_moving_averages(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()

    if "sma_20" in data.columns:
        data["above_sma_20"] = data["Close"] > data["sma_20"]

    if "sma_50" in data.columns:
        data["above_sma_50"] = data["Close"] > data["sma_50"]

    if "sma_200" in data.columns:
        data["above_sma_200"] = data["Close"] > data["sma_200"]

    return data


def add_relative_strength(
    data: pd.DataFrame,
    benchmark_data: pd.DataFrame,
    benchmark_name: str = "benchmark",
) -> pd.DataFrame:
    """
    Adds relative strength versus a benchmark.
    Example benchmark: XIU.TO, URA, SPY, QQQ.
    """
    data = data.copy()
    benchmark_data = benchmark_data.copy()

    benchmark_close_column = f"{benchmark_name}_close"

    benchmark = benchmark_data[["Close"]].rename(
        columns={"Close": benchmark_close_column}
    )

    data = data.join(benchmark, how="left")
    data[benchmark_close_column] = data[benchmark_close_column].ffill()

    data["stock_return_20d_pct"] = data["Close"].pct_change(20) * 100
    data["benchmark_return_20d_pct"] = (
        data[benchmark_close_column].pct_change(20) * 100
    )

    data["relative_strength_20d"] = (
        data["stock_return_20d_pct"] - data["benchmark_return_20d_pct"]
    )

    data["outperforming_benchmark_20d"] = data["relative_strength_20d"] > 0
    data["strong_relative_strength"] = data["relative_strength_20d"] >= 10
    previous_strong_relative_strength = (
        data["strong_relative_strength"].astype(bool).shift(1, fill_value=False)
    )
    data["strong_relative_strength_turn_positive"] = (
        data["strong_relative_strength"].astype(bool)
        & ~previous_strong_relative_strength
    )

    return data


def add_all_indicators(
    data: pd.DataFrame,
    benchmark_data: pd.DataFrame | None = None,
    benchmark_name: str = "benchmark",
) -> pd.DataFrame:
    data = add_sma(data, periods=[20, 50, 200])
    data = add_ema(data, periods=[12, 26])
    data = add_rsi(data, period=14)
    data = add_stochastic_rsi(data)
    data = add_atr(data, period=14)
    data = add_breakout_levels(data)
    data = add_obv(data)
    data = add_52_week_distance(data)
    data = add_macd(data)
    data = add_price_vs_moving_averages(data)

    if benchmark_data is not None:
        data = add_relative_strength(
            data=data,
            benchmark_data=benchmark_data,
            benchmark_name=benchmark_name,
        )

    return data

# Example test function to verify indicators are added correctly.
def test_indicators() -> None:
    import yfinance as yf

    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)

    ticker = "RKLB"
    benchmark_ticker = "SPY"

    data = yf.download(
        ticker,
        period="2y",
        interval="1d",
        progress=False,
        auto_adjust=False,
    )

    benchmark_data = yf.download(
        benchmark_ticker,
        period="2y",
        interval="1d",
        progress=False,
        auto_adjust=False,
    )

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    if isinstance(benchmark_data.columns, pd.MultiIndex):
        benchmark_data.columns = benchmark_data.columns.get_level_values(0)

    result = add_all_indicators(
        data=data,
        benchmark_data=benchmark_data,
        benchmark_name="spy",
    )

    columns_to_check = [
        "Close",
        "sma_20",
        "sma_50",
        "sma_200",
        "ema_12",
        "ema_26",
        "rsi_14",
        "stoch_rsi_k",
        "stoch_rsi_d",
        "atr_14",
        "atr_14_pct",
        "previous_high_20d",
        "previous_low_20d",
        "breakout_20d",
        "breakdown_20d",
        "breakout_50d",
        "new_breakout_20d",
        "new_breakout_50d",
        "obv",
        "obv_sma_20",
        "obv_trend",
        "obv_trend_turn_positive",
        "high_52w",
        "low_52w",
        "distance_from_52w_high_pct",
        "distance_from_52w_low_pct",
        "macd",
        "macd_signal",
        "macd_histogram",
        "macd_bullish",
        "macd_bullish_cross",
        "spy_close",
        "relative_strength_20d",
        "outperforming_benchmark_20d",
        "strong_relative_strength",
        "strong_relative_strength_turn_positive",
    ]

    print("\nIndicator module test")
    print(f"Ticker: {ticker}")
    print(f"Benchmark: {benchmark_ticker}")

    missing_columns = [
        column for column in columns_to_check if column not in result.columns
    ]

    if missing_columns:
        print("\nMissing columns:")
        print(missing_columns)
        return

    print("\nAll expected indicator columns were created.")

    print("\nMomentum indicators:")
    print(
        result[
            [
                "Close",
                "rsi_14",
                "stoch_rsi_k",
                "stoch_rsi_d",
                "macd",
                "macd_signal",
                "macd_histogram",
                "macd_bullish",
                "macd_bullish_cross",
            ]
        ].tail(10)
    )

    print("\nTrend / moving average indicators:")
    print(
        result[
            [
                "Close",
                "sma_20",
                "sma_50",
                "sma_200",
                "above_sma_20",
                "above_sma_50",
                "above_sma_200",
            ]
        ].tail(10)
    )

    print("\nVolatility / breakout indicators:")
    print(
        result[
            [
                "Close",
                "atr_14",
                "atr_14_pct",
                "previous_high_20d",
                "previous_low_20d",
                "breakout_20d",
                "breakdown_20d",
                "breakout_50d",
                "new_breakout_20d",
                "new_breakout_50d",
            ]
        ].tail(10)
    )

    print("\nRelative strength indicators:")
    print(
        result[
            [
                "Close",
                "spy_close",
                "stock_return_20d_pct",
                "benchmark_return_20d_pct",
                "relative_strength_20d",
                "outperforming_benchmark_20d",
                "strong_relative_strength",
                "strong_relative_strength_turn_positive",
            ]
        ].tail(10)
    )


if __name__ == "__main__":
    test_indicators()
