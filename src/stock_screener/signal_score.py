import pandas as pd


def add_signal_score(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()

    data["technical_score"] = 0
    data["risk_score"] = 0

    data["recent_major_volume_spike_5d"] = (
        data["volume_signal"]
        .eq("Major volume spike")
        .rolling(5, min_periods=1)
        .max()
        .astype(bool)
    )

    data["recent_volume_spike_5d"] = (
        data["volume_signal"]
        .isin(["Volume spike", "Major volume spike"])
        .rolling(5, min_periods=1)
        .max()
        .astype(bool)
    )

    data["recent_bullish_pressure_5d"] = (
        data["pressure_signal"]
        .eq("Bullish pressure")
        .rolling(5, min_periods=1)
        .max()
        .astype(bool)
    )

    data["recent_bearish_pressure_5d"] = (
        data["pressure_signal"]
        .eq("Bearish pressure")
        .rolling(5, min_periods=1)
        .max()
        .astype(bool)
    )

    data["recent_breakout_5d"] = (
        (data["breakout_20d"] | data["breakout_50d"])
        .rolling(5, min_periods=1)
        .max()
        .astype(bool)
    )

    # Positive technical score
    data.loc[data["volume_signal"] == "Major volume spike", "technical_score"] += 2
    data.loc[data["volume_signal"] == "Volume spike", "technical_score"] += 1
    data.loc[data["pressure_signal"] == "Bullish pressure", "technical_score"] += 2
    data.loc[data["setup_signal"] == "Possible absorption", "technical_score"] += 2
    data.loc[data["market_phase"] == "Possible accumulation zone", "technical_score"] += 2

    data.loc[data["breakout_20d"], "technical_score"] += 1
    data.loc[data["breakout_50d"], "technical_score"] += 2
    data.loc[data["macd_bullish"], "technical_score"] += 1
    data.loc[data["obv_trend"], "technical_score"] += 1
    data.loc[data["outperforming_benchmark_20d"], "technical_score"] += 1

    # Recent context score. This helps the latest candle remember recent breakouts.
    data.loc[data["recent_major_volume_spike_5d"], "technical_score"] += 2
    data.loc[data["recent_volume_spike_5d"], "technical_score"] += 1
    data.loc[data["recent_bullish_pressure_5d"], "technical_score"] += 1
    data.loc[data["recent_breakout_5d"], "technical_score"] += 2

    # Negative / caution signals
    data.loc[data["pressure_signal"] == "Bearish pressure", "technical_score"] -= 2

    data.loc[data["rsi_14"] > 75, "risk_score"] += 1
    data.loc[data["rsi_14"] > 85, "risk_score"] += 2
    data.loc[data["stoch_rsi_k"] > 90, "risk_score"] += 1
    data.loc[data["atr_14_pct"] > 8, "risk_score"] += 1
    data.loc[data["price_change_pct"] > 15, "risk_score"] += 1
    data.loc[data["volume_signal"] == "Major volume spike", "risk_score"] += 1
    data.loc[
        data["recent_major_volume_spike_5d"] & (data["rsi_14"] > 70),
        "risk_score",
    ] += 2
    data.loc[
        data["recent_breakout_5d"] & (data["stoch_rsi_k"] > 90),
        "risk_score",
    ] += 1

    # Context risk: strong continuation setups are not automatically low risk.
    # Context risk: strong continuation setups can still be extended.
    data.loc[
        (
            (data["rsi_14"] > 70)
            & (data["recent_breakout_5d"])
            & (data["outperforming_benchmark_20d"])
        ),
        "risk_score",
    ] += 1

    data.loc[
        (
            (data["price_change_pct"] > 5)
            & (data["breakout_20d"] | data["breakout_50d"])
        ),
        "risk_score",
    ] += 1

    data["technical_rating"] = data.apply(classify_technical_rating, axis=1)
    data["risk_level"] = data.apply(classify_risk_level, axis=1)
    data["what_matters"] = data.apply(build_what_matters, axis=1)
    data["why"] = data.apply(build_why, axis=1)
    data["watch_next"] = data.apply(build_watch_next, axis=1)

    return data


def classify_technical_rating(row: pd.Series) -> str:
    score = row["technical_score"]

    if (
        row["recent_breakout_5d"]
        and row["recent_bullish_pressure_5d"]
        and row["outperforming_benchmark_20d"]
    ):
        if row["rsi_14"] > 70 or row["stoch_rsi_k"] > 90:
            return "Bullish continuation / extended"
        return "Bullish continuation"

    if row["pressure_signal"] == "Bearish pressure":
        return "Bearish pressure"

    if row["setup_signal"] == "Possible absorption":
        return "Possible accumulation setup"

    if score >= 8:
        return "Strong bullish breakout"

    if score >= 5:
        return "Bullish setup"

    if score >= 2:
        return "Constructive but early"

    if score <= -2:
        return "Weak / avoid"

    return "Neutral"


def classify_risk_level(row: pd.Series) -> str:
    risk_score = row["risk_score"]

    if risk_score >= 5:
        return "Very high"

    if risk_score >= 3:
        return "High"

    if risk_score >= 1:
        return "Moderate"

    return "Low"


def build_what_matters(row: pd.Series) -> str:
    items = []

    if row["volume_signal"] in ["Volume spike", "Major volume spike"]:
        items.append(row["volume_signal"])

    if row["pressure_signal"]:
        items.append(row["pressure_signal"])

    if row["setup_signal"]:
        items.append(row["setup_signal"])

    if row["market_phase"]:
        items.append(row["market_phase"])

    if row["breakout_20d"]:
        items.append("20-day breakout")

    if row["breakout_50d"]:
        items.append("50-day breakout")

    if row["outperforming_benchmark_20d"]:
        items.append("outperforming benchmark")

    if row["recent_major_volume_spike_5d"]:
        items.append("recent major volume spike")

    elif row["recent_volume_spike_5d"]:
        items.append("recent volume spike")

    if row["recent_bullish_pressure_5d"]:
        items.append("recent bullish pressure")

    if row["recent_breakout_5d"]:
        items.append("recent breakout")

    if not items:
        return "No major signal"

    return "; ".join(items)


def build_why(row: pd.Series) -> str:
    reasons = []

    if row["volume_multiple"] >= 3:
        reasons.append(f"volume is {row['volume_multiple']:.2f}x normal")

    elif row["volume_multiple"] >= 2:
        reasons.append(f"volume is {row['volume_multiple']:.2f}x normal")

    if row["price_change_pct"] > 3:
        reasons.append(f"price is up {row['price_change_pct']:.2f}%")

    if row["price_change_pct"] < -3:
        reasons.append(f"price is down {row['price_change_pct']:.2f}%")

    if row["rsi_14"] > 70:
        reasons.append(f"RSI is elevated at {row['rsi_14']:.2f}")

    if row["macd_bullish"]:
        reasons.append("MACD is bullish")

    if row["obv_trend"]:
        reasons.append("OBV trend is positive")

    if row["recent_major_volume_spike_5d"]:
        reasons.append("major volume spike occurred within the last 5 sessions")

    elif row["recent_volume_spike_5d"]:
        reasons.append("volume spike occurred within the last 5 sessions")

    if row["recent_breakout_5d"]:
        reasons.append("breakout occurred within the last 5 sessions")

    if row["relative_strength_20d"] > 0:
        reasons.append(
            f"20-day relative strength is +{row['relative_strength_20d']:.2f}%"
        )

    if not reasons:
        return "No strong technical reason detected"

    return "; ".join(reasons)


def build_watch_next(row: pd.Series) -> str:
    if row["technical_rating"] == "Bullish continuation / extended":
        return (
            "Watch if price holds above the recent breakout zone; "
            "avoid chasing if volume fades or price fails back into the range"
        )

    if row["technical_rating"] == "Bullish continuation":
        return "Watch for continuation above the recent breakout zone"

    if row["technical_rating"] == "Strong bullish breakout":
        if row["risk_level"] in ["High", "Very high"]:
            return "Watch for pullback, failed breakout, or exhaustion volume"
        return "Watch for continuation above breakout level"

    if row["setup_signal"] == "Possible absorption":
        return "Watch for bullish pressure candle or breakout above recent range"

    if row["market_phase"] == "Possible accumulation zone":
        return "Watch for range breakout with rising volume"

    if row["pressure_signal"] == "Bearish pressure":
        return "Watch if price stabilizes or continues breaking lower"

    if row["rsi_14"] > 75:
        return "Watch for overbought pullback or consolidation"

    if row["breakout_20d"] or row["breakout_50d"]:
        return "Watch if price holds above breakout level"

    return "Watch for volume expansion or structure breakout"