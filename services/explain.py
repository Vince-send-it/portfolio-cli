from connectors.prices import get_quote_data
from services.news import get_news_count, get_news_headlines
from services.signals import build_signal
from services.social import evaluate_social


def explain_symbol(symbol: str):
    symbol = symbol.upper()

    quote = get_quote_data(symbol)
    if quote is None:
        return None

    news_count = get_news_count(symbol)
    headlines = get_news_headlines(symbol, limit=3)
    social_data = evaluate_social(symbol)
    social_posts = social_data["posts"]
    social_mentions = social_data["mentions"]

    signal_data = build_signal(
        quote["change_pct"],
        news_count,
        social_mentions,
    )

    return {
        "symbol": symbol,
        "price": quote["price"],
        "change_pct": quote["change_pct"],
        "news_count": news_count,
        "social_mentions": social_mentions,
        "social_posts": social_posts,    
        "headlines": headlines,
        "signal": signal_data["signal"],
        "confidence": signal_data["confidence"],
        "reasons": signal_data["reasons"],
        "explanation": signal_data["explanation"],
    }
