import os
import requests

BASE_URL = "https://finnhub.io/api/v1/quote"


def get_quote_data(symbol: str):
    api_key = os.getenv("FINNHUB_API_KEY")

    if not api_key:
        return None

    try:
        response = requests.get(
            BASE_URL,
            params={"symbol": symbol, "token": api_key},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        current_price = data.get("c")
        previous_close = data.get("pc", 0)

        if current_price in (None, 0):
            return None

        if previous_close:
            change_pct = ((current_price - previous_close) / previous_close) * 100
        else:
            change_pct = 0.0

        return {
            "price": float(current_price),
            "change_pct": float(change_pct),
        }
    except Exception:
        return None
