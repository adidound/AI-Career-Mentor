from __future__ import annotations

import streamlit as st


def render_page_header(title: str, description: str) -> None:
    st.markdown(
        f"""
        <header class="acm-page-header">
            <h1>{title}</h1>
            <p>{description}</p>
        </header>
        """,
        unsafe_allow_html=True,
    )


def render_status_card(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="acm-card">
            <div class="acm-card-label">{label}</div>
            <div class="acm-card-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
