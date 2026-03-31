from connectors.prices import get_quote_data
from services.news import get_news_count, get_news_headlines
from services.social import evaluate_social


SCAN_SYMBOLS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA",
    "AMD", "NFLX", "PLTR", "CRM", "ADBE", "INTC", "ORCL",
    "JPM", "BAC", "GS", "V", "MA",
    "UNH", "LLY", "JNJ", "PFE",
    "XOM", "CVX",
]


def calculate_score(change_pct: float, news_count: int) -> float:
    safe_news_count = news_count if isinstance(news_count, int) else 0
    return abs(change_pct) * 3 + min(safe_news_count, 10) * 2

def classify_scan_result(change_pct: float, news_count: int, social_mentions: int) -> str:
    if abs(change_pct) >= 3 and news_count >= 5 and social_mentions >= 30:
        return "momentum + news + social"
    elif abs(change_pct) >= 3 and news_count >= 5:
        return "momentum + news"
    elif abs(change_pct) >= 3:
        return "price mover"
    elif news_count >= 5:
        return "news attention"
    else:
        return "normal"

def get_label_priority(label: str) -> int:
    priorities = {
        "momentum + news + social": 5,
        "momentum + news": 4,
        "price mover": 3,
        "news attention": 2,
        "normal": 1,
    }
    return priorities.get(label, 0)

def scan_market(symbols=None):
    if symbols is None:
        symbols = SCAN_SYMBOLS

    results = []

    for symbol in symbols:
        quote_data = get_quote_data(symbol)
        if quote_data is None:
            continue

        social_data = evaluate_social(symbol)
        social_mentions = social_data["mentions"]
        news_count = get_news_count(symbol)
        change_pct = quote_data["change_pct"]
        live_price = quote_data["price"]
        score = calculate_score(change_pct, news_count) + social_mentions * 0.2
        label = classify_scan_result(change_pct, news_count, social_mentions)

        results.append({
            "symbol": symbol,
            "live_price": live_price,
            "change_pct": change_pct,
            "news_count": news_count,
            "score": score,
            "label": label,
            "social_mentions": social_mentions,
        })

    results.sort(
        key=lambda x: (get_label_priority(x["label"]), x["score"]),
        reverse=True,
    )
    return results


def get_top_scanner_headlines(results, top_n: int = 3, headline_limit: int = 3):
    top_items = []

    for item in results[:top_n]:
        symbol = item["symbol"]
        headlines = get_news_headlines(symbol, limit=headline_limit)

        top_items.append({
            "symbol": symbol,
            "headlines": headlines,
        })

    return top_items

def summarize_scan_results(results):
    summary = {
        "momentum + news + social": 0,
        "momentum + news": 0,
        "price mover": 0,
        "news attention": 0,
        "normal": 0,
    }

    for item in results:
        label = item["label"]
        if label in summary:
            summary[label] += 1

    return summary
