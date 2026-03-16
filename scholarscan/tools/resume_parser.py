import json
import pdfplumber
from agent.llm import call_nemotron_json
from agent.prompts import RESUME_EXTRACTION_PROMPT


def extract_text_from_pdf(pdf_file) -> str:
    """Extract all text from an uploaded PDF file."""
    text_parts = []
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n\n".join(text_parts)


def parse_resume(pdf_file) -> dict:
    """Parse a resume PDF and return a structured student profile."""
    resume_text = extract_text_from_pdf(pdf_file)
    if not resume_text.strip():
        raise ValueError("Could not extract any text from the PDF. Please try a different file.")

    profile = call_nemotron_json(
        system_prompt=RESUME_EXTRACTION_PROMPT,
        user_prompt=f"Here is the resume text to parse:\n\n{resume_text}",
        temperature=0.3,
    )

    # Ensure all expected fields exist
    defaults = {
        "name": None, "email": None, "university": None, "major": None,
        "minor": None, "degree_level": None, "year": None, "gpa": None,
        "graduation_date": None, "citizenship": None, "demographics": [],
        "financial_need": None, "extracurriculars": None, "work_experience": None,
        "skills": [], "achievements": None, "interests": [], "state": None,
    }
    for key, default in defaults.items():
        if key not in profile or profile[key] is None:
            profile[key] = default

    # Ensure GPA is float
    if profile["gpa"] is not None:
        try:
            profile["gpa"] = float(profile["gpa"])
        except (ValueError, TypeError):
            profile["gpa"] = None

    return profile
