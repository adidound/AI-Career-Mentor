from __future__ import annotations

import streamlit as st
from services.profile_store import get_profile


WORKSPACE_PAGES = [
    ("Overview", "Overview"),
    ("My Profile", "My Profile"),
    ("Career Matches", "Career Matches"),
    ("Skill Gap Analysis", "Skill Gap Analysis"),
    ("Learning Roadmap", "Learning Roadmap"),
    ("Career Insights", "Career Insights"),
]

PAGE_ICONS = {
    "Overview": "⌂",
    "My Profile": "◇",
    "Career Matches": "▦",
    "Skill Gap Analysis": "◫",
    "Learning Roadmap": "↗",
    "Career Insights": "◎",
}


def render_sidebar(on_navigation_change=None, on_logout=None) -> str:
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

        for index, page_name in enumerate(page_names):
            is_active = st.session_state["active_page"] == page_name

            def navigate(page=page_name):
                st.session_state["active_page"] = page
                if on_navigation_change:
                    on_navigation_change()

            st.button(
                f"{PAGE_ICONS[page_name]}    {page_name}",
                key=f"sidebar_nav_{index}",
                width="stretch",
                type="primary" if is_active else "secondary",
                on_click=navigate,
            )

        st.divider()
        st.caption("ACCOUNT")
        st.write(st.session_state.get("authenticated_user_email", ""))
        profile_id = st.session_state.get("active_profile_id")
        if profile_id:
            profile = get_profile(
                profile_id,
                st.session_state["authenticated_user_id"],
            )
            if profile:
                st.divider()
                st.caption("ACTIVE PROFILE")
                st.write(profile["name"])
        st.button(
            "Logout",
            key="account_logout",
            width="stretch",
            on_click=on_logout,
        )

    return st.session_state["active_page"]
