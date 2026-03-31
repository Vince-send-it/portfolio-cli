import os
import requests
from datetime import datetime, timedelta

BASE_URL = "https://finnhub.io/api/v1/company-news"


def get_company_news(symbol: str, days: int = 2):
    api_key = os.getenv("FINNHUB_API_KEY")

    if not api_key:
        return []

    today = datetime.utcnow()
    start_date = today - timedelta(days=days)

    try:
        response = requests.get(
            BASE_URL,
            params={
                "symbol": symbol,
                "from": start_date.strftime("%Y-%m-%d"),
                "to": today.strftime("%Y-%m-%d"),
                "token": api_key,
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        if not isinstance(data, list):
            return []

        return data
    except Exception:
        return []
