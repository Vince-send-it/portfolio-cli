from services.scanner import scan_market


def get_alerts(min_score: float = 25.0, top_n=None):
    results = scan_market()

    alerts = []

    for item in results:
        if item["label"] == "momentum + news" and item["score"] >= min_score:
            alerts.append({
                "symbol": item["symbol"],
                "price": item["live_price"],
                "change_pct": item["change_pct"],
                "news_count": item["news_count"],
                "score": item["score"],
                "label": item["label"],
            })

    if top_n is not None:
        alerts = alerts[:top_n]

    return alerts
