import json
import os
from datetime import datetime, date

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "scholarships.json")

# Major alias mapping for fuzzy matching
MAJOR_ALIASES = {
    "computer science": ["cs", "computer science", "computing", "software engineering",
                         "computer engineering", "information technology", "data science",
                         "informatics", "computational science", "cse", "cs/ce"],
    "software engineering": ["software engineering", "cs", "computer science", "computing",
                             "computer engineering", "se"],
    "computer engineering": ["computer engineering", "ece", "electrical and computer engineering",
                             "ce", "computer science"],
    "electrical engineering": ["electrical engineering", "ee", "ece",
                               "electrical and computer engineering"],
    "data science": ["data science", "data analytics", "computer science", "statistics",
                     "applied mathematics", "machine learning"],
    "information technology": ["information technology", "it", "information systems",
                               "computer science", "mis"],
    "mechanical engineering": ["mechanical engineering", "me", "mech eng"],
    "civil engineering": ["civil engineering", "ce", "structural engineering"],
    "biology": ["biology", "biological sciences", "biochemistry", "biomedical"],
    "mathematics": ["mathematics", "math", "applied mathematics", "statistics"],
    "physics": ["physics", "applied physics", "astrophysics"],
    "chemistry": ["chemistry", "biochemistry", "chemical engineering"],
    "business": ["business", "business administration", "finance", "accounting",
                 "marketing", "management", "economics", "mba"],
    "economics": ["economics", "business", "finance", "political economy"],
    "psychology": ["psychology", "cognitive science", "neuroscience"],
    "engineering": ["engineering", "mechanical engineering", "civil engineering",
                    "electrical engineering", "computer engineering", "chemical engineering",
                    "biomedical engineering", "aerospace engineering"],
}


def _normalize(s: str) -> str:
    return s.strip().lower()


def _major_matches(student_major: str, scholarship_majors: list[str]) -> bool:
    if not scholarship_majors:
        return True  # No major restriction
    sm = _normalize(student_major)

    # Direct match
    for m in scholarship_majors:
        if _normalize(m) == sm:
            return True

    # Alias match: check if any scholarship major's alias list contains the student major
    for m in scholarship_majors:
        nm = _normalize(m)
        # Check aliases of the scholarship major
        for alias_key, aliases in MAJOR_ALIASES.items():
            if nm in aliases or nm == alias_key:
                if sm in aliases or sm == alias_key:
                    return True

    # Also check if student major aliases match any scholarship major
    for alias_key, aliases in MAJOR_ALIASES.items():
        if sm in aliases or sm == alias_key:
            for m in scholarship_majors:
                if _normalize(m) in aliases or _normalize(m) == alias_key:
                    return True

    return False


def _citizenship_matches(student_citizenship: str, scholarship_citizenship: list[str]) -> bool:
    if not scholarship_citizenship:
        return True
    sc = _normalize(student_citizenship)
    for c in scholarship_citizenship:
        nc = _normalize(c)
        if nc == sc:
            return True
        if nc == "any" or nc == "all":
            return True
        if "international" in nc and "international" in sc:
            return True
        if "us citizen" in nc and ("us citizen" in sc or "u.s. citizen" in sc):
            return True
        if "permanent resident" in nc and "permanent resident" in sc:
            return True
        if "daca" in nc and "daca" in sc:
            return True
    return False


class ScholarshipDB:
    def __init__(self):
        with open(DATA_PATH, "r") as f:
            self.scholarships = json.load(f)

    def search(self, profile: dict) -> list[dict]:
        """Filter scholarships by hard eligibility criteria."""
        today = date.today()
        results = []

        for sch in self.scholarships:
            elig = sch.get("eligibility", {})

            # Filter expired deadlines
            try:
                deadline = datetime.strptime(sch["deadline"], "%Y-%m-%d").date()
                if deadline < today:
                    continue
            except (ValueError, KeyError):
                continue

            # Filter by GPA
            gpa_min = elig.get("gpa_minimum")
            student_gpa = profile.get("gpa")
            if gpa_min and student_gpa and student_gpa < gpa_min:
                continue

            # Filter by year
            sch_years = elig.get("year", [])
            student_year = profile.get("year")
            if sch_years and student_year:
                if _normalize(student_year) not in [_normalize(y) for y in sch_years]:
                    continue

            # Filter by citizenship
            sch_citizenship = elig.get("citizenship", [])
            student_citizenship = profile.get("citizenship")
            if sch_citizenship and student_citizenship:
                if not _citizenship_matches(student_citizenship, sch_citizenship):
                    continue

            # Filter by major (fuzzy)
            sch_majors = elig.get("majors", [])
            student_major = profile.get("major")
            if sch_majors and student_major:
                if not _major_matches(student_major, sch_majors):
                    continue

            results.append(sch)

        return results

    def get_by_id(self, scholarship_id: str) -> dict | None:
        for sch in self.scholarships:
            if sch["id"] == scholarship_id:
                return sch
        return None

    def get_stats(self) -> dict:
        today = date.today()
        active = []
        for sch in self.scholarships:
            try:
                deadline = datetime.strptime(sch["deadline"], "%Y-%m-%d").date()
                if deadline >= today:
                    active.append(sch)
            except (ValueError, KeyError):
                continue

        tags_count = {}
        for sch in active:
            for tag in sch.get("tags", []):
                tags_count[tag] = tags_count.get(tag, 0) + 1

        deadlines_by_month = {}
        for sch in active:
            month = sch["deadline"][:7]
            deadlines_by_month[month] = deadlines_by_month.get(month, 0) + 1

        return {
            "total": len(self.scholarships),
            "active": len(active),
            "categories": tags_count,
            "deadlines_by_month": deadlines_by_month,
        }
