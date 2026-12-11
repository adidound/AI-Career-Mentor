from __future__ import annotations

import html
from pathlib import Path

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
    get_profile_for_user,
    get_user_by_id,
    save_user_profile,
)
from services.auth import authenticate_user, register_user
from services.learning_recommender import get_learning_resources
from ui.charts import apply_dark_chart_theme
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
AUTH_PASSWORD_KEYS = (
    "auth_login_password",
    "auth_register_password",
    "auth_register_confirm_password",
)


def _clear_auth_passwords() -> None:
    for key in AUTH_PASSWORD_KEYS:
        st.session_state.pop(key, None)


def _clear_auth_identity_inputs() -> None:
    for key in (
        "auth_login_email",
        "auth_register_email",
        "auth_register_name",
    ):
        st.session_state.pop(key, None)


def _clear_user_state() -> None:
    user_state_keys = {
        "active_page",
        "last_rendered_page",
        "active_profile_id",
        "career_analysis",
        "selected_career_family",
        "show_all_career_families",
        "show_all_career_families_button",
        "reset_career_family_selection",
        "gap_role_selector",
        "refresh_learning_resources",
    }
    user_state_prefixes = (
        "profile_",
        "career_",
        "overview_",
        "insights_",
        "sidebar_nav_",
    )
    for key in list(st.session_state.keys()):
        if key in user_state_keys or key.startswith(user_state_prefixes):
            st.session_state.pop(key, None)


def _register_callback() -> None:
    name = st.session_state.get("auth_register_name", "")
    email = st.session_state.get("auth_register_email", "")
    password = st.session_state.get("auth_register_password", "")
    confirmation = st.session_state.get(
        "auth_register_confirm_password",
        "",
    )
    try:
        if password != confirmation:
            raise ValueError("Your passwords do not match.")
        user = register_user(name, email, password)
    except ValueError as error:
        st.session_state["auth_feedback"] = ("error", str(error))
    else:
        _clear_user_state()
        _clear_auth_identity_inputs()
        st.session_state["authenticated_user_id"] = user["id"]
        st.session_state["authenticated_user_email"] = user["email"]
        st.session_state["active_page"] = "My Profile"
        st.session_state["auth_feedback"] = (
            "success",
            "Account created. Create your career profile to get started.",
        )
    finally:
        _clear_auth_passwords()


def _login_callback() -> None:
    email = st.session_state.get("auth_login_email", "")
    password = st.session_state.get("auth_login_password", "")
    try:
        user = authenticate_user(email, password)
    finally:
        _clear_auth_passwords()

    if user is None:
        st.session_state["auth_feedback"] = (
            "error",
            "Invalid email or password.",
        )
        return

    _clear_user_state()
    _clear_auth_identity_inputs()
    st.session_state["authenticated_user_id"] = user["id"]
    st.session_state["authenticated_user_email"] = user["email"]
    st.session_state["active_page"] = "My Profile"
    st.session_state["auth_feedback"] = ("success", "Welcome back.")


def _switch_auth_mode(mode: str) -> None:
    _clear_auth_passwords()
    st.session_state["auth_mode"] = mode


def logout_user() -> None:
    _clear_user_state()
    _clear_auth_passwords()
    _clear_auth_identity_inputs()
    st.session_state.pop("authenticated_user_id", None)
    st.session_state.pop("authenticated_user_email", None)
    st.session_state["auth_mode"] = "Login"
    st.session_state["auth_feedback"] = ("success", "You have been logged out.")


def _remember_profile_manual_skills() -> None:
    st.session_state["profile_manual_skills_draft"] = st.session_state.get(
        "profile_editor_manual_skills",
        "",
    )


