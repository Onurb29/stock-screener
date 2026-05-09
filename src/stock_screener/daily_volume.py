import yfinance as yf
import pandas as pd
from datetime import datetime 

TICKERS = [
    "MGA.TO",
    "DEFI.NE",
    "TEC.TO",
]

LOOKBACK_DAYS = 20
VOLUME_SPIKE_MULTIPLE = 2.0


def fetch_daily_data(ticker: str, period: str = "3mo") -> pd.DataFrame:
    data = yf.download(
        ticker,
        period=period,
        interval="1d",
        progress=False,
        auto_adjust=False,
    )

    if data.empty:
        raise ValueError(f"No data returned for {ticker}")

    # yfinance may return multi-index columns.
    # This flattens the data for one ticker.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    return data.dropna()


def analyze_volume(ticker: str) -> dict:
    data = fetch_daily_data(ticker)

    latest_date = data.index[-1].strftime("%Y-%m-%d")

    latest = data.iloc[-1]
    previous = data.iloc[-2]

    latest_close = float(latest["Close"])
    previous_close = float(previous["Close"])
    latest_volume = int(latest["Volume"])

    avg_volume = int(data["Volume"].tail(LOOKBACK_DAYS).mean())

    volume_multiple = latest_volume / avg_volume if avg_volume > 0 else 0

    price_change_pct = ((latest_close - previous_close) / previous_close) * 100

    is_volume_spike = volume_multiple >= VOLUME_SPIKE_MULTIPLE

    if volume_multiple >= 3:
        signal = "Major volume spike"
    elif volume_multiple >= 2:
        signal = "Volume spike"
    elif volume_multiple >= 1.5:
        signal = "Elevated volume"
    else:
        signal = "Normal"

    return {
        "date": latest_date,
        "ticker": ticker,
        "close": round(latest_close, 4),
        "previous_close": round(previous_close, 4),
        "price_change_pct": round(price_change_pct, 2),
        "latest_volume": latest_volume,
        "avg_volume": avg_volume,
        "volume_multiple": round(volume_multiple, 2),
        "volume_spike": is_volume_spike,
        "signal": signal,
    }


def main() -> None:
    results = []

    for ticker in TICKERS:
        try:
            result = analyze_volume(ticker)
            results.append(result)
        except Exception as error:
            print(f"Error processing {ticker}: {error}")

    df = pd.DataFrame(results)

    print("\nDaily Volume Screener")
    print(df)

    today = datetime.now().strftime("%Y-%m-%d")
    output_file = f"reports/daily_volume_screener_{today}.csv"

    df.to_csv(output_file, index=False)

    print(f"\nSaved report to: {output_file}")

    alerts = df[df["volume_spike"] == True]

    if not alerts.empty:
        print("\nVolume alerts:")
        for _, row in alerts.iterrows():
            print(
                f"{row['ticker']} volume is {row['volume_multiple']}x "
                f"its {LOOKBACK_DAYS}-day average."
            )
    else:
        print("\nNo volume spikes today.")


if __name__ == "__main__":
    main()