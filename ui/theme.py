from __future__ import annotations

import streamlit as st


THEMES = {
    "Light": {
        "background": "#F1F5F9",
        "sidebar": "#17172B",
        "surface": "#FFFFFF",
        "surface_alt": "#E8EEF5",
        "elevated": "#FFFFFF",
        "primary": "#0F172A",
        "secondary": "#475569",
        "muted": "#64748B",
        "accent": "#4338CA",
        "accent_text": "#FFFFFF",
        "violet": "#7C3AED",
        "accent_hover_start": "#3730A3",
        "accent_hover_end": "#6D28D9",
        "secondary_button_background": "#EEF2FF",
        "secondary_button_text": "#3730A3",
        "secondary_button_hover": "#E0E7FF",
        "secondary_button_hover_text": "#312E81",
        "secondary_button_border": "#C7D2FE",
        "coral": "#E11D48",
        "success": "#059669",
        "warning": "#D97706",
        "error": "#E11D48",
        "border": "#CBD5E1",
        "sidebar_text": "#FFFFFF",
        "sidebar_muted": "#CBD5E1",
        "sidebar_icon": "#A5B4FC",
        "color_scheme": "light",
    },
    "Dark": {
        "background": "#0B1120",
        "sidebar": "#111827",
        "surface": "#172337",
        "surface_alt": "#1E293B",
        "elevated": "#1E293B",
        "primary": "#F8FAFC",
        "secondary": "#CBD5E1",
        "muted": "#94A3B8",
        "accent": "#4F46E5",
        "accent_text": "#FFFFFF",
        "violet": "#7C3AED",
        "accent_hover_start": "#6366F1",
        "accent_hover_end": "#8B5CF6",
        "secondary_button_background": "#293449",
        "secondary_button_text": "#E0E7FF",
        "secondary_button_hover": "#334155",
        "secondary_button_hover_text": "#F8FAFC",
        "secondary_button_border": "#475569",
        "cyan": "#22D3EE",
        "teal": "#2DD4BF",
        "emerald": "#34D399",
        "amber": "#FBBF24",
        "rose": "#FB7185",
        "coral": "#FB7185",
        "success": "#34D399",
        "warning": "#FBBF24",
        "error": "#FB7185",
        "border": "#334155",
        "sidebar_text": "#FFFFFF",
        "sidebar_muted": "#CBD5E1",
        "sidebar_icon": "#A5B4FC",
        "color_scheme": "dark",
    },
}


def initialize_theme() -> str:
    return "Dark"


def get_theme() -> dict:
    return THEMES["Dark"]