def render_authentication() -> None:
    mode = st.session_state.get("auth_mode", "Login")
    st.markdown(
        """
        <section class="acm-auth-hero">
            <div class="acm-hero-kicker">AI CAREER MENTOR</div>
            <h1>Your career direction, grounded in your strengths.</h1>
            <p>Sign in or create an account to build your private career workspace.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    left, center, right = st.columns([1, 1.6, 1])
    with center:
        if mode == "Register":
            st.markdown("### Create your account")
            with st.form("register_account_form"):
                st.text_input("Full name", key="auth_register_name")
                st.text_input("Email address", key="auth_register_email")
                st.text_input(
                    "Password",
                    type="password",
                    key="auth_register_password",
                    help="Use at least 6 characters with a letter and a number.",
                )
                st.text_input(
                    "Confirm password",
                    type="password",
                    key="auth_register_confirm_password",
                )
                st.form_submit_button(
                    "Create Account",
                    type="primary",
                    width="stretch",
                    on_click=_register_callback,
                )
            st.button(
                "Switch to Login",
                width="stretch",
                on_click=_switch_auth_mode,
                args=("Login",),
                key="switch_to_login",
            )
        else:
            st.markdown("### Welcome back")
            with st.form("login_account_form"):
                st.text_input("Email address", key="auth_login_email")
                st.text_input(
                    "Password",
                    type="password",
                    key="auth_login_password",
                )
                st.form_submit_button(
                    "Login",
                    type="primary",
                    width="stretch",
                    on_click=_login_callback,
                )
            st.button(
                "Switch to Register",
                width="stretch",
                on_click=_switch_auth_mode,
                args=("Register",),
                key="switch_to_register",
            )

        feedback = st.session_state.pop("auth_feedback", None)
        if feedback:
            level, message = feedback
            if level == "success":
                st.success(message)
            else:
                st.error(message)


def initialize_profile_state(user_id: str) -> None:
    initialize_profile_database()
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Overview"
    if "last_rendered_page" not in st.session_state:
        st.session_state["last_rendered_page"] = "Overview"
    saved_profile = get_profile_for_user(user_id)
    if saved_profile:
        st.session_state["active_profile_id"] = saved_profile["id"]
        analysis = saved_profile.get("analysis")
        if analysis:
            st.session_state["career_analysis"] = analysis
    else:
        st.session_state["active_profile_id"] = None
        st.session_state.pop("career_analysis", None)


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


def profile_skill_sources(profile: dict | None) -> tuple[list[str], list[str], dict]:
    if not profile:
        return [], [], {
            "canonical_skills": [],
            "extracted_skills": [],
            "skills": [],
        }

    candidate_profile = dict(profile.get("candidate_profile") or {})
    analysis = profile.get("analysis") or {}
    has_resume = bool(profile.get("resume_information")) or (
        profile.get("profile_source") == "Resume PDF/DOCX"
    )
    if "manual_skills" in candidate_profile:
        manual_skills = normalize_skills(candidate_profile["manual_skills"])
    elif has_resume:
        manual_skills = []
    else:
        manual_skills = normalize_skills(analysis.get("skills", []))

    if "resume_skills" in candidate_profile:
        resume_skills = normalize_skills(candidate_profile["resume_skills"])
    elif has_resume:
        resume_skills = normalize_skills(
            candidate_profile.get("canonical_skills", analysis.get("skills", []))
        )
    else:
        resume_skills = []

    return manual_skills, resume_skills, candidate_profile


def build_saved_profile_analysis(
    name: str,
    education: str,
    interests: str,
    career_stage: str,
    manual_skills: list[str],
    resume_skills: list[str],
    candidate_profile: dict,
) -> tuple[dict, dict]:
    canonical_skills = normalize_skills(manual_skills + resume_skills)
    if not canonical_skills:
        raise ValueError(
            "Add at least one skill or process a resume before saving your profile."
        )

    has_resume = bool(resume_skills) or bool(candidate_profile.get("skills"))
    candidate = dict(candidate_profile)
    candidate.update(
        {
            "name": name,
            "education": education,
            "interests": interests,
            "manual_skills": manual_skills,
            "resume_skills": resume_skills,
        }
    )
    if has_resume:
        candidate["canonical_skills"] = resume_skills
    else:
        candidate["canonical_skills"] = manual_skills
        candidate["extracted_skills"] = []
        candidate["skills"] = []

    family_results = recommend_career_families(
        student_skills=canonical_skills,
        student_stage=career_stage,
        top_families=20,
        roles_per_family=5,
    )
    profile_source = "Resume PDF/DOCX" if has_resume else "Manual entry"
    analysis = {
        "name": name,
        "education": education,
        "interests": interests,
        "skills": canonical_skills,
        "profile_source": profile_source,
        "candidate_profile": candidate if has_resume else None,
        "student_stage": career_stage,
        "families": family_results,
        "explanations": explain_recommendations(family_results),
    }
    return analysis, candidate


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
    palette = [
        "#4F46E5",
        "#7C3AED",
        "#22D3EE",
        "#2DD4BF",
        "#34D399",
        "#FBBF24",
        "#FB7185",
    ]
    colors = [palette[index % len(palette)] for index in range(len(chart_df))]

    colors = list(reversed(colors))
    names = list(reversed(names))
    scores = list(reversed(scores))
    selected = st.session_state.get("selected_career_family")
    if selected in names:
        selected_index = names.index(selected)
        colors[selected_index] = "#4F46E5"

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
    fig.update_layout(
        bargap=0.34,
        showlegend=False,
    )
    fig.update_xaxes(
        title_text="Family suitability score",
        range=[0, 100],
        ticksuffix="%",
        zeroline=False,
    )
    fig.update_yaxes(title=None, autorange="reversed", tickfont={"size": 12})
    apply_dark_chart_theme(
        fig,
        height=max(330, 38 * len(names) + 90),
        margin={"l": 180, "r": 24, "t": 24, "b": 45},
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


def render_skill_category_chart(skill_categories: dict[str, int]) -> None:
    categories = sorted(
        skill_categories.items(),
        key=lambda item: item[1],
        reverse=True,
    )
    names = [name for name, _ in categories]
    counts = [count for _, count in categories]
    figure = go.Figure(
        go.Bar(
            x=counts,
            y=names,
            orientation="h",
            marker={"color": "#22D3EE"},
            hovertemplate="%{y}: %{x} skills<extra></extra>",
        )
    )
    figure.update_layout(bargap=0.35, showlegend=False)
    figure.update_xaxes(title_text="Number of skills", rangemode="tozero")
    figure.update_yaxes(title=None, autorange="reversed")
    apply_dark_chart_theme(
        figure,
        height=max(300, 38 * len(names) + 90),
        margin={"l": 160, "r": 24, "t": 24, "b": 45},
    )
    st.plotly_chart(
        figure,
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


def render_profile(analysis, user: dict) -> None:
    user_id = user["id"]
    profile = get_profile_for_user(user_id)
    if profile:
        st.session_state["active_profile_id"] = profile["id"]
        analysis = profile.get("analysis") or analysis
        st.session_state["career_analysis"] = analysis
    else:
        st.session_state["active_profile_id"] = None

    manual_skills, resume_skills, candidate_profile = profile_skill_sources(profile)
    education_value = (
        profile.get("education") if profile else None
    ) or EDUCATION_OPTIONS[1]
    career_stage_value = (
        profile.get("career_stage") if profile else None
    ) or CAREER_STAGES[0]

    st.markdown("## Profile management")
    st.caption(
        "Your profile is automatically saved to your authenticated account. "
        "The registered email is read-only."
    )

    with st.container(border=True):
        st.markdown("### Personal information")
        name = st.text_input(
            "Full name",
            value=profile.get("name", user["name"]) if profile else user["name"],
            key="profile_editor_name",
        )
        email_col, education_col = st.columns(2)
        with email_col:
            st.text_input(
                "Registered email address",
                value=user["email"],
                disabled=True,
                key="profile_editor_email",
            )
        with education_col:
            education = st.selectbox(
                "Education",
                EDUCATION_OPTIONS,
                index=(
                    EDUCATION_OPTIONS.index(education_value)
                    if education_value in EDUCATION_OPTIONS
                    else EDUCATION_OPTIONS.index("Other")
                ),
                key="profile_editor_education",
            )
        stage_col, interests_col = st.columns(2)
        with stage_col:
            career_stage = st.selectbox(
                "Career stage",
                CAREER_STAGES,
                index=(
                    CAREER_STAGES.index(career_stage_value)
                    if career_stage_value in CAREER_STAGES
                    else 0
                ),
                key="profile_editor_career_stage",
            )
        with interests_col:
            interests = st.text_input(
                "Career interests",
                value=profile.get("interests", "") if profile else "",
                key="profile_editor_interests",
            )

    with st.container(border=True):
        st.markdown("### Resume management")
        resume_records = profile.get("resume_information", []) if profile else []
        latest_resume = resume_records[0] if resume_records else None
        if latest_resume:
            st.write(f"**Current resume:** {latest_resume.get('original_filename') or 'Uploaded resume'}")
            st.caption(
                f"Processed {latest_resume.get('processed_at', '')[:19].replace('T', ' ')}"
            )
            st.caption(
                f"{len(resume_skills)} canonical skills extracted from the current profile."
            )
        else:
            st.info("No resume has been uploaded to this profile.")

        st.caption(
            "Uploaded resumes are retained in the profile's resume history; "
            "upload a replacement to refresh extracted skills."
        )

    with st.container(border=True):
        st.markdown("### Skills and expertise")
        if "profile_input_method" not in st.session_state:
            st.session_state["profile_input_method"] = (
                "Upload Resume" if latest_resume else "Manual Entry"
            )
        st.session_state.setdefault(
            "profile_manual_skills_draft",
            ", ".join(manual_skills),
        )
        input_method = st.radio(
            "Profile-building method",
            ["Manual Entry", "Upload Resume"],
            horizontal=True,
            key="profile_input_method",
        )
        uploaded_resume = None
        if input_method == "Manual Entry":
            st.session_state.setdefault(
                "profile_editor_manual_skills",
                st.session_state["profile_manual_skills_draft"],
            )
            st.text_area(
                "Edit your manually added skills (comma separated)",
                key="profile_editor_manual_skills",
                on_change=_remember_profile_manual_skills,
                help="Add, edit, or remove skills by changing this list.",
            )
            manual_skills_text = st.session_state.get(
                "profile_manual_skills_draft",
                "",
            )
        else:
            uploaded_resume = st.file_uploader(
                "Upload or replace resume",
                type=["pdf", "docx"],
                key="profile_resume_upload",
                help="PDF and DOCX resumes use the existing extraction pipeline.",
            )
            if uploaded_resume is not None:
                st.caption(
                    f"Selected: {uploaded_resume.name}. Processing will preserve "
                    "your manually added skills."
                )
            st.markdown("**Resume-extracted canonical skills**")
            if resume_skills:
                display_skill_list(resume_skills)
            else:
                st.caption("No resume-extracted skills are available.")
            manual_skills_text = st.session_state.get(
                "profile_manual_skills_draft",
                ", ".join(manual_skills),
            )

        if st.button(
            "Save Profile Changes",
            type="primary",
            width="stretch",
            key="save_profile_changes",
        ):
            try:
                clean_name = name.strip()
                if not clean_name:
                    raise ValueError("Full name is required.")
                if len(clean_name) > 120:
                    raise ValueError("Full name must be 120 characters or fewer.")
                updated_manual_skills = normalize_skills(
                    skill.strip()
                    for skill in manual_skills_text.split(",")
                    if skill.strip()
                )
                updated_resume_skills = profile_skill_sources(profile)[1]
                updated_analysis, updated_candidate = build_saved_profile_analysis(
                    clean_name,
                    education,
                    interests.strip(),
                    career_stage,
                    updated_manual_skills,
                    updated_resume_skills,
                    candidate_profile,
                )
                updated_profile = save_user_profile(
                    user_id=user_id,
                    name=clean_name,
                    education=education,
                    interests=interests.strip(),
                    career_stage=career_stage,
                    profile_source=updated_analysis["profile_source"],
                    candidate_profile=updated_candidate,
                    analysis=updated_analysis,
                    resume_metadata=(
                        profile.get("resume_metadata", {}) if profile else {}
                    ),
                )
                profile = updated_profile
                candidate_profile = updated_candidate
                resume_skills = updated_resume_skills
                manual_skills = updated_manual_skills
                st.session_state["profile_manual_skills_draft"] = ", ".join(
                    updated_manual_skills
                )
                analysis = updated_analysis
                st.session_state["active_profile_id"] = updated_profile["id"]
                st.session_state["career_analysis"] = updated_analysis
                st.session_state["selected_career_family"] = None
                st.success("Profile changes saved.")
            except ValueError as error:
                st.error(str(error))

        if uploaded_resume is not None and st.button(
            "Process and Save Resume",
            type="secondary",
            width="stretch",
            key="process_profile_resume",
        ):
            filename = uploaded_resume.name
            suffix = Path(filename).suffix.lower()
            if suffix not in {".pdf", ".docx"}:
                st.error("Upload a PDF or DOCX resume.")
            elif not name.strip():
                st.error("Full name is required.")
            else:
                try:
                    with st.spinner("Extracting resume skills and updating your profile..."):
                        extracted_analysis = generate_profile_analysis(
                            name.strip(),
                            education,
                            interests.strip(),
                            "Resume PDF/DOCX",
                            "",
                            uploaded_resume.getvalue(),
                            career_stage,
                            resume_filename=filename,
                        )
                        extracted_candidate = extracted_analysis["candidate_profile"]
                        extracted_resume_skills = normalize_skills(
                            extracted_candidate["canonical_skills"]
                        )
                        retained_manual_skills = normalize_skills(
                            skill.strip()
                            for skill in manual_skills_text.split(",")
                            if skill.strip()
                        )
                        combined_analysis, combined_candidate = (
                            build_saved_profile_analysis(
                                name.strip(),
                                education,
                                interests.strip(),
                                career_stage,
                                retained_manual_skills,
                                extracted_resume_skills,
                                extracted_candidate,
                            )
                        )
                        updated_profile = save_user_profile(
                            user_id=user_id,
                            name=name.strip(),
                            education=education,
                            interests=interests.strip(),
                            career_stage=career_stage,
                            profile_source="Resume PDF/DOCX",
                            candidate_profile=combined_candidate,
                            analysis=combined_analysis,
                            resume_bytes=uploaded_resume.getvalue(),
                            original_filename=filename,
                            resume_metadata={"filename": filename},
                        )
                    profile = updated_profile
                    resume_records = profile.get("resume_information", [])
                    latest_resume = resume_records[0] if resume_records else None
                    candidate_profile = combined_candidate
                    resume_skills = extracted_resume_skills
                    manual_skills = retained_manual_skills
                    st.session_state["profile_manual_skills_draft"] = ", ".join(
                        retained_manual_skills
                    )
                    analysis = combined_analysis
                    st.session_state["active_profile_id"] = updated_profile["id"]
                    st.session_state["career_analysis"] = combined_analysis
                    st.session_state["selected_career_family"] = None
                    st.success("Resume processed and saved to your profile.")
                except ValueError as error:
                    st.error(str(error))

    current_manual_skills = normalize_skills(
        skill.strip()
        for skill in manual_skills_text.split(",")
        if skill.strip()
    )
    current_skills = normalize_skills(current_manual_skills + resume_skills)
    with st.container(border=True):
        st.markdown("### Profile summary")
        summary_left, summary_right = st.columns(2)
        with summary_left:
            st.write(f"**Full name:** {name.strip() or 'Not provided'}")
            st.write(f"**Registered email:** {user['email']}")
            st.write(f"**Education:** {education}")
        with summary_right:
            st.write(f"**Career stage:** {career_stage}")
            st.write(f"**Career interests:** {interests.strip() or 'Not provided'}")
            st.write(
                f"**Resume status:** "
                f"{latest_resume.get('original_filename') if latest_resume else 'No resume uploaded'}"
            )
        st.write(f"**Current skills ({len(current_skills)}):**")
        display_skill_list(current_skills)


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
        render_skill_category_chart(skill_categories)

    st.markdown("### Career family signal")
    render_family_chart(
        families_df,
        chart_key="insights_family_chart",
        limit=10,
        selectable=False,
    )


def render_page(active_page: str, analysis, user: dict) -> None:
    if active_page == "My Profile":
        render_profile(analysis, user)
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


apply_theme()
initialize_profile_database()
authenticated_user_id = st.session_state.get("authenticated_user_id")
authenticated_user = (
    get_user_by_id(authenticated_user_id)
    if authenticated_user_id
    else None
)

if authenticated_user is None:
    if authenticated_user_id:
        _clear_user_state()
        st.session_state.pop("authenticated_user_id", None)
        st.session_state.pop("authenticated_user_email", None)
        st.session_state["auth_feedback"] = (
            "error",
            "Your account session ended. Please sign in again.",
        )
    render_authentication()
else:
    st.session_state["authenticated_user_email"] = authenticated_user["email"]
    initialize_profile_state(authenticated_user["id"])
    feedback = st.session_state.pop("auth_feedback", None)
    if feedback:
        level, message = feedback
        if level == "success":
            st.success(message)
        else:
            st.error(message)

    active_page = render_sidebar(on_logout=logout_user)
    render_page_header(active_page, PAGE_DESCRIPTIONS[active_page])
    render_page(
        active_page,
        st.session_state.get("career_analysis"),
        authenticated_user,
    )
    st.session_state["last_rendered_page"] = active_page

    st.divider()
    st.caption(
        "AI Career Mentor · Career recommendations are based on your submitted "
        "skills, career stage, and role-skill data. Use these results as guidance, "
        "not as a guarantee of career outcomes."
    )
