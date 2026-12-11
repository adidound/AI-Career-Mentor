
from __future__ import annotations

import json
import re
import time
from urllib.parse import urlparse

import requests
import streamlit as st

# Import API keys from the centralized configuration file
from services.api_config import GEMINI_API_KEY, TAVILY_API_KEY


# ============================================================
# API CONFIGURATION
# ============================================================

def check_api_configuration() -> dict:
    """Check whether both API keys are available."""

    return {
        "gemini_configured": bool(GEMINI_API_KEY.strip()),
        "tavily_configured": bool(TAVILY_API_KEY.strip()),
    }


# ============================================================
# HTTP REQUEST WITH RETRIES
# ============================================================

def _retry_request(method: str, url: str, **kwargs):
    """Execute an HTTP request with timeout and retry handling."""

    last_error = None

    for attempt in range(3):
        try:
            response = requests.request(
                method,
                url,
                timeout=30,
                **kwargs
            )

            response.raise_for_status()
            return response

        except requests.RequestException as error:
            last_error = error

            # Do not retry authentication or other client errors.
            if (
                isinstance(error, requests.HTTPError)
                and error.response is not None
                and 400 <= error.response.status_code < 500
                and error.response.status_code != 429
            ):
                raise RuntimeError(
                    f"API returned HTTP {error.response.status_code}: "
                    f"{error.response.text[:500]}"
                ) from error

            if attempt < 2:
                time.sleep(1 * (attempt + 1))

    raise RuntimeError(
        f"API request failed after retries: {last_error}"
    )


# ============================================================
# URL VALIDATION
# ============================================================

def _valid_http_url(url: str) -> bool:
    """Validate HTTP and HTTPS URLs."""

    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.netloc)
        )

    except Exception:
        return False


# ============================================================
# TAVILY SEARCH API
# ============================================================

@st.cache_data(ttl=86400, show_spinner=False)
def search_learning_resources(
    query: str,
    tavily_key: str
) -> list[dict]:

    if not tavily_key:
        raise ValueError("Tavily API key is not configured.")

    response = _retry_request(
        "POST",
        "https://api.tavily.com/search",
        headers={
            "Content-Type": "application/json"
        },
        json={
            "api_key": tavily_key,
            "query": query,
            "search_depth": "advanced",
            "max_results": 8,
            "include_answer": False,
        }
    )

    results = response.json().get("results", [])

    cleaned = []

    for result in results:

        url = str(result.get("url", "")).strip()

        if not _valid_http_url(url):
            continue

        cleaned.append({
            "title": str(
                result.get("title", "")
            ).strip(),

            "url": url,

            "content": str(
                result.get("content", "")
            ).strip(),

            "score": result.get("score"),
        })

    return cleaned


# ============================================================
# BUILD CONTEXT-AWARE SEARCH QUERY
# ============================================================

def build_search_query(context: dict) -> str:

    focus = context.get("focus_area", "General Technical Skills")

    family = context.get("career_family", "Technology")

    category = context.get("skill_category", "Technical Skills")

    existing_skills = context.get("existing_skills") or []

    recommended_roles = context.get("recommended_roles") or []

    proficiency = context.get(
        "student_proficiency",
        "entry-level"
    )

    existing = ", ".join(
        str(skill) for skill in existing_skills[:12]
    ) or "foundational skills"

    roles = ", ".join(
        str(role) for role in recommended_roles[:5]
    ) or "career role"

    return (
        f"Find high-quality online courses and learning resources "
        f"for {focus}, suitable for an aspiring {family} professional. "
        f"Target job roles: {roles}. "
        f"Skill category: {category}. "
        f"Student's existing skills: {existing}. "
        f"Student proficiency: {proficiency}. "
        f"Prioritize reputable educational platforms, university courses, "
        f"official documentation and practical tutorials. "
        f"Return actual course pages with direct URLs."
    )


# ============================================================
# GEMINI JSON EXTRACTION
# ============================================================

def _extract_json(text: str) -> dict:

    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    try:
        return json.loads(text)

    except json.JSONDecodeError:

        start = text.find("{")
        end = text.rfind("}")

        if start >= 0 and end > start:
            return json.loads(text[start:end + 1])

        raise ValueError(
            "Gemini returned an invalid JSON response."
        )


# ============================================================
# PLATFORM IDENTIFICATION
# ============================================================

def _platform_from_url(url: str) -> str:

    host = urlparse(url).netloc.lower()

    host = host.replace("www.", "")

    if host:
        return host.split(".")[0].title()

    return "Learning Provider"


# ============================================================
# VALIDATE GEMINI RECOMMENDATIONS
# ============================================================

def validate_gemini_resources(
    parsed: dict,
    search_results: list[dict]
) -> dict:

    if not isinstance(parsed, dict):
        raise ValueError("Invalid Gemini response structure.")

    allowed_urls = {
        str(result["url"]).strip()
        for result in search_results
    }

    resources = []

    items = parsed.get("resources", [])

    if not isinstance(items, list):
        return {"resources": []}

    for item in items[:3]:

        if not isinstance(item, dict):
            continue

        url = str(item.get("url", "")).strip()

        # Only allow URLs returned by Tavily.
        if url not in allowed_urls:
            continue

        if not _valid_http_url(url):
            continue

        matched = next(
            result
            for result in search_results
            if result["url"] == url
        )

        title = str(
            item.get("title") or matched["title"]
        ).strip()

        description = str(
            item.get("description") or matched["content"]
        ).strip()

        relevance = item.get("relevance", 50)

        try:
            relevance = max(
                1,
                min(100, int(relevance))
            )

        except (TypeError, ValueError):
            relevance = 50

        resources.append({

            "title": title,

            "platform": str(
                item.get("platform")
                or _platform_from_url(url)
            ).strip(),

            "description": description,

            "why_relevant": str(
                item.get("why_relevant") or ""
            ).strip(),

            "url": url,

            "resource_type": str(
                item.get("resource_type") or "Course"
            ).strip(),

            "difficulty": item.get("difficulty"),

            "free_paid": item.get("free_paid"),

            "relevance": relevance,
        })

    resources.sort(
        key=lambda item: item["relevance"],
        reverse=True
    )

    return {
        "resources": resources
    }


