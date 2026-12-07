from __future__ import annotations

import streamlit as st


WORKSPACE_PAGES = [
    ("Overview", "Overview"),
    ("My Profile", "My Profile"),
    ("Career Matches", "Career Matches"),
    ("Skill Gap Analysis", "Skill Gap Analysis"),
    ("Learning Roadmap", "Learning Roadmap"),
    ("Career Insights", "Career Insights"),
]

PAGE_ICONS = {
    "Overview": "🏠",
    "My Profile": "👤",
    "Career Matches": "🎯",
    "Skill Gap Analysis": "🧩",
    "Learning Roadmap": "🗺️",
    "Career Insights": "📊",
}


def render_sidebar(on_navigation_change=None) -> str:
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Overview"

    with st.sidebar:
        st.markdown(
            """
            <div class="acm-brand">
                <div class="acm-brand-mark">AI</div>
                <div>
                <div class="acm-brand-name">
                    AI Career Mentor
                </div>
                <div class="acm-brand-caption">
                    Career intelligence workspace
                </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("WORKSPACE")

        page_names = [label for label, _ in WORKSPACE_PAGES]
        if st.session_state["active_page"] not in page_names:
            st.session_state["active_page"] = "Overview"

        st.radio(
            "Navigation",
            page_names,
            format_func=lambda name: f'{PAGE_ICONS[name]}    {name}',
            label_visibility="collapsed",
            key="active_page",
            on_change=on_navigation_change,
        )

        st.divider()
        st.caption("PREFERENCES")
        st.selectbox(
            "Theme",
            options=["Light", "Dark"],
            key="theme",
        )

    return st.session_state["active_page"]