def apply_theme() -> str:
    theme_name = initialize_theme()
    tokens = THEMES[theme_name]

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
        :root {{
            color-scheme: {tokens["color_scheme"]};
            --acm-background: {tokens["background"]};
            --acm-sidebar: {tokens["sidebar"]};
            --acm-sidebar-text: {tokens["sidebar_text"]};
            --acm-sidebar-muted: {tokens["sidebar_muted"]};
            --acm-sidebar-icon: {tokens["sidebar_icon"]};
            --acm-surface: {tokens["surface"]};
            --acm-surface-alt: {tokens["surface_alt"]};
            --acm-primary: {tokens["primary"]};
            --acm-secondary: {tokens["secondary"]};
            --acm-muted: {tokens["muted"]};
            --acm-accent: {tokens["accent"]};
            --acm-accent-text: {tokens["accent_text"]};
            --acm-violet: {tokens["violet"]};
            --acm-coral: {tokens["coral"]};
            --acm-success: {tokens["success"]};
            --acm-warning: {tokens["warning"]};
            --acm-error: {tokens["error"]};
            --acm-border: {tokens["border"]};
            --acm-elevated: {tokens["elevated"]};
            --acm-secondary-button-background: {tokens["secondary_button_background"]};
            --acm-secondary-button-text: {tokens["secondary_button_text"]};
            --acm-secondary-button-hover: {tokens["secondary_button_hover"]};
            --acm-secondary-button-hover-text: {tokens["secondary_button_hover_text"]};
            --acm-secondary-button-border: {tokens["secondary_button_border"]};
            --acm-primary-gradient: linear-gradient(110deg, {tokens["accent"]}, {tokens["violet"]});
            --acm-primary-gradient-hover: linear-gradient(110deg, {tokens["accent_hover_start"]}, {tokens["accent_hover_end"]});
            --acm-secondary-gradient: linear-gradient(110deg, #6366F1, #8B5CF6);
            --acm-active-gradient: var(--acm-primary-gradient);
            --acm-positive-gradient: linear-gradient(110deg, {tokens["success"]}, #10B981);
            --acm-warning-gradient: linear-gradient(110deg, {tokens["warning"]}, #F59E0B);
            --acm-cyan: {tokens.get("cyan", "#22D3EE")};
            --acm-teal: {tokens.get("teal", "#2DD4BF")};
            --acm-emerald: {tokens.get("emerald", tokens["success"])};
            --acm-amber: {tokens.get("amber", tokens["warning"])};
            --acm-rose: {tokens.get("rose", tokens["error"])};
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
            border-right: 1px solid #25253A;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            width: 264px;
            padding: 20px 16px 24px 16px;
        }}

        [data-testid="stSidebar"] *,
        [data-testid="stSidebar"] label {{
            color: var(--acm-sidebar-text);
        }}

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
            color: var(--acm-sidebar-muted);
        }}

        [data-testid="stSidebar"] .stButton {{
            margin: 3px 0;
        }}

        [data-testid="stSidebar"] .stButton > button {{
            min-height: 46px;
            justify-content: flex-start;
            border: 1px solid transparent;
            border-radius: 11px;
            padding: 10px 12px;
            background: transparent;
            color: var(--acm-sidebar-muted) !important;
            font-family: Inter, sans-serif;
            font-size: 14px;
            font-weight: 650;
            text-align: left;
            transition: background 160ms ease, border-color 160ms ease,
                color 160ms ease, transform 160ms ease;
        }}

        [data-testid="stSidebar"] .stButton button:hover {{
            background: rgba(255, 255, 255, 0.08);
            color: var(--acm-sidebar-text) !important;
            transform: translateX(2px);
        }}

        [data-testid="stSidebar"] .stButton > button[kind="primary"] {{
            background: var(--acm-active-gradient);
            color: #FFFFFF !important;
            border-color: rgba(167, 139, 250, 0.35);
            box-shadow: 0 8px 18px rgba(67, 56, 202, 0.22);
        }}

        [data-testid="stSidebar"] .stButton > button[kind="primary"] *,
        [data-testid="stSidebar"] .stButton > button[kind="primary"] p,
        [data-testid="stSidebar"] .stButton > button[kind="primary"] span {{
            color: #FFFFFF !important;
            opacity: 1;
        }}

        [data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
            background: transparent !important;
            color: #CBD5E1 !important;
            border-color: transparent !important;
            box-shadow: none !important;
        }}

        [data-testid="stSidebar"] .stButton > button[kind="secondary"] *,
        [data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
        [data-testid="stSidebar"] .stButton > button[kind="secondary"] span {{
            color: #CBD5E1 !important;
            opacity: 1;
        }}

        [data-testid="stSidebar"] .stButton > button[kind="secondary"] p::first-letter {{
            color: var(--acm-sidebar-icon) !important;
        }}

        [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
            background: rgba(255, 255, 255, 0.08) !important;
            color: #FFFFFF !important;
        }}

        [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover *,
        [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover p {{
            color: #FFFFFF !important;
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
            color: var(--acm-sidebar-muted);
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

        [data-testid="stCaptionContainer"] {{
            color: var(--acm-muted);
        }}

        html, body, [data-testid="stAppViewContainer"] {{
            font-family: Inter, Manrope, ui-sans-serif, system-ui, -apple-system,
                BlinkMacSystemFont, "Segoe UI", sans-serif;
        }}

        h1, h2, h3, h4, h5, h6 {{
            font-family: Manrope, Inter, sans-serif;
        }}

        .block-container {{
            max-width: 1440px;
            padding: 2.25rem 3rem 3.25rem;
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
            color: var(--acm-sidebar-text);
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

        .stButton > button,
        .stDownloadButton > button {{
            border-radius: 10px;
            border: 1px solid var(--acm-border);
            font-weight: 600;
            min-height: 44px;
            padding: 9px 18px;
            transition: transform 150ms ease, box-shadow 150ms ease;
        }}

        .stButton > button:hover,
        .stDownloadButton > button:hover {{
            transform: translateY(-1px);
            box-shadow: 0 5px 14px rgba(35, 48, 82, 0.12);
        }}

        .stButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background: var(--acm-primary-gradient);
            color: #FFFFFF !important;
            border: 0;
            min-height: 44px;
            padding: 9px 18px;
            font-weight: 600;
            box-shadow: 0 5px 14px rgba(67, 56, 202, 0.2);
        }}

        .stButton > button[kind="primary"] *,
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span,
        .stDownloadButton > button[kind="primary"] *,
        .stDownloadButton > button[kind="primary"] p,
        .stDownloadButton > button[kind="primary"] span {{
            color: #FFFFFF !important;
            opacity: 1;
        }}

        .stButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {{
            background: var(--acm-primary-gradient-hover);
            box-shadow: 0 7px 18px rgba(67, 56, 202, 0.28);
        }}

        .stButton > button[kind="primary"]:active,
        .stDownloadButton > button[kind="primary"]:active {{
            background: var(--acm-primary-gradient-hover);
            color: #FFFFFF !important;
            transform: translateY(0);
        }}

        .stButton > button[kind="primary"]:disabled,
        .stButton > button[kind="primary"][aria-disabled="true"],
        .stDownloadButton > button[kind="primary"]:disabled,
        .stDownloadButton > button[kind="primary"][aria-disabled="true"] {{
            background: var(--acm-surface-alt);
            color: var(--acm-muted) !important;
            box-shadow: none;
            cursor: not-allowed;
        }}

        .stButton > button[kind="primary"]:disabled *,
        .stButton > button[kind="primary"][aria-disabled="true"] *,
        .stDownloadButton > button[kind="primary"]:disabled *,
        .stDownloadButton > button[kind="primary"][aria-disabled="true"] * {{
            color: var(--acm-muted) !important;
            opacity: 1;
        }}

        .stButton > button[kind="secondary"],
        .stButton > button[kind="tertiary"],
        .stDownloadButton > button {{
            background: var(--acm-secondary-button-background);
            color: var(--acm-secondary-button-text) !important;
            border: 1px solid var(--acm-secondary-button-border);
        }}

        .stButton > button[kind="secondary"] *,
        .stButton > button[kind="secondary"] p,
        .stButton > button[kind="secondary"] span,
        .stButton > button[kind="tertiary"] *,
        .stDownloadButton > button * {{
            color: var(--acm-secondary-button-text) !important;
            opacity: 1;
        }}

        .stButton > button[kind="secondary"]:hover,
        .stButton > button[kind="tertiary"]:hover,
        .stDownloadButton > button:hover {{
            background: var(--acm-secondary-button-hover);
            color: var(--acm-secondary-button-hover-text) !important;
        }}

        .stButton > button[kind="secondary"]:hover *,
        .stButton > button[kind="tertiary"]:hover *,
        .stDownloadButton > button:hover * {{
            color: var(--acm-secondary-button-hover-text) !important;
        }}

        .stButton > button:focus-visible,
        .stDownloadButton > button:focus-visible {{
            outline: 2px solid var(--acm-accent);
            outline-offset: 2px;
        }}

        [data-testid="stLinkButton"] a {{
            min-height: 44px;
            border-radius: 10px;
            background: var(--acm-secondary-button-background);
            color: var(--acm-secondary-button-text) !important;
            border: 1px solid var(--acm-secondary-button-border);
            font-weight: 600;
        }}

        [data-testid="stLinkButton"] a:hover {{
            background: var(--acm-secondary-button-hover);
            color: var(--acm-secondary-button-hover-text) !important;
        }}

        [data-testid="stLinkButton"] a:focus-visible {{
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
            font-size: 34px;
            line-height: 1.2;
            margin: 0 0 7px 0;
        }}

        .acm-page-header p {{
            color: var(--acm-secondary);
            margin: 0;
            font-size: 15px;
        }}

        .acm-auth-hero {{
            max-width: 860px;
            margin: 3rem auto 1.5rem;
            padding: 28px 32px;
            background: linear-gradient(120deg, var(--acm-surface), var(--acm-surface-alt));
            border: 1px solid var(--acm-border);
            border-left: 4px solid var(--acm-accent);
            border-radius: 16px;
            text-align: center;
        }}

        .acm-auth-hero h1 {{
            color: var(--acm-primary);
            font-size: 28px;
            line-height: 1.25;
            margin: 0 0 8px;
        }}

        .acm-auth-hero p {{
            color: var(--acm-secondary);
            margin: 0;
            font-size: 15px;
        }}

        .acm-section-intro {{
            margin: 30px 0 14px;
        }}

        .acm-section-intro h2 {{
            color: var(--acm-primary);
            font-size: 23px;
            line-height: 1.3;
            margin: 0 0 5px;
        }}

        .acm-section-intro p {{
            color: var(--acm-secondary);
            font-size: 14px;
            margin: 0;
        }}

        .acm-step-card {{
            min-height: 182px;
            padding: 21px 22px;
            background: var(--acm-surface);
            border: 1px solid var(--acm-border);
            border-radius: 14px;
            box-shadow: 0 5px 18px rgba(22, 32, 55, 0.045);
        }}

        .acm-step-number {{
            display: inline-grid;
            place-items: center;
            width: 34px;
            height: 34px;
            border-radius: 10px;
            background: var(--acm-secondary-button-background);
            color: var(--acm-accent);
            font-size: 12px;
            font-weight: 750;
        }}

        .acm-step-card h3 {{
            margin: 16px 0 6px;
            color: var(--acm-primary);
            font-size: 18px;
        }}

        .acm-step-card p {{
            margin: 0;
            color: var(--acm-secondary);
            font-size: 14px;
            line-height: 1.6;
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

        .acm-selection-empty {{
            margin: 14px 0 20px;
            padding: 16px 18px;
            border: 1px dashed var(--acm-border);
            border-radius: 12px;
            background: var(--acm-surface-alt);
            color: var(--acm-secondary);
            text-align: center;
            font-size: 14px;
        }}

        .acm-data-table tbody tr:nth-child(even) {{
            background: var(--acm-surface-alt);
        }}

        [data-testid="stPlotlyChart"] {{
            background: var(--acm-surface);
            border: 1px solid var(--acm-border);
            border-radius: 14px;
            padding: 8px;
            overflow: hidden;
        }}

        @media (max-width: 900px) {{
            [data-testid="stSidebar"] > div:first-child {{
                width: 240px;
            }}

            .block-container {{
                padding: 1.25rem 1.25rem 2.5rem;
            }}

            .acm-page-header h1 {{
                font-size: 27px;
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

            .acm-step-card {{
                min-height: auto;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    return theme_name
