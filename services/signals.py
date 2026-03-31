def build_signal(change_pct: float, news_count: int, social_mentions: int = 0) -> dict:
    reasons = []

    # Bewegung
    if change_pct >= 3:
        movement = "strong upward move"
    elif change_pct <= -3:
        movement = "strong downward move"
    elif abs(change_pct) >= 1:
        movement = "moderate move"
    else:
        movement = "stable price action"

    # News-Level
    if news_count >= 10:
        news_level = "very high news activity"
    elif news_count >= 5:
        news_level = "elevated news activity"
    else:
        news_level = "normal news flow"

    # Social-Level
    if social_mentions >= 70:
        social_level = "high social attention"
    elif social_mentions >= 30:
        social_level = "moderate social attention"
    else:
        social_level = "low social attention"

    # Gründe
    if abs(change_pct) >= 3:
        reasons.append("significant price movement")

    if news_count >= 5:
        reasons.append("increased news coverage")

    if social_mentions >= 30:
        reasons.append("rising social attention")

    # Signal
    if abs(change_pct) >= 3 and news_count >= 5 and social_mentions >= 30:
        signal = "momentum with strong news and social support"
        confidence = "high"
    elif abs(change_pct) >= 3 and news_count >= 5:
        signal = "momentum with strong news support"
        confidence = "high"
    elif abs(change_pct) >= 3:
        signal = "price-driven move"
        confidence = "medium"
    elif news_count >= 5 and social_mentions >= 30:
        signal = "news and social attention"
        confidence = "medium"
    elif news_count >= 5:
        signal = "news-driven attention"
        confidence = "medium"
    else:
        signal = "normal market behavior"
        confidence = "low"

    explanation = (
        f"The stock shows a {movement} with {news_level} "
        f"and {social_level}."
    )

    return {
        "signal": signal,
        "confidence": confidence,
        "reasons": reasons,
        "explanation": explanation,
    }
