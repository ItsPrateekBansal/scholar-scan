import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from datetime import datetime, date
from tools.profile_builder import build_profile_from_form
from tools.resume_parser import parse_resume
from tools.scholarship_db import ScholarshipDB
from agent.orchestrator import run_pipeline
from generators.essay_drafter import draft_single_essay

st.set_page_config(
    page_title="ScholarScan",
    page_icon="\U0001f393",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Dark theme + polished CSS ───
st.markdown("""
<style>
    /* Hide Streamlit chrome */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    header[data-testid="stHeader"] {background: transparent;}

    /* Dark background */
    .stApp {
        background: linear-gradient(180deg, #0a0a1a 0%, #111128 50%, #0d0d20 100%);
    }

    .block-container {
        padding-top: 2rem;
        max-width: 900px;
    }

    /* Hero badge */
    .hero-badge {
        display: inline-block;
        background: rgba(118, 75, 226, 0.15);
        border: 1px solid rgba(118, 75, 226, 0.4);
        border-radius: 50px;
        padding: 6px 20px;
        font-size: 0.85rem;
        color: #c4a0ff;
        margin-bottom: 1rem;
    }

    /* Hero title */
    .hero-title {
        font-size: 3rem;
        font-weight: 800;
        line-height: 1.15;
        margin-bottom: 0.5rem;
        color: #ffffff;
    }
    .hero-title .gradient {
        background: linear-gradient(90deg, #76b852, #8DC26F, #43cea2, #185a9d);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    /* Hero subtitle */
    .hero-sub {
        color: #8888aa;
        font-size: 1.05rem;
        margin-bottom: 2rem;
        line-height: 1.5;
    }

    /* Form card */
    .form-card {
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 16px;
        padding: 2rem 2rem 1.5rem 2rem;
        margin-bottom: 2rem;
    }
    .form-card-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.25rem;
    }
    .form-card-sub {
        color: #7777aa;
        font-size: 0.9rem;
        margin-bottom: 1.5rem;
    }

    /* Field labels */
    .field-label {
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #9999bb;
        margin-bottom: 4px;
    }

    /* Streamlit input overrides for dark theme */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        background-color: #1e1e38 !important;
        border: 1px solid #2e2e50 !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }
    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {
        color: #555577 !important;
    }
    .stNumberInput > div > div > input {
        background-color: #1e1e38 !important;
        border: 1px solid #2e2e50 !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }

    /* Slider styling */
    .stSlider > div > div > div > div {
        background: linear-gradient(90deg, #764be2, #43cea2) !important;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 14px;
        padding: 18px;
        text-align: center;
    }
    div[data-testid="stMetric"] label {
        color: #8888aa !important;
        font-size: 0.85rem !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 1.8rem !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 10px;
        color: #8888aa;
        padding: 8px 20px;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(118, 75, 226, 0.2) !important;
        border-color: #764be2 !important;
        color: #c4a0ff !important;
    }

    /* Result card */
    .result-card {
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .result-card:hover {
        border-color: #764be2;
    }
    .sch-name {
        font-size: 1.1rem;
        font-weight: 700;
        color: #ffffff;
    }
    .sch-amount {
        color: #43cea2;
        font-weight: 700;
        font-size: 1.05rem;
    }
    .sch-provider {
        color: #8888aa;
        font-size: 0.85rem;
    }
    .sch-deadline {
        font-size: 0.85rem;
    }
    .deadline-urgent { color: #ff6b6b; }
    .deadline-soon { color: #ffd93d; }
    .deadline-ok { color: #43cea2; }
    .tag-met { color: #43cea2; font-size: 0.8rem; }
    .tag-partial { color: #ffd93d; font-size: 0.8rem; }
    .tag-missing { color: #ff6b6b; font-size: 0.8rem; }
    .tip-text { color: #c4a0ff; font-size: 0.85rem; font-style: italic; }

    /* Score bar */
    .score-bar-bg {
        background: #2a2a45;
        border-radius: 6px;
        height: 8px;
        width: 100%;
        overflow: hidden;
    }
    .score-bar-fill {
        height: 8px;
        border-radius: 6px;
    }
    .score-bar-green { background: linear-gradient(90deg, #43cea2, #76b852); }
    .score-bar-yellow { background: linear-gradient(90deg, #ffd93d, #f0a030); }
    .score-bar-red { background: linear-gradient(90deg, #ff6b6b, #ee5a24); }

    .score-num {
        font-size: 1.5rem;
        font-weight: 800;
        color: #ffffff;
    }
    .score-label {
        font-size: 0.75rem;
        color: #8888aa;
    }

    /* Essay card */
    .essay-card {
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 14px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .essay-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.5rem;
    }
    .essay-prompt-text {
        color: #9999bb;
        font-size: 0.9rem;
        font-style: italic;
        margin-bottom: 1rem;
    }
    .essay-body {
        color: #ccccdd;
        line-height: 1.7;
        font-size: 0.95rem;
        white-space: pre-wrap;
    }
    .essay-meta {
        color: #7777aa;
        font-size: 0.8rem;
        margin-top: 0.75rem;
    }

    /* Calendar entry */
    .cal-entry {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 16px;
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 10px;
        margin-bottom: 8px;
    }
    .cal-date {
        font-weight: 700;
        font-size: 0.9rem;
        min-width: 90px;
    }
    .cal-name {
        color: #ffffff;
        flex: 1;
    }
    .cal-match {
        font-size: 0.85rem;
        color: #8888aa;
    }

    /* Checklist */
    .check-item {
        background: #16162a;
        border: 1px solid #2a2a45;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 10px;
    }
    .check-title {
        font-weight: 700;
        color: #ffffff;
        font-size: 1rem;
    }
    .check-sub {
        color: #8888aa;
        font-size: 0.85rem;
        margin-top: 6px;
    }

    /* Button overrides */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background: linear-gradient(90deg, #764be2, #43cea2) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.6rem 2rem !important;
        font-size: 1rem !important;
    }

    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #764be2, #43cea2) !important;
    }

    /* Divider */
    hr {
        border-color: #2a2a45 !important;
    }

    /* Resume uploader */
    [data-testid="stFileUploader"] {
        background: #16162a;
        border: 1px dashed #2e2e50;
        border-radius: 12px;
        padding: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ─── State init ───
if "results" not in st.session_state:
    st.session_state.results = None
if "profile" not in st.session_state:
    st.session_state.profile = None

FINANCIAL_NEED_MAP = {1: "low", 2: "low", 3: "moderate", 4: "high", 5: "high"}
FINANCIAL_NEED_LABELS = {1: "1 - Low", 2: "2 - Low-Moderate", 3: "3 - Moderate", 4: "4 - Moderate-High", 5: "5 - High"}

DEGREE_OPTIONS = ["Bachelors", "Masters", "PhD"]
DEGREE_MAP = {"Bachelors": "bachelors", "Masters": "masters", "PhD": "phd"}

YEAR_OPTIONS = ["Freshman", "Sophomore", "Junior", "Senior", "Masters", "PhD"]
YEAR_MAP = {y: y.lower() for y in YEAR_OPTIONS}

GENDER_OPTIONS = ["Prefer not to say", "Male", "Female", "Non-binary", "Other"]

DEMOGRAPHIC_OPTIONS = [
    "first-generation", "woman in STEM", "underrepresented minority",
    "LGBTQ+", "veteran", "student with disability", "low-income",
]


# ─── INPUT PHASE ───
def show_input_phase():
    # Hero section
    st.markdown('<div style="text-align:center; padding-top: 1rem;">', unsafe_allow_html=True)
    st.markdown('<span class="hero-badge">\U0001f3c6 Hackathon Demo \u00b7 NVIDIA AI Challenge</span>', unsafe_allow_html=True)
    st.markdown("""
        <div class="hero-title">
            Find Your Perfect<br>
            <span class="gradient">Scholarship</span> with AI
        </div>
    """, unsafe_allow_html=True)
    st.markdown("""
        <div class="hero-sub">
            Tell us about yourself and our Nemotron-powered agent will<br>
            match you with scholarships you're most likely to win.
        </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Mode selector
    input_mode = st.radio(
        "How would you like to start?",
        ["Fill out my profile", "Upload my resume (PDF)"],
        horizontal=True,
        label_visibility="collapsed",
    )

    col_center = st.columns([0.5, 3, 0.5])[1]
    with col_center:
        if input_mode == "Upload my resume (PDF)":
            show_resume_mode()
        else:
            show_form_mode()


def show_resume_mode():
    uploaded = st.file_uploader("Upload your resume (PDF)", type=["pdf"], label_visibility="collapsed")
    if uploaded:
        if "parsed_resume" not in st.session_state:
            with st.spinner("Parsing your resume with AI..."):
                try:
                    st.session_state.parsed_resume = parse_resume(uploaded)
                except Exception as e:
                    st.error(f"Error parsing resume: {e}")
                    return
        st.success("Resume parsed! Review and complete your profile below.")
        show_form_mode(prefill=st.session_state.parsed_resume)


def show_form_mode(prefill=None):
    p = prefill or {}

    # Card container start
    st.markdown("""
        <div class="form-card">
            <div class="form-card-title">\U0001f4cb Your Student Profile</div>
            <div class="form-card-sub">Fill in your details for personalized scholarship matches</div>
        </div>
    """, unsafe_allow_html=True)

    with st.form("profile_form"):
        # Row 1: Name + GPA
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="field-label">FULL NAME</div>', unsafe_allow_html=True)
            name = st.text_input("Name", value=p.get("name", ""), placeholder="e.g. Jane Smith",
                                 label_visibility="collapsed")
        with col2:
            st.markdown('<div class="field-label">GPA (OUT OF 4.0)</div>', unsafe_allow_html=True)
            gpa = st.number_input("GPA", min_value=0.0, max_value=4.0, step=0.01,
                                  value=float(p["gpa"]) if p.get("gpa") else 3.5,
                                  label_visibility="collapsed")

        # Row 2: Major + Degree
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="field-label">MAJOR / FIELD OF STUDY</div>', unsafe_allow_html=True)
            major = st.text_input("Major", value=p.get("major", ""), placeholder="e.g. Computer Science",
                                  label_visibility="collapsed")
        with col2:
            st.markdown('<div class="field-label">DEGREE LEVEL</div>', unsafe_allow_html=True)
            degree_display = st.selectbox("Degree", DEGREE_OPTIONS, label_visibility="collapsed",
                                          index=0 if not p.get("degree_level") else
                                          next((i for i, d in enumerate(DEGREE_OPTIONS)
                                                if DEGREE_MAP[d] == p["degree_level"]), 0))

        # Row 3: Year + University
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="field-label">YEAR</div>', unsafe_allow_html=True)
            year_display = st.selectbox("Year", YEAR_OPTIONS, label_visibility="collapsed",
                                        index=2 if not p.get("year") else
                                        next((i for i, y in enumerate(YEAR_OPTIONS)
                                              if YEAR_MAP[y] == p["year"]), 2))
        with col2:
            st.markdown('<div class="field-label">UNIVERSITY</div>', unsafe_allow_html=True)
            university = st.text_input("University", value=p.get("university", ""),
                                       placeholder="e.g. San Jose State University",
                                       label_visibility="collapsed")

        # Row 4: Citizenship + State
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="field-label">NATIONALITY / CITIZENSHIP</div>', unsafe_allow_html=True)
            citizenship = st.selectbox("Citizenship",
                                       ["US citizen", "permanent resident", "international", "DACA/undocumented"],
                                       label_visibility="collapsed")
        with col2:
            st.markdown('<div class="field-label">STATE / COUNTRY</div>', unsafe_allow_html=True)
            state = st.text_input("State", value=p.get("state", ""), placeholder="e.g. California, Texas",
                                  label_visibility="collapsed")

        # Row 5: Demographics + Gender
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="field-label">ETHNICITY / BACKGROUND</div>', unsafe_allow_html=True)
            demographics = st.multiselect("Demographics", DEMOGRAPHIC_OPTIONS,
                                          default=p.get("demographics", []),
                                          label_visibility="collapsed",
                                          placeholder="Select all that apply...")
        with col2:
            st.markdown('<div class="field-label">GENDER</div>', unsafe_allow_html=True)
            gender = st.selectbox("Gender", GENDER_OPTIONS, label_visibility="collapsed")

        # Financial Need Slider
        st.markdown('<div class="field-label">FINANCIAL NEED LEVEL</div>', unsafe_allow_html=True)
        need_val = st.slider("Financial Need", min_value=1, max_value=5, value=3,
                             label_visibility="collapsed")
        need_col1, need_col2 = st.columns([4, 1])
        with need_col1:
            st.markdown('<span style="color:#555577;font-size:0.8rem;">Low Need &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; High Need</span>', unsafe_allow_html=True)
        with need_col2:
            st.markdown(f'<span style="color:#43cea2;font-weight:700;font-size:0.9rem;">{FINANCIAL_NEED_LABELS[need_val]}</span>', unsafe_allow_html=True)

        # Text areas
        st.markdown('<div class="field-label">EXTRACURRICULAR ACTIVITIES & ACHIEVEMENTS</div>', unsafe_allow_html=True)
        extracurriculars = st.text_area("Extracurriculars", value=p.get("extracurriculars", ""),
                                        placeholder="e.g. Student council president, robotics team captain, volunteer at food bank, 3 years debate...",
                                        label_visibility="collapsed", height=80)

        st.markdown('<div class="field-label">WORK / RESEARCH / INTERNSHIP EXPERIENCE</div>', unsafe_allow_html=True)
        work_experience = st.text_area("Work", value=p.get("work_experience", ""),
                                       placeholder="e.g. 2 summers at NASA JPL, published research paper in machine learning, part-time software developer...",
                                       label_visibility="collapsed", height=80)

        st.markdown('<div class="field-label">CAREER GOALS & INTERESTS</div>', unsafe_allow_html=True)
        interests_text = st.text_input("Interests", value=", ".join(p.get("interests", [])),
                                       placeholder="e.g. AI/ML, sustainability, education, healthcare",
                                       label_visibility="collapsed")

        st.markdown('<div class="field-label">SKILLS</div>', unsafe_allow_html=True)
        skills_text = st.text_input("Skills", value=", ".join(p.get("skills", [])),
                                    placeholder="e.g. Python, Machine Learning, Leadership, Public Speaking",
                                    label_visibility="collapsed")

        # Options row
        col1, col2 = st.columns(2)
        with col1:
            skip_essays = st.checkbox("Skip essay drafting (faster results)", value=True)
        with col2:
            pass

        st.markdown("")  # spacer
        submitted = st.form_submit_button(
            "\U0001f50d Find My Scholarships", type="primary", use_container_width=True
        )

    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
            return
        if not major.strip():
            st.error("Please enter your major.")
            return

        # Parse comma-separated skills and interests
        skills = [s.strip() for s in skills_text.split(",") if s.strip()] if skills_text else []
        interests = [i.strip() for i in interests_text.split(",") if i.strip()] if interests_text else []

        # Add gender to demographics if relevant
        demos = list(demographics)
        if gender == "Female" and "woman in STEM" not in demos:
            demos.append("woman in STEM")

        form_data = {
            "name": name, "email": "", "university": university, "major": major,
            "minor": None, "degree_level": DEGREE_MAP[degree_display],
            "year": YEAR_MAP[year_display], "gpa": gpa,
            "graduation_date": "", "citizenship": citizenship,
            "demographics": demos, "financial_need": FINANCIAL_NEED_MAP[need_val],
            "extracurriculars": extracurriculars, "work_experience": work_experience,
            "skills": skills, "achievements": extracurriculars,  # combined
            "interests": interests,
            "state": state if state else None,
        }

        profile = build_profile_from_form(form_data)
        st.session_state.profile = profile

        progress_bar = st.progress(0)
        status_text = st.empty()

        def on_progress(step, total, message):
            progress_bar.progress(step / total)
            status_text.markdown(f"**Step {step}/{total}:** {message}")

        with st.spinner("Running ScholarScan agent..."):
            results = run_pipeline(profile, progress_callback=on_progress, skip_essays=skip_essays)

        progress_bar.progress(1.0)
        status_text.markdown("**Done!**")
        st.session_state.results = results
        st.rerun()


# ─── RESULTS PHASE ───
def show_results_phase():
    results = st.session_state.results
    profile = st.session_state.profile
    ranked = results.get("ranked_scholarships", [])
    stats = results.get("summary_stats", {})

    # Header
    st.markdown("""
        <div style="text-align:center;margin-bottom:0.5rem;">
            <span class="hero-badge">\U0001f3c6 ScholarScan Results</span>
        </div>
    """, unsafe_allow_html=True)

    col_back = st.columns([1, 3, 1])
    with col_back[0]:
        if st.button("\u2190 Start Over"):
            st.session_state.results = None
            st.session_state.profile = None
            if "parsed_resume" in st.session_state:
                del st.session_state.parsed_resume
            st.rerun()

    # Summary cards
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("\U0001f3af Matches", stats.get("total_matched", 0))
    c2.metric("\U0001f4b0 Potential Value", stats.get("total_potential_value", "$0"))
    c3.metric("\u23f0 Urgent (< 30d)", stats.get("urgent_count", 0))
    c4.metric("\U0001f3c6 Top Score", stats.get("top_match_score", 0))

    if results.get("errors"):
        with st.expander("Warnings"):
            for err in results["errors"]:
                st.warning(err)

    st.markdown("")

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "\U0001f3af Top Matches", "\U0001f4dd Essay Drafts",
        "\U0001f4c5 Deadlines", "\u2705 Checklist",
    ])

    with tab1:
        show_matches_tab(ranked)
    with tab2:
        if not results.get("essay_drafts"):
            st.markdown("""
                <div class="essay-card" style="text-align:center;padding:2rem;">
                    <div style="font-size:2rem;margin-bottom:0.5rem;">\U0001f4dd</div>
                    <div class="essay-title">No essays generated yet</div>
                    <div class="essay-meta">Click below to generate personalized essays for your top 3 matches</div>
                </div>
            """, unsafe_allow_html=True)
            if ranked and st.button("\U0001f4dd Generate Essays Now", type="primary", use_container_width=True):
                with st.spinner("Drafting essays for top 3 matches..."):
                    from generators.essay_drafter import draft_essays
                    st.session_state.results["essay_drafts"] = draft_essays(profile, ranked[:3])
                    st.rerun()
        else:
            show_essays_tab(results.get("essay_drafts", []), profile)
    with tab3:
        show_calendar_tab(ranked)
    with tab4:
        show_checklist_tab(ranked, results.get("essay_drafts", []))


