from langchain_core.tools import tool


@tool
def apply_busy_rule(transcript: str, word_count: int) -> dict:
    """Flag short calls where the customer was just busy.

    Transcripts under 30 words that mention 'busy' are treated as
    quick callbacks rather than genuine rejections.
    """
    is_busy = word_count < 30 and "busy" in transcript.lower()

    if is_busy:
        return {
            "busy_rule_applies": True,
            "recommendation": "Callback in 2 days",
            "suggested_intent_score": 5,
            "suggested_key_takeaway": "Callback",
        }

    return {"busy_rule_applies": False, "recommendation": "Analyze normally"}


@tool
def categorize_intent(intent_score: int, has_busy_keyword: bool) -> str:
    """Map an intent score to a rough action bucket.

    Returns one of: DNC, Callback, Offer, or Feedback.
    """
    if intent_score == 0:
        return "DNC"
    if intent_score >= 8 and has_busy_keyword:
        return "Callback"
    if intent_score >= 7:
        return "Offer"
    return "Callback"


ANALYSIS_TOOLS = [apply_busy_rule, categorize_intent]
