import json
from pathlib import Path

import services.profile_store as profile_store
from services.learning_recommender import validate_gemini_resources


def test_profile_store_persists_updates_and_deletes(tmp_path, monkeypatch):
    monkeypatch.setattr(profile_store, "DATABASE_PATH", tmp_path / "profiles.sqlite3")
    monkeypatch.setattr(profile_store, "RESUME_DIRECTORY", tmp_path / "resumes")

    analysis = {
        "name": "Test Student",
        "education": "Undergraduate",
        "interests": "AI",
        "skills": ["python", "sql"],
        "student_stage": "Entry Level",
        "families": [],
        "explanations": [],
    }
    candidate = {
        "name": "Test Student",
        "education": "Undergraduate",
        "interests": "AI",
        "canonical_skills": ["python", "sql"],
        "extracted_skills": ["Python", "SQL"],
        "skills": [
            {"canonical_skill": "python", "extracted_skills": ["Python"], "evidence": [], "proficiency": "advanced"},
            {"canonical_skill": "sql", "extracted_skills": ["SQL"], "evidence": [], "proficiency": None},
        ],
    }

    profile = profile_store.create_profile(
        name="Test Student",
        email="student@example.com",
        education="Undergraduate",
        interests="AI",
        career_stage="Entry Level",
        profile_source="Manual entry",
        candidate_profile=candidate,
        analysis=analysis,
    )

    loaded = profile_store.get_profile(profile["id"])
    assert loaded["email"] == "student@example.com"
    assert loaded["analysis"]["skills"] == ["python", "sql"]

    updated = profile_store.update_profile_details(
        profile["id"], "Updated Student", "student@example.com",
        "Postgraduate", "Machine Learning", "Early Career",
    )
    assert updated["name"] == "Updated Student"

    profile_store.delete_profile(profile["id"])
    assert profile_store.get_profile(profile["id"]) is None


def test_profile_lookup_is_email_scoped(tmp_path, monkeypatch):
    monkeypatch.setattr(profile_store, "DATABASE_PATH", tmp_path / "profiles.sqlite3")
    monkeypatch.setattr(profile_store, "RESUME_DIRECTORY", tmp_path / "resumes")
    analysis = {"name": "A", "skills": [], "families": [], "explanations": []}
    candidate = {"canonical_skills": [], "extracted_skills": [], "skills": []}

    profile_store.create_profile(
        "A", "one@example.com", "Undergraduate", "", "Entry Level",
        "Manual entry", candidate, analysis,
    )
    profile_store.create_profile(
        "B", "two@example.com", "Undergraduate", "", "Entry Level",
        "Manual entry", candidate, analysis,
    )

    assert len(profile_store.get_profiles_by_email("one@example.com")) == 1
    assert profile_store.get_profiles_by_email("missing@example.com") == []


def test_gemini_validation_rejects_fabricated_urls():
    search_results = [
        {"title": "Verified Course", "url": "https://example.com/course", "content": "Course description"}
    ]
    parsed = {
        "resources": [
            {
                "title": "Fabricated",
                "url": "https://example.com/not-from-search",
                "why_relevant": "Not verified",
                "relevance": 99,
            },
            {
                "title": "Verified Course",
                "url": "https://example.com/course",
                "why_relevant": "Relevant",
                "relevance": 95,
            },
        ]
    }

    result = validate_gemini_resources(parsed, search_results)
    assert len(result["resources"]) == 1
    assert result["resources"][0]["url"] == "https://example.com/course"
