"""Validate OpenAI evaluation output without changing ranks or scores."""
REQUIRED_FIELDS = {
    "candidate_id", "rank", "compatibility_score", "strengths", "weaknesses",
    "salary_compatibility", "selection_explanation", "recommendation",
}


def validate_results(result, candidates):
    items = result.get("evaluations") if isinstance(result, dict) else None
    known_ids = {c["candidate_id"] for c in candidates}
    if not isinstance(items, list):
        raise ValueError("AI response must contain an evaluations array.")
    seen = set()
    for item in items:
        if not isinstance(item, dict) or not REQUIRED_FIELDS.issubset(item):
            raise ValueError("AI response contains an incomplete candidate evaluation.")
        candidate_id = item["candidate_id"]
        if candidate_id not in known_ids or candidate_id in seen:
            raise ValueError("AI response contains an unknown or duplicate candidate ID.")
        score = item["compatibility_score"]
        if not isinstance(score, (int, float)) or not 0 <= score <= 100:
            raise ValueError("AI response contains an invalid compatibility score.")
        seen.add(candidate_id)
    if seen != known_ids:
        raise ValueError("AI response omitted one or more candidates.")
    return items
