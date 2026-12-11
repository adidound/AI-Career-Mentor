from __future__ import annotations

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services.candidate_profile import build_candidate_profile
from services.career_stage import CAREER_STAGES
from services.recommendation_engine import recommend_career_families
from services.recommendation_explainer import explain_recommendations
from services.resume_parser import parse_resume_pages
from services.resume_pdf_extractor import extract_pdf_pages
from services.resume_skill_extractor import extract_resume_skills
from services.skill_classifier import classify_skill
from services.skill_normalizer import normalize_skills
from services.profile_store import (
    initialize_profile_database,
    create_profile,
    get_profiles_by_email,
    get_profile,
    update_profile_details,
    update_profile_analysis,
    delete_profile,
)
from services.learning_recommender import get_learning_resources
from ui.layout import render_page_header
from ui.sidebar import render_sidebar
from ui.theme import apply_theme

st.set_page_config(
    page_title="AI Career Mentor",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGE_DESCRIPTIONS = {
    "Overview": "A personalized view of your career direction and next steps.",
    "My Profile": "Build or update your profile to personalize career guidance.",
    "Career Matches": "Explore career families and roles ranked against your profile.",
    "Skill Gap Analysis": "Compare your current skills with skills required for matched roles.",
    "Learning Roadmap": "Turn prioritized skill gaps into a focused development path.",
    "Career Insights": "Understand the strongest signals in your career recommendations.",
}
EDUCATION_OPTIONS = [
    "Diploma",
    "Undergraduate",
    "Postgraduate",
    "Graduate",
    "Other",
]
PROFILE_DEFAULTS = {
    "name": "",
    "education": "Undergraduate",
    "interests": "",
    "skills": "",
    "career_stage": CAREER_STAGES[0],
    "profile_source": "Manual entry",
    "resume_bytes": None,
}


def initialize_profile_state() -> None:
    initialize_profile_database()
    if "profile_draft" not in st.session_state:
        st.session_state["profile_draft"] = PROFILE_DEFAULTS.copy()

    draft = st.session_state["profile_draft"]
    for widget_key, draft_key in (
        ("profile_name", "name"),
        ("profile_education", "education"),
        ("profile_interests", "interests"),
        ("profile_skills", "skills"),
        ("profile_career_stage", "career_stage"),
        ("profile_source", "profile_source"),
    ):
        st.session_state[widget_key] = draft[draft_key]

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Overview"
    if "last_rendered_page" not in st.session_state:
        st.session_state["last_rendered_page"] = "Overview"
    if "active_profile_id" not in st.session_state:
        st.session_state["active_profile_id"] = None
    if st.session_state["active_profile_id"]:
        saved_profile = get_profile(st.session_state["active_profile_id"])
        if saved_profile:
            analysis = saved_profile.get("analysis")
            if analysis:
                st.session_state["career_analysis"] = analysis
        else:
            st.session_state["active_profile_id"] = None
            st.session_state.pop("career_analysis", None)


def save_profile_draft() -> None:
    """Keep editable profile fields when navigation changes pages."""
    if st.session_state.get("last_rendered_page") != "My Profile":
        return

    draft = st.session_state["profile_draft"]
    for widget_key, draft_key in (
        ("profile_name", "name"),
        ("profile_education", "education"),
        ("profile_interests", "interests"),
        ("profile_skills", "skills"),
        ("profile_career_stage", "career_stage"),
        ("profile_source", "profile_source"),
    ):
        if widget_key in st.session_state:
            draft[draft_key] = st.session_state[widget_key]


def save_resume_upload() -> None:
    uploaded_file = st.session_state.get("profile_resume_upload")
    st.session_state["profile_draft"]["resume_bytes"] = (
        uploaded_file.getvalue() if uploaded_file is not None else None
    )


def extract_docx_resume_text(resume_bytes: bytes) -> list:
    try:
        from docx import Document
        from io import BytesIO
    except ImportError as error:
        raise ValueError(
            "DOCX support is not installed. Install python-docx and try again."
        ) from error

    document = Document(BytesIO(resume_bytes))
    lines = []
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            lines.append(paragraph.text.strip())
    for table in document.tables:
        for row in table.rows:
            lines.append(" | ".join(
                cell.text.strip() for cell in row.cells if cell.text.strip()
            ))
    text = "\n".join(lines).strip()
    if not text:
        raise ValueError("No selectable text was found in this DOCX resume.")
    return [{"page": 1, "text": text}]


def navigate_to(page: str) -> None:
    st.session_state["active_page"] = page


def generate_profile_analysis(
    student_name: str,
    education: str,
    interests: str,
    profile_source: str,
    skills_text: str,
    resume_bytes: bytes | None,
    career_stage: str,
    resume_filename: str = "",
) -> dict:
    candidate_profile = None
    if profile_source == "Manual entry":
        raw_skills = [
            skill.strip()
            for skill in skills_text.split(",")
            if skill.strip()
        ]
        canonical_skills = normalize_skills(raw_skills)
        if not canonical_skills:
            raise ValueError("Please enter at least one valid skill.")
    else:
        if not resume_bytes:
            raise ValueError("Upload a resume PDF or DOCX before analyzing your profile.")
        suffix = resume_filename.lower().rsplit(".", 1)[-1] if "." in resume_filename else ""
        if suffix == "docx":
            pages = extract_docx_resume_text(resume_bytes)
        else:
            pages = extract_pdf_pages(resume_bytes)
        parsed_pages = parse_resume_pages(pages)
        extracted_skill_mentions = extract_resume_skills(parsed_pages)
        candidate_profile = build_candidate_profile(
            extracted_skill_mentions,
            name=student_name,
            education=education,
            interests=interests,
        )
        canonical_skills = candidate_profile["canonical_skills"]
        if not canonical_skills:
            raise ValueError(
                "No supported skills were found in this resume. "
                "Try a text-based PDF with a skills section."
            )

    family_results = recommend_career_families(
        student_skills=canonical_skills,
        student_stage=career_stage,
        top_families=20,
        roles_per_family=5,
    )
    return {
        "name": student_name,
        "education": education,
        "interests": interests,
        "skills": canonical_skills,
        "profile_source": profile_source,
        "candidate_profile": candidate_profile,
        "student_stage": career_stage,
        "families": family_results,
        "explanations": explain_recommendations(family_results),
    }


def as_dataframe(records) -> pd.DataFrame:
    if isinstance(records, pd.DataFrame):
        return records.copy()
    if records is None:
        return pd.DataFrame()
    return pd.DataFrame(records)


def get_field(record, field, default=None):
    if isinstance(record, dict):
        return record.get(field, default)
    if isinstance(record, pd.Series):
        return record.get(field, default)
    return default


def display_skill_list(skills) -> None:
    if not skills:
        st.caption("No skills listed.")
        return

    if isinstance(skills, str):
        skills = [skill.strip() for skill in skills.split(",") if skill.strip()]

    pills = "".join(
        f'<span class="acm-skill-pill">{html.escape(str(skill))}</span>'
        for skill in skills
        if skill
    )
    if pills:
        st.markdown(
            f'<div class="acm-skill-list">{pills}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.caption("No skills listed.")


def display_role_table(roles) -> None:
    roles_df = as_dataframe(roles)
    if roles_df.empty:
        st.info("No role details are available for this career family.")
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
        column for column in desired_columns if column in roles_df.columns
    ]
    display_df = roles_df[available_columns].copy()
    if "Role Level" in display_df.columns:
        unspecified_levels = display_df["Role Level"].map(
            lambda value: (
                pd.isna(value)
                or str(value).strip().casefold() in {"", "unspecified"}
            )
        )
        if unspecified_levels.all():
            display_df = display_df.drop(columns=["Role Level"])
        else:
            display_df.loc[
                unspecified_levels, "Role Level"
            ] = "__ACM_ROLE_LEVEL_DASH__"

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
                    if pd.notna(value) and isinstance(value, (int, float))
                    else value
                )
            )
    table_html = display_df.to_html(
        classes="acm-data-table",
        index=False,
        escape=True,
        border=0,
    )
    table_html = table_html.replace(
        "__ACM_ROLE_LEVEL_DASH__",
        "&#8212;",
    )
    st.markdown(table_html, unsafe_allow_html=True)