# ============================================================
# GEMINI AI COURSE RANKING
# ============================================================

@st.cache_data(ttl=86400, show_spinner=False)
def rank_with_gemini(
    focus_area: str,
    career_family: str,
    skill_category: str,
    existing_skills: tuple,
    recommended_roles: tuple,
    proficiency: str,
    search_results_json: str,
    gemini_key: str,
) -> dict:

    if not gemini_key:
        raise ValueError(
            "Gemini API key is not configured."
        )

    results = json.loads(search_results_json)

    prompt = {

        "focus_area": focus_area,

        "career_family": career_family,

        "skill_category": skill_category,

        "existing_skills": list(existing_skills),

        "recommended_roles": list(recommended_roles),

        "proficiency": proficiency,

        "retrieved_results": results,
    }

    system_prompt = (
        "You are an expert technical learning and career guidance assistant. "

        "Evaluate the retrieved learning resources based on their relevance "
        "to the student's missing skill and career objectives. "

        "Select only 2-3 genuinely useful learning resources. "

        "Consider the student's existing skills, career family, target roles "
        "and proficiency level. "

        "Every URL MUST exactly match one of the URLs in retrieved_results. "

        "Never invent URLs, course titles, certifications or pricing. "

        "Rank resources using a relevance score from 1 to 100. "

        "Return ONLY valid JSON with a top-level key named resources. "

        "Each resource must contain: "
        "title, platform, description, why_relevant, url, "
        "resource_type, difficulty, free_paid, relevance. "

        "Use null for information that cannot be verified."
    )

    payload = {

        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            system_prompt
                            + "\nCONTEXT_AND_RESULTS:\n"
                            + json.dumps(prompt)
                        )
                    }
                ]
            }
        ],

        "generationConfig": {

            "temperature": 0.2,

            "responseMimeType": "application/json",
        }
    }

    last_error = None

    # Try the configured Gemini models in sequence.
    for model in (
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ):

        try:

            response = _retry_request(

                "POST",

                (
                    "https://generativelanguage.googleapis.com/"
                    f"v1beta/models/{model}:generateContent"
                ),

                headers={

                    "Content-Type": "application/json",

                    "x-goog-api-key": gemini_key,
                },

                json=payload
            )

            response_data = response.json()

            text = (
                response_data["candidates"][0]
                ["content"]["parts"][0]["text"]
            )

            parsed = _extract_json(text)

            return validate_gemini_resources(
                parsed,
                results
            )

        except Exception as error:

            last_error = error

    raise RuntimeError(
        f"Gemini could not generate validated recommendations: "
        f"{last_error}"
    )


# ============================================================
# MAIN LEARNING RESOURCE FUNCTION
# ============================================================

def get_learning_resources(context: dict) -> dict:
    """
    Main entry point for AI-powered learning recommendations.

    Uses Tavily to retrieve actual resources and Gemini
    to evaluate and rank them.
    """

    # Use centralized API configuration.
    tavily_key = TAVILY_API_KEY.strip()

    gemini_key = GEMINI_API_KEY.strip()

    # Check API configuration.
    if not tavily_key:

        return {

            "status": "missing_keys",

            "resources": [],

            "message": "Tavily API key is not configured."
        }

    if not gemini_key:

        return {

            "status": "missing_keys",

            "resources": [],

            "message": "Gemini API key is not configured."
        }

    # Build search query.
    try:

        query = build_search_query(context)

    except Exception as error:

        return {

            "status": "error",

            "resources": [],

            "message": f"Could not build search query: {error}"
        }

    # Retrieve learning resources through Tavily.
    try:

        search_results = search_learning_resources(
            query,
            tavily_key
        )

    except Exception as error:

        return {

            "status": "error",

            "resources": [],

            "message": f"Tavily search failed: {error}"
        }

    if not search_results:

        return {

            "status": "empty",

            "resources": [],

            "message": "No suitable learning resources were found."
        }

    # Evaluate and rank resources using Gemini.
    try:

        result = rank_with_gemini(

            context.get("focus_area", ""),

            context.get("career_family", ""),

            context.get("skill_category", ""),

            tuple(context.get("existing_skills") or []),

            tuple(context.get("recommended_roles") or []),

            context.get(
                "student_proficiency"
            ) or "Not specified",

            json.dumps(search_results),

            gemini_key
        )

        if not result.get("resources"):

            return {

                "status": "empty",

                "resources": [],

                "message": (
                    "No verified suitable learning resources "
                    "were returned."
                )
            }

        return {

            "status": "ok",

            "resources": result["resources"],

            "message": ""
        }

    except Exception as error:

        return {

            "status": "error",

            "resources": [],

            "message": (
                f"Gemini recommendation failed: {error}"
            )
        }