def show_matches_tab(ranked):
    if not ranked:
        st.info("No matching scholarships found. Try adjusting your profile.")
        return

    for i, sch in enumerate(ranked):
        score = sch.get("match_score", 0)
        days = sch.get("days_until_deadline", 999)
        deadline_str = sch.get("deadline", "N/A")

        # Score bar color
        if score >= 75:
            bar_class = "score-bar-green"
        elif score >= 50:
            bar_class = "score-bar-yellow"
        else:
            bar_class = "score-bar-red"

        # Deadline color
        if days <= 30:
            dl_class = "deadline-urgent"
            dl_icon = "\U0001f534"
        elif days <= 60:
            dl_class = "deadline-soon"
            dl_icon = "\U0001f7e1"
        else:
            dl_class = "deadline-ok"
            dl_icon = "\U0001f7e2"

        # Criteria tags
        met = sch.get("criteria_met", [])
        partial = sch.get("criteria_partial", [])
        missing = sch.get("criteria_missing", [])
        tip = sch.get("quick_tip", "")

        met_html = " ".join([f'<span class="tag-met">\u2705 {c}</span>' for c in met[:5]])
        partial_html = " ".join([f'<span class="tag-partial">\u26a0\ufe0f {c}</span>' for c in partial[:3]])
        missing_html = " ".join([f'<span class="tag-missing">\u274c {c}</span>' for c in missing[:2]])
        tip_html = f'<div class="tip-text">\U0001f4a1 {tip}</div>' if tip else ""

        st.markdown(f"""
            <div class="result-card">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div style="flex:1;">
                        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;">
                            <span style="color:#555577;font-weight:700;font-size:0.85rem;">#{i+1}</span>
                            <span class="sch-name">{sch.get('name', 'Unknown')}</span>
                            <span class="sch-amount">{sch.get('amount', '')}</span>
                        </div>
                        <div class="sch-provider">{sch.get('provider', '')} &nbsp;\u00b7&nbsp;
                            <span class="sch-deadline {dl_class}">{dl_icon} Due: {deadline_str} ({days} days left)</span>
                        </div>
                        <div style="margin-top:8px;">{met_html} {partial_html} {missing_html}</div>
                        {tip_html}
                    </div>
                    <div style="text-align:center;min-width:70px;">
                        <div class="score-num">{score}</div>
                        <div class="score-label">/ 100</div>
                        <div class="score-bar-bg" style="margin-top:6px;">
                            <div class="score-bar-fill {bar_class}" style="width:{score}%;"></div>
                        </div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)


def show_essays_tab(essays, profile):
    if not essays:
        return

    for essay in essays:
        draft_text = essay.get("draft", "").replace("\n", "<br>")
        meta_parts = []
        if essay.get("word_count"):
            meta_parts.append(f"\U0001f4c4 {essay['word_count']} words")
        if essay.get("key_experiences_used"):
            meta_parts.append(f"\U0001f4cc Used: {', '.join(essay['key_experiences_used'])}")
        if essay.get("tone_notes"):
            meta_parts.append(f"\U0001f3a8 {essay['tone_notes']}")

        st.markdown(f"""
            <div class="essay-card">
                <div class="essay-title">\U0001f4dd {essay.get('scholarship_name', 'Unknown')}</div>
                <div class="essay-prompt-text">Prompt: "{essay.get('essay_prompt', 'N/A')}"</div>
                <div class="essay-body">{draft_text}</div>
                <div class="essay-meta">{' &nbsp;\u00b7&nbsp; '.join(meta_parts)}</div>
            </div>
        """, unsafe_allow_html=True)

        regen_key = f"regen_{essay.get('scholarship_id', '')}"
        if st.button(f"\U0001f504 Regenerate", key=regen_key):
            with st.spinner("Regenerating essay..."):
                ranked = st.session_state.results.get("ranked_scholarships", [])
                sch = next((s for s in ranked if s.get("id") == essay.get("scholarship_id")), None)
                if sch and profile:
                    new_essay = draft_single_essay(profile, sch, temperature=0.9)
                    for idx, e in enumerate(st.session_state.results["essay_drafts"]):
                        if e.get("scholarship_id") == essay.get("scholarship_id"):
                            st.session_state.results["essay_drafts"][idx] = new_essay
                            break
                    st.rerun()


def show_calendar_tab(ranked):
    if not ranked:
        st.info("No scholarships to display.")
        return

    by_deadline = sorted(ranked, key=lambda x: x.get("deadline", "9999-99-99"))

    st.markdown("""
        <div style="display:flex;gap:20px;margin-bottom:1rem;">
            <span class="deadline-urgent">\U0001f534 &lt; 30 days</span>
            <span class="deadline-soon">\U0001f7e1 30\u201360 days</span>
            <span class="deadline-ok">\U0001f7e2 60+ days</span>
        </div>
    """, unsafe_allow_html=True)

    for sch in by_deadline:
        days = sch.get("days_until_deadline", 999)
        score = sch.get("match_score", 0)
        deadline = sch.get("deadline", "N/A")
        name = sch.get("name", "Unknown")
        amount = sch.get("amount", "")

        if days <= 30:
            dl_class = "deadline-urgent"
        elif days <= 60:
            dl_class = "deadline-soon"
        else:
            dl_class = "deadline-ok"

        st.markdown(f"""
            <div class="cal-entry">
                <span class="cal-date {dl_class}">{deadline}</span>
                <span class="cal-name">{name} <span style="color:#43cea2;">{amount}</span></span>
                <span class="cal-match">{score}% match</span>
            </div>
        """, unsafe_allow_html=True)


def show_checklist_tab(ranked, essays):
    if not ranked:
        st.info("No scholarships to display.")
        return

    essay_ids = {e.get("scholarship_id") for e in essays}

    st.markdown("""
        <div style="color:#8888aa;font-size:0.9rem;margin-bottom:1rem;">
            Your top 10 scholarships with action items
        </div>
    """, unsafe_allow_html=True)

    for sch in ranked[:10]:
        sid = sch.get("id", "")
        name = sch.get("name", "Unknown")
        deadline = sch.get("deadline", "N/A")
        url = sch.get("url", "")
        has_essay = sid in essay_ids

        essay_status = '<span class="tag-met">\u2705 Essay draft ready</span>' if has_essay else '<span class="tag-partial">\u2b1c Essay needed</span>' if sch.get("essay_prompt") else ""
        reqs = sch.get("eligibility", {}).get("other_requirements", [])
        reqs_html = " ".join([f'<span class="tag-partial">\u2b1c {r}</span>' for r in reqs])
        link_html = f'<a href="{url}" target="_blank" style="color:#764be2;text-decoration:none;">\U0001f517 Apply here</a>' if url else ""

        st.markdown(f"""
            <div class="check-item">
                <div class="check-title">{name}</div>
                <div class="check-sub">Due: {deadline} &nbsp;\u00b7&nbsp; {sch.get('amount', '')}</div>
                <div style="margin-top:8px;">{essay_status} {reqs_html}</div>
                <div style="margin-top:6px;">{link_html}</div>
            </div>
        """, unsafe_allow_html=True)


# ─── Main ───
if st.session_state.results is not None:
    show_results_phase()
else:
    show_input_phase()