def get_theme_plot_colors() -> dict:
    theme_name = st.session_state.get("theme", "Light")
    if theme_name == "Dark":
        return {
            "text": "#F8FAFC",
            "grid": "#334155",
            "paper": "#0B1120",
            "plot": "#172337",
        }
    return {
        "text": "#0F172A",
        "grid": "#CBD5E1",
        "paper": "#FFFFFF",
        "plot": "#FFFFFF",
    }


def render_family_chart(
    families_df: pd.DataFrame,
    chart_key: str,
    limit: int = 12,
    selectable: bool = True,
) -> None:
    chart_df = families_df.head(limit).copy()
    if chart_df.empty or "Role Family" not in chart_df or "Family Score" not in chart_df:
        st.info("No career-family chart data is available.")
        return

    names = chart_df["Role Family"].tolist()
    scores = chart_df["Family Score"].astype(float).tolist()
    palette = ["#4338CA", "#7C3AED", "#06B6D4", "#0D9488", "#10B981", "#9333EA"]
    colors = [palette[index % len(palette)] for index in range(len(chart_df))]

    colors = list(reversed(colors))
    names = list(reversed(names))
    scores = list(reversed(scores))
    selected = st.session_state.get("selected_career_family")
    if selected in names:
        selected_index = names.index(selected)
        colors[selected_index] = "#4338CA"

    fig = go.Figure(
        go.Bar(
            x=scores,
            y=names,
            orientation="h",
            customdata=names,
            marker={
                "color": colors,
                "line": {"width": 0},
            },
            hovertemplate="<b>%{customdata}</b><br>Family score: %{x:.1f}%<extra></extra>",
        )
    )
    colors_theme = get_theme_plot_colors()
    fig.update_layout(
        template="plotly",
        height=max(330, 38 * len(names) + 90),
        margin={"l": 180, "r": 24, "t": 24, "b": 45},
        paper_bgcolor=colors_theme["paper"],
        plot_bgcolor=colors_theme["plot"],
        font={"family": "Inter, Manrope, sans-serif", "color": colors_theme["text"]},
        bargap=0.34,
        showlegend=False,
        xaxis={
            "title": "Family suitability score",
            "range": [0, 100],
            "ticksuffix": "%",
            "gridcolor": colors_theme["grid"],
            "zeroline": False,
        },
        yaxis={
            "title": None,
            "autorange": "reversed",
            "tickfont": {"size": 12},
        },
    )

    if selectable:
        plot_result = st.plotly_chart(
            fig,
            width="stretch",
            key=chart_key,
            on_select="rerun",
            selection_mode="points",
            config={"displayModeBar": True, "displaylogo": False},
        )
        selection = getattr(plot_result, "selection", None)
        if selection:
            points = (
                selection.get("points", [])
                if isinstance(selection, dict)
                else getattr(selection, "points", [])
            )
            if points:
                point = points[0]
                customdata = (
                    point.get("customdata")
                    if isinstance(point, dict)
                    else getattr(point, "customdata", None)
                )
                point_name = (
                    customdata
                    if customdata is not None
                    else (
                        point.get("y")
                        if isinstance(point, dict)
                        else getattr(point, "y", None)
                    )
                )
                if point_name in names:
                    st.session_state["selected_career_family"] = str(point_name)
                    st.session_state["show_all_career_families"] = False
    else:
        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": True, "displaylogo": False},
        )


