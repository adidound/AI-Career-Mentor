from __future__ import annotations

import streamlit as st


THEMES = {
    "Light": {
        "background": "#F4F6F8",
        "sidebar": "#111D2B",
        "surface": "#FFFFFF",
        "surface_alt": "#F4F6F8",
        "primary": "#193451",
        "secondary": "#64748B",
        "accent": "#377CA5",
        "accent_text": "#FFFFFF",
        "violet": "#377CA5",
        "coral": "#C85B50",
        "success": "#198267",
        "warning": "#A96414",
        "border": "#E2E8F0",
        "sidebar_text": "#F4F5FA",
        "sidebar_muted": "#AEB6CA",
        "color_scheme": "light",
    },
    "Dark": {
        "background": "#172333",
        "sidebar": "#111D2B",
        "surface": "#243448",
        "surface_alt": "#1D2D40",
        "primary": "#F1F5F9",
        "secondary": "#CBD5E1",
        "accent": "#68A9D4",
        "accent_text": "#102033",
        "violet": "#8DBBE0",
        "coral": "#FF9385",
        "success": "#68C8A8",
        "warning": "#E0AA5E",
        "border": "#344256",
        "sidebar_text": "#F4F5FA",
        "sidebar_muted": "#AEB6CA",
        "color_scheme": "dark",
    },
}


def initialize_theme() -> str:
    if "theme" not in st.session_state:
        st.session_state["theme"] = "Light"
    return st.session_state["theme"]


def get_theme() -> dict:
    theme_name = initialize_theme()
    return THEMES[theme_name]


