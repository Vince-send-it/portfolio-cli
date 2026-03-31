from connectors.social import get_social_mentions


def evaluate_social(symbol: str):
    data = get_social_mentions(symbol)

    mentions = data["mentions"]

    if mentions >= 10:
        level = "high"
    elif mentions >= 5:
        level = "medium"
    else:
        level = "low"

    return {
        "mentions": mentions,
        "level": level,
        "posts": data["posts"],
        "source": data["source"],
    }
