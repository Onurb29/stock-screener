import yfinance as yf


def main() -> None:
    ticker = "MGA.TO"

    data = yf.download(
        ticker,
        period="1mo",
        interval="1d",
        progress=False,
        auto_adjust=False,
    )

    print(data.tail())


if __name__ == "__main__":
    main()