def apply_theme() -> str:
    theme_name = initialize_theme()
    tokens = THEMES[theme_name]

    st.markdown(
        f"""
        <style>
        :root {{
            color-scheme: {tokens["color_scheme"]};
            --acm-background: {tokens["background"]};
            --acm-sidebar: {tokens["sidebar"]};
            --acm-surface: {tokens["surface"]};
            --acm-surface-alt: {tokens["surface_alt"]};
            --acm-primary: {tokens["primary"]};
            --acm-secondary: {tokens["secondary"]};
            --acm-accent: {tokens["accent"]};
            --acm-accent-text: {tokens["accent_text"]};
            --acm-violet: {tokens["violet"]};
            --acm-coral: {tokens["coral"]};
            --acm-success: {tokens["success"]};
            --acm-warning: {tokens["warning"]};
            --acm-border: {tokens["border"]};
        }}

        html, body, [data-testid="stAppViewContainer"] {{
            background: var(--acm-background);
            color: var(--acm-primary);
        }}

        [data-testid="stAppViewContainer"] .main {{
            background: var(--acm-background);
        }}

        [data-testid="stHeader"] {{
            background: var(--acm-background);
        }}

        [data-testid="stSidebar"] {{
            background: {tokens["sidebar"]};
            border-right: 1px solid {tokens["border"]};
        }}

        [data-testid="stSidebar"] > div:first-child {{
            width: 264px;
            padding: 20px 16px 24px 16px;
        }}

        [data-testid="stSidebar"] *,
        [data-testid="stSidebar"] label {{
            color: {tokens["sidebar_text"]};
        }}

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
            color: {tokens["sidebar_muted"]};
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"] {{
            align-items: center;
            display: flex;
            min-height: 46px;
            margin: 3px 0;
            border: 1px solid transparent;
            border-radius: 11px;
            padding: 10px 12px;
            font-weight: 600;
            transition: background 160ms ease, border-color 160ms ease,
                transform 160ms ease;
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{
            display: none;
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {{
            background: rgba(255, 255, 255, 0.08);
            transform: translateX(2px);
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {{
            background: rgba(104, 169, 212, 0.18);
            border-color: rgba(104, 169, 212, 0.38);
        }}

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
            margin-top: 16px;
            letter-spacing: 0.09em;
            font-size: 10px;
            font-weight: 750;
        }}

        [data-testid="stSidebar"] [data-testid="stSelectbox"] {{
            margin-top: 5px;
        }}

        [data-testid="stSidebar"] [data-testid="stSelectbox"] label {{
            color: {tokens["sidebar_muted"]};
            font-size: 12px;
            font-weight: 600;
        }}

        .acm-brand {{
            display: flex;
            align-items: center;
            gap: 11px;
            margin: 4px 4px 24px 4px;
        }}

        .acm-brand-mark {{
            display: grid;
            place-items: center;
            width: 38px;
            height: 38px;
            border-radius: 12px;
            color: #FFFFFF;
            font-size: 13px;
            font-weight: 800;
            background: linear-gradient(140deg, #617BFF, #8B65D8);
        }}

        .acm-brand-name {{
            color: {tokens["sidebar_text"]};
            font-size: 14px;
            font-weight: 750;
            letter-spacing: 0.01em;
        }}

        .acm-brand-caption {{
            color: {tokens["sidebar_muted"]};
            font-size: 11px;
            margin-top: 3px;
        }}

        h1, h2, h3, h4, h5, h6, p, li {{
            color: var(--acm-primary);
        }}

        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stCaptionContainer"] {{
            color: var(--acm-secondary);
        }}

        html, body, [data-testid="stAppViewContainer"] {{
            font-family: Inter, ui-sans-serif, system-ui, -apple-system,
                BlinkMacSystemFont, "Segoe UI", sans-serif;
        }}

        .block-container {{
            max-width: 1280px;
            padding: 2rem 2rem 3rem;
        }}

        [data-testid="stVerticalBlock"] {{
            gap: 0.75rem;
        }}

        [data-testid="stMetric"],
        [data-testid="stExpander"],
        div[data-testid="stDataFrame"],
        div[data-testid="stForm"],
        .acm-card {{
            background: var(--acm-surface);
            border: 1px solid var(--acm-border);
            border-radius: 14px;
            box-shadow: 0 5px 18px rgba(22, 32, 55, 0.045);
        }}

        [data-testid="stMetric"] {{
            padding: 17px 18px;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricDelta"] {{
            color: var(--acm-secondary);
        }}

        [data-testid="stMetricValue"] {{
            color: var(--acm-primary);
        }}

        [data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
        div[data-testid="stTextAreaRootElement"],
        [data-testid="stNumberInput"] [data-testid="stNumberInputRootElement"],
        [data-testid="stDateInput"] [data-testid="stDateInputRootElement"],
        [data-testid="stTimeInput"] [data-testid="stTimeInputRootElement"],
        [data-testid="stSelectbox"] [role="group"],
        [data-testid="stMultiSelect"] [role="group"] {{
            color: var(--acm-primary);
            background: var(--acm-surface);
            border: 1px solid var(--acm-border);
            border-radius: 9px;
        }}

        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input,
        [data-testid="stDateInput"] input,
        [data-testid="stTimeInput"] input,
        [data-testid="stSelectbox"] input[role="combobox"],
        [data-testid="stMultiSelect"] input[role="combobox"] {{
            color: var(--acm-primary);
            background: transparent;
        }}

        [data-testid="stSelectbox"] button[aria-haspopup="listbox"],
        [data-testid="stMultiSelect"] button[aria-haspopup="listbox"] {{
            color: var(--acm-primary);
            background: transparent;
        }}

        [data-testid="stTextInput"] input::placeholder,
        [data-testid="stTextArea"] textarea::placeholder,
        [data-testid="stNumberInput"] input::placeholder {{
            color: var(--acm-secondary);
            opacity: 0.8;
        }}

        [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus,
        [data-testid="stNumberInput"] input:focus,
        [data-testid="stDateInput"] input:focus,
        [data-testid="stTimeInput"] input:focus,
        [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within,
        div[data-testid="stTextAreaRootElement"]:focus-within,
        [data-testid="stSelectbox"] [role="group"]:focus-within,
        [data-testid="stMultiSelect"] [role="group"]:focus-within {{
            border-color: var(--acm-accent);
            box-shadow: 0 0 0 1px var(--acm-accent);
        }}

        [role="listbox"] {{
            color: var(--acm-primary);
            background: var(--acm-surface);
            border: 1px solid var(--acm-border);
        }}

        [role="option"] {{
            color: var(--acm-primary);
            background: var(--acm-surface);
        }}

        [role="option"]:hover,
        [role="option"][aria-selected="true"] {{
            background: var(--acm-surface-alt);
            color: var(--acm-primary);
        }}

        [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"] {{
            color: {tokens["sidebar_text"]};
            background: {tokens["sidebar"]};
            border-color: rgba(255, 255, 255, 0.2);
        }}

        [data-testid="stFileUploader"] section {{
            background: var(--acm-surface-alt);
            border-color: var(--acm-border);
            border-radius: 10px;
        }}

        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploader"] section * {{
            color: var(--acm-primary);
        }}

        [data-testid="stFileUploader"] section {{
            border-style: dashed;
            border-width: 1px;
            padding: 12px;
        }}

        [data-testid="stFileUploader"] button {{
            color: var(--acm-primary);
            background: var(--acm-surface);
            border-color: var(--acm-border);
        }}

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            color: var(--acm-primary);
            background: var(--acm-surface);
            border-color: var(--acm-border);
        }}

        [data-testid="stForm"] {{
            padding: 20px;
        }}

        .stButton button,
        .stDownloadButton button {{
            border-radius: 10px;
            border: 1px solid var(--acm-border);
            font-weight: 600;
            transition: transform 150ms ease, box-shadow 150ms ease;
        }}

        .stButton button:hover,
        .stDownloadButton button:hover {{
            transform: translateY(-1px);
            box-shadow: 0 5px 14px rgba(35, 48, 82, 0.12);
        }}

        .stButton button[kind="primary"],
        .stDownloadButton button[kind="primary"] {{
            background: var(--acm-accent);
            color: var(--acm-accent-text);
            border-color: var(--acm-accent);
        }}

        .stButton button[kind="secondary"],
        .stButton button[kind="tertiary"] {{
            background: var(--acm-surface);
            color: var(--acm-primary);
        }}

        .stButton button:focus-visible,
        .stDownloadButton button:focus-visible {{
            outline: 2px solid var(--acm-accent);
            outline-offset: 2px;
        }}

        .acm-data-table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            overflow: hidden;
            border: 1px solid var(--acm-border);
            border-radius: 12px;
            color: var(--acm-primary);
            background: var(--acm-surface);
            font-size: 0.9rem;
        }}

        .acm-data-table th,
        .acm-data-table td {{
            padding: 11px 13px;
            text-align: left;
            border-bottom: 1px solid var(--acm-border);
        }}

        .acm-data-table th {{
            background: var(--acm-surface-alt);
            color: var(--acm-secondary);
            font-weight: 700;
        }}

        .acm-data-table tbody tr:last-child td {{
            border-bottom: 0;
        }}

        .acm-data-table tbody tr:hover {{
            background: var(--acm-surface-alt);
        }}

        .acm-page-header {{
            margin-bottom: 22px;
        }}

        .acm-page-header h1 {{
            font-size: 30px;
            line-height: 1.2;
            margin: 0 0 7px 0;
        }}

        .acm-page-header p {{
            color: var(--acm-secondary);
            margin: 0;
            font-size: 15px;
        }}

        .acm-hero {{
            background: linear-gradient(
                115deg,
                var(--acm-surface),
                var(--acm-surface-alt)
            );
            border: 1px solid var(--acm-border);
            border-left: 4px solid var(--acm-accent);
            border-radius: 16px;
            padding: 24px 28px;
            margin: 4px 0 22px;
            box-shadow: 0 8px 26px rgba(22, 32, 55, 0.055);
        }}

        .acm-hero-kicker {{
            color: var(--acm-violet);
            font-size: 11px;
            font-weight: 750;
            letter-spacing: 0.1em;
            margin-bottom: 8px;
        }}

        .acm-hero h2 {{
            color: var(--acm-primary);
            font-size: 25px;
            line-height: 1.3;
            margin: 0 0 7px;
        }}

        .acm-hero p {{
            color: var(--acm-secondary);
            font-size: 15px;
            margin: 0;
        }}

        .acm-skill-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 7px;
            margin: 4px 0 12px;
        }}

        .acm-skill-pill {{
            background: var(--acm-surface-alt);
            border: 1px solid var(--acm-border);
            border-radius: 999px;
            color: var(--acm-primary);
            display: inline-block;
            font-size: 13px;
            line-height: 1.4;
            padding: 5px 10px;
        }}

        .acm-card {{
            padding: 18px 20px;
            transition: transform 160ms ease, box-shadow 160ms ease;
        }}

        .acm-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(22, 32, 55, 0.09);
        }}

        .acm-card-label {{
            color: var(--acm-secondary);
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }}

        .acm-card-value {{
            color: var(--acm-primary);
            font-size: 24px;
            font-weight: 700;
            margin-top: 5px;
        }}

        @media (max-width: 900px) {{
            [data-testid="stSidebar"] > div:first-child {{
                width: 240px;
            }}

            .block-container {{
                padding: 1.25rem 1.25rem 2.5rem;
            }}

            .acm-page-header h1 {{
                font-size: 24px;
            }}

            .acm-hero {{
                padding: 20px;
            }}
        }}

        @media (max-width: 640px) {{
            .block-container {{
                padding: 1rem 0.75rem 2rem;
            }}

            [data-testid="column"] {{
                width: 100%;
                flex: 1 1 100%;
            }}

            .acm-hero h2 {{
                font-size: 21px;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    return theme_name
