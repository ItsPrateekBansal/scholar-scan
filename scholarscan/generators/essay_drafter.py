import json
from agent.llm import call_nemotron
from agent.prompts import ESSAY_DRAFT_PROMPT


def draft_essays(profile: dict, top_scholarships: list[dict]) -> list[dict]:
    """Generate personalized essay drafts for the top 3 scholarships."""
    essays = []
    for sch in top_scholarships[:3]:
        essay_prompt = sch.get("essay_prompt", "")
        if not essay_prompt:
            continue
        try:
            draft = _draft_single_essay(profile, sch)
            essays.append(draft)
        except Exception as e:
            essays.append({
                "scholarship_id": sch.get("id", ""),
                "scholarship_name": sch.get("name", ""),
                "essay_prompt": essay_prompt,
                "draft": f"Essay generation failed: {str(e)}. Please try regenerating.",
                "word_count": 0,
                "key_experiences_used": [],
                "tone_notes": "Error during generation",
            })
    return essays


def draft_single_essay(profile: dict, scholarship: dict, temperature: float = 0.7) -> dict:
    """Public wrapper for generating a single essay (used by regenerate button)."""
    return _draft_single_essay(profile, scholarship, temperature)


def _draft_single_essay(profile: dict, scholarship: dict, temperature: float = 0.7) -> dict:
    """Generate a single essay draft for a scholarship."""
    essay_prompt = scholarship.get("essay_prompt", "Write about why you deserve this scholarship.")
    values = scholarship.get("values", [])

    user_prompt = f"""STUDENT PROFILE:
Name: {profile.get('name', 'Student')}
University: {profile.get('university', 'N/A')}
Major: {profile.get('major', 'N/A')} | Year: {profile.get('year', 'N/A')} | GPA: {profile.get('gpa', 'N/A')}
Demographics: {', '.join(profile.get('demographics', [])) or 'N/A'}
Extracurriculars: {profile.get('extracurriculars', 'N/A')}
Work Experience: {profile.get('work_experience', 'N/A')}
Skills: {', '.join(profile.get('skills', [])) or 'N/A'}
Achievements: {profile.get('achievements', 'N/A')}
Interests: {', '.join(profile.get('interests', [])) or 'N/A'}

SCHOLARSHIP:
Name: {scholarship.get('name', '')}
Provider: {scholarship.get('provider', '')}
Amount: {scholarship.get('amount', '')}
Values: {', '.join(values)}
Description: {scholarship.get('description', '')}

ESSAY PROMPT:
{essay_prompt}

Write the essay now. Make it compelling, specific, and authentic."""

    draft = call_nemotron(
        system_prompt=ESSAY_DRAFT_PROMPT,
        user_prompt=user_prompt,
        temperature=temperature,
        max_tokens=2048,
    )

    word_count = len(draft.split())

    # Identify which profile elements were used
    key_experiences = []
    if profile.get("work_experience") and any(
        word.lower() in draft.lower()
        for word in profile["work_experience"].split()[:10]
        if len(word) > 4
    ):
        key_experiences.append("Work experience")
    if profile.get("extracurriculars") and any(
        word.lower() in draft.lower()
        for word in profile["extracurriculars"].split()[:10]
        if len(word) > 4
    ):
        key_experiences.append("Extracurriculars")
    if profile.get("achievements") and any(
        word.lower() in draft.lower()
        for word in profile["achievements"].split()[:10]
        if len(word) > 4
    ):
        key_experiences.append("Achievements")
    if profile.get("university") and profile["university"].lower() in draft.lower():
        key_experiences.append("University")
    if not key_experiences:
        key_experiences.append("Profile details")

    return {
        "scholarship_id": scholarship.get("id", ""),
        "scholarship_name": scholarship.get("name", ""),
        "essay_prompt": essay_prompt,
        "draft": draft,
        "word_count": word_count,
        "key_experiences_used": key_experiences,
        "tone_notes": f"Focused on {', '.join(values[:3])} to match scholarship values" if values else "General tone",
    }
