from tools.profile_builder import build_profile_from_form
from tools.scholarship_db import ScholarshipDB
from generators.match_engine import score_scholarships
from generators.deadline_ranker import rank_scholarships
from generators.essay_drafter import draft_essays


def run_pipeline(profile: dict, progress_callback=None, skip_essays: bool = False) -> dict:
    """Run the full ScholarScan pipeline.

    Args:
        profile: Structured student profile dict
        progress_callback: Optional callable(step: int, total: int, message: str)
        skip_essays: If True, skip the essay drafting step for faster results

    Returns:
        Pipeline state dict with all results.
    """
    state = {
        "profile": profile,
        "filtered_scholarships": [],
        "scored_scholarships": [],
        "ranked_scholarships": [],
        "summary_stats": {},
        "essay_drafts": [],
        "current_step": 0,
        "errors": [],
    }

    steps = [
        (1, "Searching scholarship database...", _step_search),
        (2, "Scoring matches with AI...", _step_score),
        (3, "Ranking by priority and urgency...", _step_rank),
    ]
    if not skip_essays:
        steps.append((4, "Drafting essays for top matches...", _step_essays))

    total = len(steps)
    for step_num, message, step_fn in steps:
        state["current_step"] = step_num
        if progress_callback:
            progress_callback(step_num, total, message)
        try:
            step_fn(state)
        except Exception as e:
            state["errors"].append(f"Step {step_num} ({message}): {str(e)}")

    return state


def _step_search(state: dict):
    db = ScholarshipDB()
    state["filtered_scholarships"] = db.search(state["profile"])
    state["db_stats"] = db.get_stats()


def _step_score(state: dict):
    if not state["filtered_scholarships"]:
        return
    state["scored_scholarships"] = score_scholarships(
        state["profile"], state["filtered_scholarships"]
    )


def _step_rank(state: dict):
    if not state["scored_scholarships"]:
        return
    ranked, stats = rank_scholarships(state["scored_scholarships"])
    state["ranked_scholarships"] = ranked
    state["summary_stats"] = stats


def _step_essays(state: dict):
    if not state["ranked_scholarships"]:
        return
    state["essay_drafts"] = draft_essays(
        state["profile"], state["ranked_scholarships"][:3]
    )
