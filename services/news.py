from connectors.news import get_company_news


def get_news_count(symbol: str, days: int = 2) -> int:
    articles = get_company_news(symbol, days=days)
    return len(articles)


def get_news_headlines(symbol: str, limit: int = 5, days: int = 2):
    articles = get_company_news(symbol, days=days)

    headlines = []
    for article in articles[:limit]:
        headlines.append({
            "headline": article.get("headline", "No headline"),
            "source": article.get("source", "Unknown source"),
            "url": article.get("url", ""),
        })

    return headlines
