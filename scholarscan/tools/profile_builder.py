def build_profile_from_form(form_data: dict) -> dict:
    """Structure and validate student profile from Streamlit form input."""
    profile = {
        "name": form_data.get("name", "").strip(),
        "email": form_data.get("email", "").strip() or None,
        "university": form_data.get("university", "").strip() or None,
        "major": form_data.get("major", "").strip() or None,
        "minor": (form_data.get("minor") or "").strip() or None,
        "degree_level": form_data.get("degree_level") or None,
        "year": form_data.get("year") or None,
        "gpa": form_data.get("gpa") or None,
        "graduation_date": form_data.get("graduation_date", "").strip() or None,
        "citizenship": form_data.get("citizenship") or None,
        "demographics": form_data.get("demographics", []),
        "financial_need": form_data.get("financial_need") or None,
        "extracurriculars": form_data.get("extracurriculars", "").strip() or None,
        "work_experience": form_data.get("work_experience", "").strip() or None,
        "skills": form_data.get("skills", []),
        "achievements": form_data.get("achievements", "").strip() or None,
        "interests": form_data.get("interests", []),
        "state": form_data.get("state") or None,
    }

    # Ensure GPA is a float
    if profile["gpa"] is not None:
        try:
            profile["gpa"] = float(profile["gpa"])
        except (ValueError, TypeError):
            profile["gpa"] = None

    return profile


def profile_summary(profile: dict) -> str:
    """Generate a readable summary of the student profile for display."""
    lines = []
    if profile.get("name"):
        lines.append(f"**{profile['name']}**")
    parts = []
    if profile.get("year"):
        parts.append(profile["year"].capitalize())
    if profile.get("major"):
        parts.append(profile["major"])
    if profile.get("university"):
        parts.append(f"at {profile['university']}")
    if parts:
        lines.append(" ".join(parts))
    if profile.get("gpa"):
        lines.append(f"GPA: {profile['gpa']}")
    if profile.get("demographics"):
        lines.append(f"Background: {', '.join(profile['demographics'])}")
    return "\n".join(lines)
