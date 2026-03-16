import json
from agent.llm import call_nemotron_json
from agent.prompts import MATCH_SCORING_PROMPT


def score_scholarships(profile: dict, scholarships: list[dict]) -> list[dict]:
    """Score each scholarship against the student profile using Nemotron.

    Batches scholarships 5-8 at a time to reduce API calls.
    """
    all_scores = []
    batch_size = 6

    for i in range(0, len(scholarships), batch_size):
        batch = scholarships[i:i + batch_size]
        batch_scores = _score_batch(profile, batch)
        all_scores.extend(batch_scores)

    # Merge scores back into scholarship data
    score_map = {s["scholarship_id"]: s for s in all_scores}
    results = []
    for sch in scholarships:
        score_data = score_map.get(sch["id"])
        if score_data:
            merged = {**sch, **score_data}
            results.append(merged)
        else:
            # If scoring failed for this scholarship, add with default score
            results.append({
                **sch,
                "scholarship_id": sch["id"],
                "match_score": 50,
                "eligibility_status": "likely eligible",
                "criteria_met": [],
                "criteria_partial": [],
                "criteria_missing": [],
                "strongest_angles": [],
                "quick_tip": "Review eligibility criteria carefully.",
            })

    return results


def _score_batch(profile: dict, batch: list[dict]) -> list[dict]:
    """Score a batch of scholarships against the student profile."""
    # Build compact scholarship summaries for the prompt
    scholarship_summaries = []
    for sch in batch:
        summary = {
            "id": sch["id"],
            "name": sch["name"],
            "provider": sch.get("provider", ""),
            "amount": sch.get("amount", ""),
            "eligibility": sch.get("eligibility", {}),
            "values": sch.get("values", []),
            "description": sch.get("description", ""),
            "tags": sch.get("tags", []),
        }
        scholarship_summaries.append(summary)

    user_prompt = f"""STUDENT PROFILE:
{json.dumps(profile, indent=2)}

SCHOLARSHIPS TO SCORE (score each one):
{json.dumps(scholarship_summaries, indent=2)}

Score each scholarship and return a JSON array with one object per scholarship."""

    try:
        scores = call_nemotron_json(
            system_prompt=MATCH_SCORING_PROMPT,
            user_prompt=user_prompt,
            temperature=0.4,
            max_tokens=4096,
        )
        if isinstance(scores, dict):
            # Sometimes the model wraps the array in a key
            for key in ["scores", "results", "scholarships", "data"]:
                if key in scores and isinstance(scores[key], list):
                    scores = scores[key]
                    break
            else:
                scores = [scores]
        return scores
    except Exception as e:
        # Return default scores on failure
        return [
            {
                "scholarship_id": sch["id"],
                "match_score": 50,
                "eligibility_status": "likely eligible",
                "criteria_met": [],
                "criteria_partial": [],
                "criteria_missing": [],
                "strongest_angles": [],
                "quick_tip": "Review eligibility criteria carefully.",
            }
            for sch in batch
        ]
