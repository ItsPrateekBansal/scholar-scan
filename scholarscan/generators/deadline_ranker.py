import re
from datetime import datetime, date


def _parse_amount(amount_str: str) -> float:
    """Parse dollar amount string to float."""
    if not amount_str:
        return 0.0
    nums = re.findall(r'[\d,]+', amount_str)
    if nums:
        return float(nums[0].replace(",", ""))
    return 0.0


def _urgency_score(days: int) -> int:
    if days <= 7:
        return 100
    elif days <= 14:
        return 85
    elif days <= 30:
        return 70
    elif days <= 60:
        return 50
    elif days <= 90:
        return 30
    else:
        return 10


def rank_scholarships(scored_scholarships: list[dict]) -> tuple[list[dict], dict]:
    """Rank scholarships by composite score (match * 0.6 + urgency * 0.4).

    Returns (ranked_list, summary_stats).
    """
    today = date.today()
    ranked = []

    for sch in scored_scholarships:
        try:
            deadline = datetime.strptime(sch["deadline"], "%Y-%m-%d").date()
            days_until = (deadline - today).days
        except (ValueError, KeyError):
            days_until = 999

        match_score = sch.get("match_score", 50)
        urgency = _urgency_score(days_until)
        composite = (match_score * 0.6) + (urgency * 0.4)

        ranked.append({
            **sch,
            "composite_score": round(composite, 1),
            "urgency_score": urgency,
            "days_until_deadline": days_until,
        })

    ranked.sort(key=lambda x: x["composite_score"], reverse=True)

    # Summary stats
    total_value = sum(_parse_amount(s.get("amount", "")) for s in ranked)
    match_scores = [s.get("match_score", 0) for s in ranked]
    urgent = [s for s in ranked if s["days_until_deadline"] <= 30]

    stats = {
        "total_matched": len(ranked),
        "total_potential_value": f"${total_value:,.0f}",
        "urgent_count": len(urgent),
        "top_match_score": max(match_scores) if match_scores else 0,
        "average_match_score": round(sum(match_scores) / len(match_scores), 1) if match_scores else 0,
    }

    return ranked, stats
