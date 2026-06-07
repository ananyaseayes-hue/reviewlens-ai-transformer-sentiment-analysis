"""
recommendation.py — Generates product recommendation labels
based on aspect-level sentiment analysis results.
"""


def generate_recommendation(aspects: list) -> list:
    """
    Given a list of aspect dicts (each with a 'sentiment' key),
    return a recommendation label list.

    Args:
        aspects: list of dicts with keys: aspect, sentiment, confidence, stars

    Returns:
        list with a single recommendation string
    """
    if not aspects:
        return ["⚖️ Insufficient data to recommend"]

    pos = sum(1 for a in aspects if a.get("sentiment") == "positive")
    neg = sum(1 for a in aspects if a.get("sentiment") == "negative")
    neu = sum(1 for a in aspects if a.get("sentiment") == "neutral")
    total = len(aspects)

    pos_ratio = pos / total
    neg_ratio = neg / total

    # Strong negative
    if neg_ratio >= 0.6:
        return ["❌ Not recommended — significant issues reported"]

    # Strong positive
    if pos_ratio >= 0.7:
        return ["✅ Highly recommended — customers love it!"]

    # Mostly positive with some issues
    if pos > neg and pos_ratio >= 0.5:
        return ["👍 Recommended — generally positive with minor drawbacks"]

    # Mixed / balanced
    if abs(pos - neg) <= 1 or (neu >= pos and neu >= neg):
        return ["⚖️ Average product — mixed feedback, nothing special"]

    # Mostly negative
    if neg > pos:
        return ["⚠️ Approach with caution — more negatives than positives"]

    return ["👍 Decent product with pros and cons"]


def generate_detailed_recommendation(analysis: dict) -> dict:
    """
    Extended recommendation with score breakdown.

    Args:
        analysis: full analysis dict from analyze_review()

    Returns:
        dict with label, score, and reasoning
    """
    aspects = analysis.get("aspects", [])
    rating  = analysis.get("rating", 3)
    overall = analysis.get("overall_sentiment", "neutral")
    label   = generate_recommendation(aspects)

    pos = sum(1 for a in aspects if a.get("sentiment") == "positive")
    neg = sum(1 for a in aspects if a.get("sentiment") == "negative")
    neu = sum(1 for a in aspects if a.get("sentiment") == "neutral")

    reasoning = []
    if pos > 0:
        top_pos = analysis.get("top_praise", "")
        reasoning.append(f"Customers praise: {top_pos}" if top_pos != "None" else "")
    if neg > 0:
        top_neg = analysis.get("top_issue", "")
        reasoning.append(f"Main concern: {top_neg}" if top_neg != "None" else "")

    return {
        "label":      label[0] if label else "⚖️ Neutral",
        "rating":     rating,
        "pos_count":  pos,
        "neg_count":  neg,
        "neu_count":  neu,
        "reasoning":  [r for r in reasoning if r],
        "overall":    overall
    }