def render_hero(title: str, message: str, kicker: str = "CAREER INTELLIGENCE") -> None:
    st.markdown(
        f"""
        <section class="acm-hero">
            <div class="acm-hero-kicker">{html.escape(kicker)}</div>
            <h2>{html.escape(title)}</h2>
            <p>{html.escape(message)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_onboarding() -> None:
    render_hero(
        "Your next chapter starts with your skills.",
        "Create a profile to uncover career families that fit, understand "
        "the skills that set you apart, and see what to build next.",
        "WELCOME TO AI CAREER MENTOR",
    )
    st.markdown(
        """
        <div class="acm-section-intro">
            <h2>A clearer path, built around you</h2>
            <p>Move from your current strengths to practical next steps.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    first, second, third = st.columns(3, gap="large")
    with first:
        st.markdown(
            """
            <article class="acm-step-card">
                <span class="acm-step-number">01</span>
                <h3>Discover</h3>
                <p>Explore career families and roles ranked from your profile.</p>
            </article>
            """,
            unsafe_allow_html=True,
        )
    with second:
        st.markdown(
            """
            <article class="acm-step-card">
                <span class="acm-step-number">02</span>
                <h3>Understand</h3>
                <p>See where your existing skills align and where gaps remain.</p>
            </article>
            """,
            unsafe_allow_html=True,
        )
    with third:
        st.markdown(
            """
            <article class="acm-step-card">
                <span class="acm-step-number">03</span>
                <h3>Develop</h3>
                <p>Use prioritized learning targets to guide your next steps.</p>
            </article>
            """,
            unsafe_allow_html=True,
        )
    st.button(
        "Create your profile",
        type="primary",
        width="stretch",
        on_click=navigate_to,
        args=("My Profile",),
        key="onboarding_profile",
    )


def render_profile(analysis) -> None:
    st.markdown("### Your saved profile")
    st.caption(
        "Create a persistent profile once, or access one previously saved with "
        "its registered email address."
    )

    create_tab, access_tab, manage_tab = st.tabs(
        ["Create New Profile", "Access Saved Profile", "Manage Active Profile"]
    )

    with create_tab:
        with st.container(border=True):
            email = st.text_input("Email address", key="create_profile_email")
            name = st.text_input("Student name", key="create_profile_name")
            col1, col2 = st.columns(2)
            with col1:
                education = st.selectbox("Education", EDUCATION_OPTIONS, key="create_profile_education")
                career_stage = st.selectbox("Career stage", CAREER_STAGES, key="create_profile_stage")
            with col2:
                interests = st.text_input("Career interests", key="create_profile_interests")
                profile_source = st.radio(
                    "Profile source",
                    ["Manual entry", "Resume PDF/DOCX"],
                    horizontal=True,
                    key="create_profile_source",
                )

            skills_text = ""
            resume_file = None
            if profile_source == "Manual entry":
                skills_text = st.text_area(
                    "Skills (comma separated)",
                    placeholder="Python, SQL, Machine Learning",
                    key="create_profile_skills",
                )
            else:
                resume_file = st.file_uploader(
                    "Choose a resume",
                    type=["pdf", "docx"],
                    key="create_profile_resume",
                )

            if st.button("Create & Analyze Profile", type="primary", width="stretch", key="create_profile_button"):
                if not email.strip():
                    st.error("Email address is required.")
                elif not name.strip():
                    st.error("Student name is required.")
                else:
                    resume_bytes = resume_file.getvalue() if resume_file else None
                    filename = resume_file.name if resume_file else ""
                    try:
                        with st.spinner("Extracting profile data and calculating career matches..."):
                            new_analysis = generate_profile_analysis(
                                name, education, interests, profile_source,
                                skills_text, resume_bytes, career_stage,
                                resume_filename=filename,
                            )
                        candidate_profile = new_analysis["candidate_profile"]
                        if candidate_profile is None:
                            candidate_profile = {
                                "name": name,
                                "education": education,
                                "interests": interests,
                                "extracted_skills": [],
                                "canonical_skills": new_analysis["skills"],
                                "skills": [],
                            }
                        profile = create_profile(
                            name=name,
                            email=email,
                            education=education,
                            interests=interests,
                            career_stage=career_stage,
                            profile_source=profile_source,
                            candidate_profile=candidate_profile,
                            analysis=new_analysis,
                            resume_bytes=resume_bytes,
                            original_filename=filename,
                            resume_metadata={"filename": filename} if filename else {},
                        )
                        st.session_state["active_profile_id"] = profile["id"]
                        st.session_state["career_analysis"] = new_analysis
                        st.session_state["selected_career_family"] = None
                        st.success(f"Profile created and saved for {email.strip().lower()}.")
                    except ValueError as error:
                        st.error(str(error))
                    except Exception as error:
                        st.error("Unable to create the profile.")
                        st.exception(error)

    with access_tab:
        lookup_email = st.text_input("Registered email address", key="lookup_profile_email")
        if st.button("Find My Profiles", key="lookup_profile_button"):
            st.session_state["profile_lookup_results"] = get_profiles_by_email(lookup_email)
        results = st.session_state.get("profile_lookup_results", [])
        if lookup_email and not results:
            st.info("No saved profile was found for this email.")
        if results:
            labels = {
                f"{profile['name']} · {profile['email']}": profile["id"]
                for profile in results
            }
            selected_label = st.selectbox("Saved profile", list(labels), key="saved_profile_selector")
            if st.button("Access This Profile", type="primary", key="access_profile_button"):
                profile_id = labels[selected_label]
                saved_profile = get_profile(profile_id)
                if saved_profile and saved_profile.get("analysis"):
                    st.session_state["active_profile_id"] = profile_id
                    st.session_state["career_analysis"] = saved_profile["analysis"]
                    st.session_state["selected_career_family"] = None
                    st.success("Saved profile restored.")
                else:
                    st.error("This profile's saved analysis is unavailable.")
        if st.session_state.get("active_profile_id"):
            if st.button("Logout / Switch Profile", key="logout_profile_button"):
                st.session_state["active_profile_id"] = None
                st.session_state.pop("career_analysis", None)
                st.session_state.pop("profile_lookup_results", None)
                st.session_state["active_page"] = "Overview"
                st.success("Profile session cleared.")

    with manage_tab:
        profile_id = st.session_state.get("active_profile_id")
        if not profile_id:
            st.info("Access or create a profile before managing saved details.")
        else:
            saved_profile = get_profile(profile_id)
            if not saved_profile:
                st.error("The active profile is no longer available.")
            else:
                st.markdown("#### View saved profile")
                left, right = st.columns(2)
                with left:
                    st.write(f"**Name:** {saved_profile['name']}")
                    st.write(f"**Email:** {saved_profile['email']}")
                with right:
                    st.write(f"**Education:** {saved_profile.get('education') or 'Not provided'}")
                    st.write(f"**Career stage:** {saved_profile.get('career_stage') or 'Not provided'}")
                st.write(f"**Career interests:** {saved_profile.get('interests') or 'Not provided'}")
                display_skill_list(saved_profile["analysis"].get("skills", []))

                st.divider()
                st.markdown("#### Edit profile details")
                edit_name = st.text_input("Name", value=saved_profile["name"], key="edit_profile_name")
                edit_email = st.text_input("Email", value=saved_profile["email"], key="edit_profile_email")
                edit_education = st.selectbox(
                    "Education", EDUCATION_OPTIONS,
                    index=EDUCATION_OPTIONS.index(saved_profile["education"])
                    if saved_profile["education"] in EDUCATION_OPTIONS else EDUCATION_OPTIONS.index("Other"),
                    key="edit_profile_education",
                )
                edit_interests = st.text_input(
                    "Career interests", value=saved_profile.get("interests", ""),
                    key="edit_profile_interests",
                )
                edit_stage = st.selectbox(
                    "Career stage", CAREER_STAGES,
                    index=CAREER_STAGES.index(saved_profile["career_stage"])
                    if saved_profile["career_stage"] in CAREER_STAGES else 0,
                    key="edit_profile_stage",
                )
                if st.button("Save Profile Details", key="save_profile_details"):
                    try:
                        updated = update_profile_details(
                            profile_id, edit_name, edit_email,
                            edit_education, edit_interests, edit_stage,
                        )
                        st.session_state["career_analysis"]["name"] = edit_name
                        st.session_state["career_analysis"]["education"] = edit_education
                        st.session_state["career_analysis"]["interests"] = edit_interests
                        st.session_state["career_analysis"]["student_stage"] = edit_stage
                        update_profile_analysis(
                            profile_id, updated["profile_source"],
                            updated["candidate_profile"], st.session_state["career_analysis"],
                            None, "", updated["resume_metadata"],
                        )
                        st.success("Profile details updated.")
                    except ValueError as error:
                        st.error(str(error))

                st.divider()
                st.markdown("#### Update resume")
                st.caption("A new resume replaces the saved resume-derived skills and refreshes dependent analysis.")
                updated_resume = st.file_uploader(
                    "Choose an updated resume", type=["pdf", "docx"],
                    key="update_profile_resume",
                )
                if st.button("Reprocess Updated Resume", type="primary", key="reprocess_profile_resume"):
                    if updated_resume is None:
                        st.error("Choose a PDF or DOCX resume to update.")
                    else:
                        try:
                            new_analysis = generate_profile_analysis(
                                edit_name, edit_education, edit_interests,
                                "Resume PDF/DOCX", "", updated_resume.getvalue(),
                                edit_stage, resume_filename=updated_resume.name,
                            )
                            candidate_profile = new_analysis["candidate_profile"]
                            update_profile_analysis(
                                profile_id, "Resume PDF/DOCX", candidate_profile,
                                new_analysis, updated_resume.getvalue(),
                                updated_resume.name,
                                {"filename": updated_resume.name},
                            )
                            st.session_state["career_analysis"] = new_analysis
                            st.session_state["selected_career_family"] = None
                            st.success("Resume processed and saved; career analysis refreshed.")
                        except ValueError as error:
                            st.error(str(error))

                st.divider()
                st.markdown("#### Delete profile")
                confirm_delete = st.checkbox("I understand this permanently deletes the profile and saved resume.", key="confirm_delete_profile")
                if st.button("Delete This Profile", type="secondary", key="delete_profile_button"):
                    if not confirm_delete:
                        st.error("Confirm deletion before continuing.")
                    else:
                        delete_profile(profile_id)
                        st.session_state["active_profile_id"] = None
                        st.session_state.pop("career_analysis", None)
                        st.success("Profile deleted.")

    analysis = st.session_state.get("career_analysis")
    if analysis:
        render_analysis_preview(analysis)


def explanation_records(analysis) -> list:
    explanations = analysis.get("explanations", [])
    if isinstance(explanations, pd.DataFrame):
        return explanations.to_dict(orient="records")
    return explanations if isinstance(explanations, list) else []


def family_names(families_df: pd.DataFrame) -> list:
    if "Role Family" not in families_df.columns:
        return []
    return families_df["Role Family"].tolist()


def selected_family(families_df: pd.DataFrame, key: str):
    names = family_names(families_df)
    if not names:
        return None
    return st.selectbox("Career family", names, key=key)


def family_explanation(analysis, name):
    return next(
        (
            item
            for item in explanation_records(analysis)
            if get_field(item, "Role Family") == name
        ),
        {},
    )


def render_analysis_preview(analysis) -> None:
    st.divider()
    st.markdown("## Your analysis results")
    st.caption(
        "A summary of the profile data and recommendations generated from this analysis."
    )

    st.markdown("### Candidate profile")
    profile_left, profile_right = st.columns(2)
    with profile_left:
        st.write(f"**Candidate:** {analysis.get('name') or 'Not provided'}")
        st.write(f"**Education:** {analysis.get('education') or 'Not provided'}")
    with profile_right:
        st.write(f"**Career stage:** {analysis.get('student_stage') or 'Not provided'}")
        st.write(f"**Career interests:** {analysis.get('interests') or 'Not provided'}")

    st.markdown("### Identified canonical skills")
    display_skill_list(analysis.get("skills", []))

    candidate_profile = analysis.get("candidate_profile")
    if candidate_profile:
        skills_by_section = {}
        explicitly_listed = set()
        referenced_elsewhere = set()
        for skill_record in candidate_profile.get("skills", []):
            canonical_skill = skill_record.get("canonical_skill")
            for evidence in skill_record.get("evidence", []):
                section = str(evidence.get("section", "other")).strip().lower()
                skills_by_section.setdefault(section, set()).add(canonical_skill)
                if section == "skills":
                    explicitly_listed.add(canonical_skill)
                else:
                    referenced_elsewhere.add(canonical_skill)

        st.markdown("#### Resume extraction")
        if explicitly_listed:
            st.write("**Listed in the resume skills section**")
            display_skill_list(sorted(explicitly_listed))
        if referenced_elsewhere:
            st.write("**Also supported by mentions elsewhere in the resume**")
            display_skill_list(sorted(referenced_elsewhere))

        extracted_sections = {
            section: sorted(skills)
            for section, skills in skills_by_section.items()
            if section not in {"skills", "other"} and skills
        }
        if extracted_sections:
            with st.expander("Resume sections containing skill evidence"):
                for section, section_skills in sorted(extracted_sections.items()):
                    st.markdown(f"**{section.title()}**")
                    display_skill_list(section_skills)
        if not explicitly_listed and not referenced_elsewhere:
            st.caption("No section-level skill evidence was retained for this profile.")
    else:
        st.caption("Skills above were entered manually.")

    families_df = as_dataframe(analysis.get("families"))
    if families_df.empty:
        st.info("No career matches were generated for this profile.")
        return

    families_df = families_df.sort_values(
        "Family Score", ascending=False
    ).reset_index(drop=True)
    st.markdown("### Top career matches")
    for _, family in families_df.head(3).iterrows():
        family_name = family.get("Role Family", "Not available")
        explanation = family_explanation(analysis, family_name)
        roles = family.get("Roles", [])
        with st.container(border=True):
            left, right = st.columns([4, 1])
            with left:
                st.markdown(f"#### {family_name}")
                st.write(f"Best matching role: **{family.get('Best Role', 'Not available')}**")
            with right:
                st.metric(
                    "Family score",
                    f"{float(family.get('Family Score', 0)):.1f}%",
                )
            for role in roles[:3]:
                suitability = role.get("Career Suitability")
                if suitability is None:
                    st.write(f"**{role.get('Career', 'Role')}**")
                else:
                    st.write(
                        f"**{role.get('Career', 'Role')}** · "
                        f"{float(suitability):.1f}% career suitability"
                    )
            matching_skills = get_field(explanation, "Why It Fits", [])
            if matching_skills:
                st.caption("Matching skills supporting this recommendation")
                display_skill_list(matching_skills)

    top_family_name = families_df.iloc[0].get("Role Family", "")
    top_explanation = family_explanation(analysis, top_family_name)
    top_roles = families_df.iloc[0].get("Roles", [])
    top_role = top_roles[0] if top_roles else {}
    owned_skills = top_role.get("Matched Skills", analysis.get("skills", []))
    missing_skills = top_role.get("Missing Skills", [])
    prioritized_skills = get_field(top_explanation, "Skills To Develop", [])

    st.markdown("### Skill gap preview")
    have_column, develop_column = st.columns(2)
    with have_column:
        st.markdown("**Skills already matched to the top role**")
        display_skill_list(owned_skills)
    with develop_column:
        st.markdown("**Important missing skills**")
        display_skill_list(prioritized_skills or missing_skills)
    if prioritized_skills:
        st.caption(
            "Focus next on the prioritized targets above; they are derived from "
            "the recommended roles' skill gaps."
        )

    navigation_actions = [
        ("View All Career Matches", "Career Matches"),
        ("Explore Skill Gap Analysis", "Skill Gap Analysis"),
        ("View Career Insights", "Career Insights"),
    ]
    for column, (label, page) in zip(st.columns(3), navigation_actions):
        with column:
            st.button(
                label,
                width="stretch",
                on_click=navigate_to,
                args=(page,),
                key=f"preview_{page}_navigation",
            )


def render_overview(analysis, families_df: pd.DataFrame) -> None:
    name = analysis.get("name", "").strip()
    greeting = f"Welcome back, {name}." if name else "Your career direction, at a glance."
    top_family = families_df.iloc[0]
    top_name = top_family.get("Role Family", "Not available")
    top_score = float(top_family.get("Family Score", 0))
    top_explanation = family_explanation(analysis, top_name)
    learning_targets = get_field(top_explanation, "Skills To Develop", [])

    render_hero(
        greeting,
        f"Your strongest current match is {top_name}. Explore the evidence "
        "behind your recommendations and choose a practical next step.",
        "YOUR CAREER OVERVIEW",
    )
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Top career family", top_name)
    metric2.metric("Skill alignment", f"{top_score:.1f}%")
    metric3.metric("Skills in your profile", len(analysis["skills"]))

    left, right = st.columns([1.2, 0.8])
    with left:
        st.markdown("### Leading career families")
        render_family_chart(
            families_df,
            chart_key="overview_family_chart",
            limit=6,
            selectable=False,
        )
    with right:
        st.markdown("### Your profile skills")
        display_skill_list(analysis["skills"])
        st.markdown("### Development overview")
        st.write(f"**Prioritized learning targets:** {len(learning_targets)}")
        display_skill_list(learning_targets[:5])

    st.markdown("### Recommended roles")
    display_role_table(top_family.get("Roles", []))

    st.markdown("### Your next steps")
    shortcut_columns = st.columns(4)
    for column, (label, page) in zip(
        shortcut_columns,
        [
            ("Explore matches", "Career Matches"),
            ("Review skill gaps", "Skill Gap Analysis"),
            ("View learning path", "Learning Roadmap"),
            ("See career insights", "Career Insights"),
        ],
    ):
        with column:
            st.button(
                label,
                width="stretch",
                on_click=navigate_to,
                args=(page,),
                key=f"overview_{page}",
            )


def render_career_matches(families_df: pd.DataFrame) -> None:
    st.markdown("### Ranked career families")
    render_family_chart(
        families_df,
        chart_key="career_family_chart",
        limit=12,
        selectable=True,
    )

    if "selected_career_family" not in st.session_state:
        st.session_state["selected_career_family"] = None
    if "show_all_career_families" not in st.session_state:
        st.session_state["show_all_career_families"] = False

    action_left, action_right = st.columns([1, 1])
    with action_left:
        st.button(
            "Show All Career Families",
            width="stretch",
            type="secondary",
            key="show_all_career_families_button",
            on_click=lambda: (
                st.session_state.update(
                    selected_career_family=None,
                    show_all_career_families=True,
                )
            ),
        )
    with action_right:
        st.button(
            "Reset Chart Selection",
            width="stretch",
            type="secondary",
            key="reset_career_family_selection",
            on_click=lambda: (
                st.session_state.update(
                    selected_career_family=None,
                    show_all_career_families=False,
                )
            ),
        )

    selected = st.session_state.get("selected_career_family")
    show_all = st.session_state.get("show_all_career_families", False)

    if not selected and not show_all:
        st.markdown(
            '<div class="acm-selection-empty">Select a career family from the chart '
            "to explore suitable roles.</div>",
            unsafe_allow_html=True,
        )
        return

    st.markdown("### Suitable roles")
    if show_all:
        family_rows = families_df.iterrows()
    else:
        family_rows = (
            row
            for _, row in families_df.iterrows()
            if row["Role Family"] == selected
        )

    if not show_all and selected:
        st.markdown(f"#### Selected family · {selected}")

    for index, family_tuple in enumerate(family_rows, start=1):
        if show_all:
            _, family = family_tuple
        else:
            family = family_tuple
        with st.container(border=True):
            left, right = st.columns([4, 1])
            with left:
                st.markdown(f"#### {index}. {family['Role Family']}")
                st.write(f"Best matching role: **{family.get('Best Role', 'Not available')}**")
            with right:
                st.metric("Family score", f"{float(family.get('Family Score', 0)):.1f}%")
            display_role_table(family.get("Roles", []))


def render_skill_gaps(analysis, families_df: pd.DataFrame) -> None:
    st.markdown("### Your current skills")
    st.write(f"{len(analysis['skills'])} canonical skills identified in your profile.")
    display_skill_list(analysis["skills"])

    family_name = selected_family(families_df, "gap_family_selector")
    if not family_name:
        return
    family = families_df[families_df["Role Family"] == family_name].iloc[0]
    explanation = family_explanation(analysis, family_name)
    st.markdown(f"### Skill comparison · {family_name}")
    st.write(
        f"**Suggested role:** {get_field(explanation, 'Best Role', family.get('Best Role', 'Not available'))}"
    )
    alignment = get_field(explanation, "Skill Alignment")
    if alignment is not None:
        st.metric("Family skill alignment", f"{float(alignment):.1f}%")

    role_records = family.get("Roles", [])
    if not role_records:
        st.info("No role-level skill comparisons are available.")
    else:
        role_labels = [
            role.get("Career", "Role")
            for role in role_records
        ]
        selected_role_label = st.selectbox(
            "Compare skills for a role",
            role_labels,
            key="gap_role_selector",
        )
        selected_role = next(
            role for role in role_records
            if role.get("Career", "Role") == selected_role_label
        )
        matched_column, missing_column = st.columns(2)
        with matched_column:
            st.markdown("#### Skills you have")
            display_skill_list(selected_role.get("Matched Skills", []))
        with missing_column:
            st.markdown("#### Skills to develop")
            display_skill_list(selected_role.get("Missing Skills", []))

        st.markdown("#### Role comparison")
        display_role_table(role_records)

    matched_skills = get_field(explanation, "Why It Fits", [])
    development_skills = get_field(explanation, "Skills To Develop", [])
    with st.expander("How this path aligns with your profile", expanded=True):
        if matched_skills:
            st.write(
                "This path is supported by skills already present in your profile:"
            )
            display_skill_list(matched_skills)
        else:
            st.write("No directly matching skills were found in this path's role profiles.")
        st.write("Prioritized development targets across the recommended roles:")
        display_skill_list(development_skills)


def render_learning_roadmap(analysis, families_df: pd.DataFrame) -> None:
    family_name = selected_family(families_df, "roadmap_family_selector")
    if not family_name:
        return
    explanation = family_explanation(analysis, family_name)
    targets = get_field(explanation, "Skills To Develop", [])
    roles = families_df.loc[
        families_df["Role Family"] == family_name, "Roles"
    ].iloc[0]

    st.markdown(f"### Development path · {family_name}")
    st.caption(
        "Focus areas follow the existing recommendation engine's role relevance "
        "and skill-gap prioritization. The sequence is not a time estimate."
    )
    metrics1, metrics2 = st.columns(2)
    metrics1.metric("Prioritized focus areas", len(targets))
    metrics2.metric("Recommended roles considered", len(roles))
    if st.button("Refresh Recommendations", key="refresh_learning_resources"):
        st.cache_data.clear()
        st.rerun()

    if not targets:
        st.info("No missing skill targets were identified for this career family.")
        return

    for index, target in enumerate(targets, start=1):
        with st.container(border=True):
            st.markdown(f"#### Focus {index} · {target}")
            target_key = str(target).strip().lower()
            source_roles = [
                role.get("Career")
                for role in roles
                if any(
                    target_key in str(skill).lower()
                    or str(skill).lower() in target_key
                    for skill in role.get("Missing Skills", [])
                )
            ]
            category = classify_skill(target)
            if category != "Other / Review":
                st.caption(f"Skill area: {category}")
            if source_roles:
                st.write("Relevant recommended roles: " + ", ".join(source_roles))

            st.markdown("#### Recommended Learning Resources")
            proficiency = None
            candidate_profile = analysis.get("candidate_profile") or {}
            for skill_record in candidate_profile.get("skills", []):
                if str(skill_record.get("canonical_skill", "")).lower() == str(target).lower():
                    proficiency = skill_record.get("proficiency")

            with st.spinner("Finding and evaluating learning resources..."):
                resource_result = get_learning_resources({
                    "focus_area": target,
                    "career_family": family_name,
                    "skill_category": category,
                    "existing_skills": analysis.get("skills", []),
                    "recommended_roles": source_roles or [
                        role.get("Career") for role in roles
                        if role.get("Career")
                    ],
                    "student_proficiency": proficiency,
                })

            if resource_result["status"] != "ok":
                st.info(resource_result["message"])
            else:
                for resource_index, resource in enumerate(resource_result["resources"], start=1):
                    details = []
                    if resource.get("difficulty"):
                        details.append(f"Difficulty: {resource['difficulty']}")
                    if resource.get("free_paid"):
                        details.append(str(resource["free_paid"]).title())
                    if resource.get("resource_type"):
                        details.append(str(resource["resource_type"]).title())

                    with st.expander(
                        f"{resource_index}. {resource['title']} · {resource['platform']}",
                        expanded=(resource_index == 1),
                    ):
                        if resource.get("description"):
                            st.write(resource["description"])
                        if resource.get("why_relevant"):
                            st.markdown(f"**Why this is relevant:** {resource['why_relevant']}")
                        if details:
                            st.caption(" · ".join(details))
                        st.progress(
                            int(resource["relevance"]) / 100,
                            text=f"Relevance: {int(resource['relevance'])}%"
                        )
                        st.link_button(
                            "Explore Course / Start Learning",
                            resource["url"],
                            width="stretch",
                        )


def render_career_insights(analysis, families_df: pd.DataFrame) -> None:
    top = families_df.iloc[0]
    top_score = float(top.get("Family Score", 0))
    next_score = (
        float(families_df.iloc[1].get("Family Score", 0))
        if len(families_df) > 1
        else None
    )
    top_name = top.get("Role Family", "Not available")
    top_explanation = family_explanation(analysis, top_name)
    leading_skills = get_field(top_explanation, "Why It Fits", [])
    development_targets = get_field(top_explanation, "Skills To Develop", [])

    st.markdown("### Recommendation signals")
    first, second, third = st.columns(3)
    first.metric("Leading family", top_name)
    second.metric("Top alignment", f"{top_score:.1f}%")
    second_place = f"{next_score:.1f}%" if next_score is not None else "—"
    third.metric("Next family alignment", second_place)

    if next_score is not None:
        st.info(
            f"{top_name} leads the next ranked family by "
            f"{top_score - next_score:.1f} alignment points in this analysis."
        )

    left, right = st.columns(2)
    with left:
        st.markdown("### Skills supporting your top match")
        display_skill_list(leading_skills)
    with right:
        st.markdown("### Highest-priority development targets")
        display_skill_list(development_targets)

    skill_categories = {}
    for skill in analysis["skills"]:
        category = classify_skill(skill)
        skill_categories[category] = skill_categories.get(category, 0) + 1
    if skill_categories:
        st.markdown("### Skill profile by existing category")
        category_df = pd.DataFrame(
            sorted(skill_categories.items(), key=lambda item: item[1], reverse=True),
            columns=["Skill category", "Skills"],
        ).set_index("Skill category")
        st.bar_chart(category_df, horizontal=True)

    st.markdown("### Career family signal")
    render_family_chart(
        families_df,
        chart_key="insights_family_chart",
        limit=10,
        selectable=False,
    )


def render_page(active_page: str, analysis) -> None:
    if active_page == "My Profile":
        render_profile(analysis)
        return

    if not analysis:
        if active_page == "Overview":
            render_onboarding()
        else:
            st.info(
                "Complete your profile to unlock personalized "
                "recommendations and analysis."
            )
            st.button(
                "Go to My Profile",
                type="primary",
                on_click=navigate_to,
                args=("My Profile",),
                key=f"{active_page}_profile_cta",
            )
        return

    families_df = as_dataframe(analysis.get("families"))
    if families_df.empty:
        st.warning(
            "No career recommendations were generated for this profile. "
            "Review your skills or career stage and analyze again."
        )
        return

    if "Family Score" in families_df.columns:
        families_df = families_df.sort_values(
            "Family Score", ascending=False
        ).reset_index(drop=True)

    renderers = {
        "Overview": lambda: render_overview(analysis, families_df),
        "Career Matches": lambda: render_career_matches(families_df),
        "Skill Gap Analysis": lambda: render_skill_gaps(analysis, families_df),
        "Learning Roadmap": lambda: render_learning_roadmap(analysis, families_df),
        "Career Insights": lambda: render_career_insights(analysis, families_df),
    }
    renderer = renderers.get(active_page)
    if renderer:
        renderer()


initialize_profile_state()
apply_theme()
active_page = render_sidebar(on_navigation_change=save_profile_draft)
render_page_header(active_page, PAGE_DESCRIPTIONS[active_page])
render_page(active_page, st.session_state.get("career_analysis"))
st.session_state["last_rendered_page"] = active_page

st.divider()
st.caption(
    "AI Career Mentor · Career recommendations are based on your submitted "
    "skills, career stage, and role-skill data. Use these results as guidance, "
    "not as a guarantee of career outcomes."
)
