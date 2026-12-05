import streamlit as st
import pandas as pd

from services.skill_normalizer import normalize_skills
from services.resume_pdf_extractor import extract_pdf_pages
from services.resume_parser import parse_resume_pages
from services.resume_skill_extractor import extract_resume_skills
from services.candidate_profile import build_candidate_profile
from services.recommendation_engine import (
    recommend_career_families,
)
from services.career_stage import CAREER_STAGES
from services.recommendation_explainer import (
    explain_recommendations,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Career Mentor",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #0B1120;
        color: #E5E7EB;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263244;
    }

    h1, h2, h3 {
        color: #F8FAFC;
    }

    .hero {
        padding: 24px;
        border-radius: 16px;
        background: linear-gradient(
            120deg, #172554, #123047
        );
        border: 1px solid #23445C;
        margin-bottom: 20px;
    }

    .hero p {
        color: #CBD5E1;
        margin-bottom: 0;
    }

    .metric-card {
        background: #111827;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #263244;
        min-height: 100px;
    }

    .metric-label {
        color: #94A3B8;
        font-size: 13px;
    }

    .metric-value {
        color: #2DD4BF;
        font-size: 25px;
        font-weight: 700;
        margin-top: 5px;
    }

    .section-note {
        color: #94A3B8;
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background: #111827;
        border: 1px solid #263244;
        padding: 14px;
        border-radius: 12px;
    }

    div[data-testid="stMetricValue"] {
        color: #2DD4BF;
    }

    .stButton button {
        border-radius: 8px;
        font-weight: 600;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #2DD4BF;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>🎯 AI Career Mentor</h1>
        <p>
            Discover suitable career paths, compare opportunities,
            and identify the skills you need to develop.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SIDEBAR: STUDENT PROFILE
# --------------------------------------------------

with st.sidebar:
    st.markdown("## 👤 Your Profile")
    st.caption("Enter your details to generate recommendations.")

    profile_source = st.radio(
        "Profile source",
        ["Manual entry", "Resume PDF"],
        horizontal=True,
        key="profile_source",
    )

    resume_file = None
    if profile_source == "Resume PDF":
        resume_file = st.file_uploader(
            "Upload your resume",
            type=["pdf"],
            help="Text-based PDFs are supported; scanned PDFs are not.",
        )

    with st.form("student_profile_form"):
        student_name = st.text_input(
            "Name",
            placeholder="Enter your name",
        )

        education = st.selectbox(
            "Education",
            [
                "Diploma",
                "Undergraduate",
                "Postgraduate",
                "Graduate",
                "Other",
            ],
            index=1,
        )

        interests = st.text_input(
            "Career Interests",
            placeholder="AI, Data Science, Cloud...",
        )

        skills_text = ""
        if profile_source == "Manual entry":
            skills_text = st.text_area(
                "Your Skills",
                placeholder="Python, SQL, Machine Learning",
                height=120,
                help="Separate skills with commas.",
            )

        career_stage = st.selectbox(
            "Career Stage",
            CAREER_STAGES,
        )

        submitted = st.form_submit_button(
            "Analyze My Profile",
            use_container_width=True,
            type="primary",
        )


# --------------------------------------------------
# RECOMMENDATION GENERATION
# --------------------------------------------------

if submitted:
    candidate_profile = None
    resume_processing_failed = False

    if profile_source == "Manual entry":
        raw_skills = [
            skill.strip()
            for skill in skills_text.split(",")
            if skill.strip()
        ]
        canonical_skills = normalize_skills(raw_skills)
    elif resume_file is None:
        canonical_skills = []
        resume_processing_failed = True
        st.error("Upload a resume PDF before analyzing your profile.")
    else:
        try:
            pages = extract_pdf_pages(resume_file.getvalue())
            parsed_pages = parse_resume_pages(pages)
            extracted_skill_mentions = extract_resume_skills(parsed_pages)
            candidate_profile = build_candidate_profile(
                extracted_skill_mentions,
                name=student_name,
                education=education,
                interests=interests,
            )
            canonical_skills = candidate_profile["canonical_skills"]
        except ValueError as error:
            canonical_skills = []
            resume_processing_failed = True
            st.session_state.pop("career_analysis", None)
            st.error(str(error))

    if not canonical_skills:
        st.session_state.pop("career_analysis", None)
        if profile_source == "Manual entry":
            st.error("Please enter at least one valid skill.")
        elif not resume_processing_failed:
            st.error(
                "No supported skills were found in this resume. "
                "Try a text-based PDF with a skills section."
            )

    else:
        with st.spinner("Analyzing your career profile..."):
            try:
                family_results = recommend_career_families(
                    student_skills=canonical_skills,
                    student_stage=career_stage,
                    top_families=20,
                    roles_per_family=5,
                )

                explanations = explain_recommendations(
                    family_results
                )

                st.session_state["career_analysis"] = {
                    "name": student_name,
                    "education": education,
                    "interests": interests,
                    "skills": canonical_skills,
                    "profile_source": profile_source,
                    "candidate_profile": candidate_profile,
                    "student_stage": career_stage,
                    "families": family_results,
                    "explanations": explanations,
                }

            except Exception as error:
                st.error(
                    "Unable to generate recommendations. "
                    "Check your project data and service modules."
                )
                st.exception(error)


# --------------------------------------------------
# DISPLAY HELPERS
# --------------------------------------------------

def get_field(record, field, default=None):
    """Safely retrieve a field from a dictionary or Series."""
    if isinstance(record, dict):
        return record.get(field, default)

    if isinstance(record, pd.Series):
        return record.get(field, default)

    return default


def as_dataframe(records):
    """Convert recommendation records into a DataFrame."""
    if isinstance(records, pd.DataFrame):
        return records.copy()

    if records is None:
        return pd.DataFrame()

    return pd.DataFrame(records)


def display_skill_list(skills):
    """Display a skill list without errors for missing values."""
    if not skills:
        st.caption("No skills listed.")

    elif isinstance(skills, str):
        st.write(skills)

    else:
        st.write(", ".join(map(str, skills)))


def display_role_table(roles):
    """Display role-level recommendation details."""
    roles_df = as_dataframe(roles)

    if roles_df.empty:
        st.info("No role details are available.")
        return

    desired_columns = [
        "Career",
        "Technical Fitness",
        "Career Suitability",
        "Family Type",
        "Family Adjusted Suitability",
        "Role Level",
    ]

    available_columns = [
        column
        for column in desired_columns
        if column in roles_df.columns
    ]

    if available_columns:
        display_df = roles_df[available_columns].copy()

        score_columns = [
            "Technical Fitness",
            "Career Suitability",
            "Family Adjusted Suitability",
        ]

        for column in score_columns:
            if column in display_df.columns:
                display_df[column] = display_df[column].apply(
                    lambda value: (
                        f"{float(value):.1f}%"
                        if pd.notna(value)
                        and isinstance(value, (int, float))
                        else value
                    )
                )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.dataframe(
            roles_df,
            use_container_width=True,
            hide_index=True,
        )


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

analysis = st.session_state.get("career_analysis")

if not analysis:
    st.info(
        "👈 Enter your profile in the sidebar and click "
        "**Analyze My Profile** to explore your career options."
    )

    st.markdown("### How it works")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 1. Profile")
        st.write(
            "Provide your existing skills and career stage."
        )

    with col2:
        st.markdown("#### 2. Discover")
        st.write(
            "Explore ranked career families and suitable roles."
        )

    with col3:
        st.markdown("#### 3. Improve")
        st.write(
            "Compare career paths and identify skills to develop."
        )

    st.stop()


# --------------------------------------------------
# EXTRACT RESULTS
# --------------------------------------------------

name = analysis["name"]
education = analysis["education"]
interests = analysis["interests"]
skills = analysis["skills"]
student_stage = analysis["student_stage"]
profile_source = analysis.get("profile_source", "Manual entry")
candidate_profile = analysis.get("candidate_profile")

families_df = as_dataframe(analysis["families"])
explanations = analysis["explanations"]

if families_df.empty:
    st.warning(
        "No career recommendations were generated "
        "for the submitted profile."
    )
    st.stop()

families_df = families_df.sort_values(
    "Family Score",
    ascending=False,
).reset_index(drop=True)

top_family = families_df.iloc[0]

top_family_name = top_family.get(
    "Role Family",
    "Not available",
)

top_family_score = float(
    top_family.get("Family Score", 0)
)

best_role = top_family.get(
    "Best Role",
    "Not available",
)

best_role_score = float(
    top_family.get("Best Role Score", 0)
)


# --------------------------------------------------
# PROFILE SUMMARY
# --------------------------------------------------

with st.expander("View Student Profile", expanded=False):
    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Name:** {name or 'Not provided'}")
        st.write(f"**Education:** {education}")
        st.write(f"**Career Stage:** {career_stage}")
        st.write(f"**Profile Source:** {profile_source}")

    with col2:
        st.write(f"**Interests:** {interests or 'Not specified'}")
        st.write(f"**Skills Provided:** {len(skills)}")

        with st.popover("View Canonical Skills"):
            display_skill_list(skills)

    if candidate_profile:
        with st.expander("View Resume Skill Evidence"):
            for skill_record in candidate_profile["skills"]:
                st.markdown(
                    f"**{skill_record['canonical_skill']}**"
                    + (
                        f" — {skill_record['proficiency']}"
                        if skill_record["proficiency"]
                        else ""
                    )
                )
                st.caption(
                    "Extracted as: "
                    + ", ".join(skill_record["extracted_skills"])
                )
                for evidence in skill_record["evidence"]:
                    st.caption(
                        f"Page {evidence['page']} · "
                        f"{evidence['section'].title()}"
                    )
                    st.write(evidence["excerpt"])


# --------------------------------------------------
# TABS
# --------------------------------------------------

overview_tab, compare_tab, gaps_tab = st.tabs(
    [
        "📊 Overview",
        "⚖️ Compare Paths",
        "🧩 Skill Gaps",
    ]
)


# ==================================================
# TAB 1: OVERVIEW
# ==================================================

with overview_tab:
    st.subheader("Your Career Overview")

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "Top Career Family",
            top_family_name,
        )

    with metric2:
        st.metric(
            "Family Score",
            f"{top_family_score:.1f}%",
        )

    with metric3:
        st.metric(
            "Recommended Roles",
            len(families_df),
        )

    st.caption(
        "Scores represent model-based skill alignment and "
        "career-stage adjustments, not employment probability."
    )

    st.divider()

    st.markdown("### Career Family Rankings")

    chart_df = families_df[
        ["Role Family", "Family Score"]
    ].head(10).copy()

    chart_df = chart_df.set_index("Role Family")

    st.bar_chart(
        chart_df,
        horizontal=True,
    )

    st.markdown("### Top Career Recommendations")

    for index, row in families_df.head(5).iterrows():
        family_name = row.get(
            "Role Family",
            "Unknown Family",
        )

        family_score = float(
            row.get("Family Score", 0)
        )

        recommended_role = row.get(
            "Best Role",
            "Not available",
        )

        role_score = float(
            row.get("Best Role Score", 0)
        )

        with st.container(border=True):
            left, right = st.columns([4, 1])

            with left:
                st.markdown(
                    f"**{index + 1}. {family_name}**"
                )
                st.write(
                    f"Best matching role: {recommended_role}"
                )
                st.caption(
                    f"Best role score: {role_score:.1f}%"
                )

            with right:
                st.metric(
                    "Family Score",
                    f"{family_score:.1f}%",
                )

            with st.expander("Explore roles in this family"):
                roles = row.get("Roles", [])
                display_role_table(roles)

    with st.expander("View All Career Family Scores"):
        st.dataframe(
            families_df[
                [
                    column
                    for column in [
                        "Role Family",
                        "Family Score",
                        "Best Role",
                        "Best Role Score",
                    ]
                    if column in families_df.columns
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )


# ==================================================
# TAB 2: COMPARE CAREER PATHS
# ==================================================

with compare_tab:
    st.subheader("Compare Career Paths")

    family_names = families_df["Role Family"].tolist()

    default_selection = family_names[:2]

    selected_families = st.multiselect(
        "Select career families to compare",
        options=family_names,
        default=default_selection,
        max_selections=4,
        help="Select two or more families for a side-by-side comparison.",
    )

    if not selected_families:
        st.info("Select career families above to begin comparing.")
    else:
        selected_df = families_df[
            families_df["Role Family"].isin(
                selected_families
            )
        ].copy()

        comparison_columns = st.columns(
            len(selected_df)
        )

        for column, (_, row) in zip(
            comparison_columns,
            selected_df.iterrows(),
        ):
            with column:
                st.markdown(
                    f"### {row['Role Family']}"
                )

                st.metric(
                    "Family Score",
                    f"{float(row['Family Score']):.1f}%",
                )

                st.write(
                    f"**Best Role:** "
                    f"{row.get('Best Role', 'Not available')}"
                )

                st.write(
                    f"**Best Role Score:** "
                    f"{float(row.get('Best Role Score', 0)):.1f}%"
                )

                with st.expander("View Matching Roles"):
                    display_role_table(
                        row.get("Roles", [])
                    )

        st.divider()

        st.markdown("### Score Comparison")

        comparison_chart = selected_df[
            ["Role Family", "Family Score"]
        ].set_index("Role Family")

        st.bar_chart(
            comparison_chart,
            horizontal=True,
        )

        st.markdown("### Comparison Table")

        comparison_table = selected_df[
            [
                column
                for column in [
                    "Role Family",
                    "Family Score",
                    "Best Role",
                    "Best Role Score",
                ]
                if column in selected_df.columns
            ]
        ].copy()

        st.dataframe(
            comparison_table,
            use_container_width=True,
            hide_index=True,
        )


# ==================================================
# TAB 3: SKILL GAPS
# ==================================================

with gaps_tab:
    st.subheader("Skills and Development Areas")

    st.markdown("### Your Current Skill Set")

    st.write(
        f"You have **{len(skills)} canonical skills** "
        "in your submitted profile."
    )

    display_skill_list(skills)

    st.divider()

    st.markdown("### Skills to Develop for Each Career Path")

    if isinstance(explanations, pd.DataFrame):
        explanation_records = explanations.to_dict(
            orient="records"
        )
    elif isinstance(explanations, list):
        explanation_records = explanations
    else:
        explanation_records = []

    if not explanation_records:
        st.info(
            "No skill-gap explanations are available "
            "for the current recommendations."
        )

    else:
        selected_gap_family = st.selectbox(
            "Choose a career family",
            options=family_names,
            key="gap_family_selector",
        )

        matching_explanation = next(
            (
                item
                for item in explanation_records
                if get_field(item, "Role Family")
                == selected_gap_family
            ),
            None,
        )

        if matching_explanation:
            st.markdown(
                f"### {get_field(matching_explanation, 'Role Family', 'Career Family')}"
            )

            best_role_explanation = get_field(
                matching_explanation,
                "Best Role",
                "Not available",
            )

            st.write(
                f"**Suggested Role:** {best_role_explanation}"
            )

            alignment = get_field(
                matching_explanation,
                "Skill Alignment",
            )

            if alignment is not None:
                st.write(
                    f"**Skill Alignment:** {alignment}"
                )

            why_it_fits = get_field(
            matching_explanation,
                "Why It Fits",
                ""
            )

            st.markdown("#### Why This Path Fits")

            if isinstance(why_it_fits, str) and why_it_fits.strip():
                st.write(why_it_fits)

            elif isinstance(why_it_fits, (list, tuple, set)):
                matched_skills = [
                    str(skill)
                    for skill in why_it_fits
                    if skill
                ]

                if matched_skills:
                    skill_text = ", ".join(matched_skills)

                    st.write(
                        f"Your profile aligns with this career path "
                        f"because you already have relevant skills in "
                        f"{skill_text}. These provide a starting point "
                        f"for developing the additional skills required "
                        f"for this career."
                    )
                else:
                    st.write(
                        "Your current profile shows limited direct skill "
                        "alignment with this career path. Focus on the "
                        "recommended development skills below."
                    )

            else:
                st.write(
                    "This career path is evaluated using your current "
                    "skills and the project's role-skill profiles. "
                    "Review the recommended development skills below "
                    "to identify areas for improvement."
                )

            development_skills = get_field(
                matching_explanation,
                "Skills To Develop",
                [],
            )

            st.markdown("#### Recommended Skills to Develop")
            display_skill_list(development_skills)

        else:
            st.info(
                "An explanation is not available for this family."
            )
# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()
st.caption(
    "AI Career Mentor | Career recommendations are based on "
    "your submitted skills, career stage, and the project's "
    "role-skill data. Use these results as guidance rather "
    "than a guarantee of career outcomes."
)