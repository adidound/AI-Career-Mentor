
import streamlit as st


def get_api_keys():
    """Load API keys from Streamlit secrets."""

    try:
        gemini = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        tavily = str(st.secrets.get("TAVILY_API_KEY", "")).strip()

        return {
            "gemini": gemini,
            "tavily": tavily,
            "gemini_configured": bool(gemini),
            "tavily_configured": bool(tavily),
        }

    except Exception:
        return {
            "gemini": "",
            "tavily": "",
            "gemini_configured": False,
            "tavily_configured": False,
        }


# Export API keys for other service modules
_api_keys = get_api_keys()

GEMINI_API_KEY = _api_keys["gemini"]
TAVILY_API_KEY = _api_keys["tavily"]
