from flask import Flask, jsonify

from stock_screener.database import initialize_database
from stock_screener.ticker_repository import list_active_ticker_options


def create_app() -> Flask:
    app = Flask(__name__)
    initialize_database()

    @app.get("/api/tickers/options")
    def get_ticker_options():
        options = list_active_ticker_options()
        return jsonify(options)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
