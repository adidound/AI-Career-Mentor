import sqlite3

import pytest

import services.auth as auth
import services.profile_store as profile_store
from services.learning_recommender import validate_gemini_resources


def _register_user(email, name="Test Student"):
    return auth.register_user(name, email, "StrongPassword123")


def test_profile_store_persists_updates_and_deletes(tmp_path, monkeypatch):
    monkeypatch.setattr(profile_store, "DATABASE_PATH", tmp_path / "profiles.sqlite3")
    monkeypatch.setattr(profile_store, "RESUME_DIRECTORY", tmp_path / "resumes")
    user = _register_user("student@example.com")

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
        user_id=user["id"],
    )

    loaded = profile_store.get_profile(profile["id"], user["id"])
    assert loaded["email"] == "student@example.com"
    assert loaded["analysis"]["skills"] == ["python", "sql"]

    updated = profile_store.update_profile_details(
        profile["id"], user["id"], "Updated Student",
        "Postgraduate", "Machine Learning", "Early Career",
    )
    assert updated["name"] == "Updated Student"

    profile_store.delete_profile(profile["id"], user["id"])
    assert profile_store.get_profile(profile["id"], user["id"]) is None


def test_profiles_are_scoped_to_the_authenticated_user(tmp_path, monkeypatch):
    monkeypatch.setattr(profile_store, "DATABASE_PATH", tmp_path / "profiles.sqlite3")
    monkeypatch.setattr(profile_store, "RESUME_DIRECTORY", tmp_path / "resumes")
    first_user = _register_user("one@example.com", "First Student")
    second_user = _register_user("two@example.com", "Second Student")
    analysis = {"name": "A", "skills": [], "families": [], "explanations": []}
    candidate = {"canonical_skills": [], "extracted_skills": [], "skills": []}

    first_profile = profile_store.create_profile(
        "A", "one@example.com", "Undergraduate", "", "Entry Level",
        "Manual entry", candidate, analysis, user_id=first_user["id"],
    )
    second_profile = profile_store.create_profile(
        "B", "two@example.com", "Undergraduate", "", "Entry Level",
        "Manual entry", candidate, analysis, user_id=second_user["id"],
    )

    assert len(profile_store.get_profiles_for_user(first_user["id"])) == 1
    assert profile_store.get_profile(first_profile["id"], second_user["id"]) is None
    assert profile_store.get_profile(second_profile["id"], first_user["id"]) is None
    with pytest.raises(ValueError, match="not owned"):
        profile_store.delete_profile(second_profile["id"], first_user["id"])
    with pytest.raises(ValueError, match="not owned"):
        profile_store.update_profile_details(
            second_profile["id"],
            first_user["id"],
            "Unauthorized change",
            "Graduate",
            "",
            "Entry Level",
        )
    assert profile_store.get_profile(second_profile["id"], second_user["id"])


def test_saving_profile_updates_one_owned_record_and_retains_manual_skills(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        profile_store,
        "DATABASE_PATH",
        tmp_path / "profiles.sqlite3",
    )
    monkeypatch.setattr(
        profile_store,
        "RESUME_DIRECTORY",
        tmp_path / "resumes",
    )
    user = _register_user("profile@example.com")
    manual_candidate = {
        "canonical_skills": ["python"],
        "extracted_skills": [],
        "skills": [],
        "manual_skills": ["python"],
        "resume_skills": [],
    }
    initial_analysis = {"skills": ["python"], "families": [], "explanations": []}
    initial = profile_store.save_user_profile(
        user_id=user["id"],
        name="Initial Name",
        education="Undergraduate",
        interests="Data",
        career_stage="Entry Level",
        profile_source="Manual entry",
        candidate_profile=manual_candidate,
        analysis=initial_analysis,
    )

    resume_candidate = {
        "canonical_skills": ["sql"],
        "extracted_skills": ["SQL"],
        "skills": [
            {
                "canonical_skill": "sql",
                "extracted_skills": ["SQL"],
                "evidence": [],
                "proficiency": None,
            }
        ],
        "manual_skills": ["python"],
        "resume_skills": ["sql"],
    }
    updated = profile_store.save_user_profile(
        user_id=user["id"],
        name="Updated Name",
        education="Postgraduate",
        interests="Data engineering",
        career_stage="Early Career",
        profile_source="Resume PDF/DOCX",
        candidate_profile=resume_candidate,
        analysis={"skills": ["python", "sql"], "families": [], "explanations": []},
        resume_bytes=b"resume bytes",
        original_filename="resume.pdf",
        resume_metadata={"filename": "resume.pdf"},
    )

    assert updated["id"] == initial["id"]
    assert updated["name"] == "Updated Name"
    assert updated["candidate_profile"]["manual_skills"] == ["python"]
    assert updated["analysis"]["skills"] == ["python", "sql"]
    assert len(updated["resume_information"]) == 1
    assert profile_store.get_profile_for_user(user["id"])["id"] == initial["id"]
    with sqlite3.connect(profile_store.DATABASE_PATH) as connection:
        profile_count = connection.execute(
            "SELECT COUNT(*) FROM student_profiles WHERE user_id = ?",
            (user["id"],),
        ).fetchone()[0]
    assert profile_count == 1


def test_argon2_registration_login_and_duplicate_email(tmp_path, monkeypatch):
    monkeypatch.setattr(profile_store, "DATABASE_PATH", tmp_path / "profiles.sqlite3")
    monkeypatch.setattr(profile_store, "RESUME_DIRECTORY", tmp_path / "resumes")

    user = auth.register_user("Test Student", "Test@Example.com", "StrongPassword123")
    record = profile_store.get_user_auth_record("test@example.com")
    assert record["password_hash"].startswith("$argon2id$")
    assert record["password_hash"] != "StrongPassword123"
    assert auth.authenticate_user("test@example.com", "StrongPassword123") == user
    assert auth.authenticate_user("test@example.com", "WrongPassword123") is None
    with pytest.raises(ValueError, match="already registered"):
        auth.register_user("Other Student", "test@example.com", "StrongPassword123")
    with pytest.raises(ValueError, match="6 characters"):
        auth.register_user("Other Student", "other@example.com", "abc12")
    six_character_user = auth.register_user(
        "Other Student",
        "other@example.com",
        "abc123",
    )
    assert six_character_user["email"] == "other@example.com"


def test_legacy_profiles_are_preserved_but_not_linked_by_email(
    tmp_path,
    monkeypatch,
):
    database_path = tmp_path / "profiles.sqlite3"
    monkeypatch.setattr(profile_store, "DATABASE_PATH", database_path)
    monkeypatch.setattr(profile_store, "RESUME_DIRECTORY", tmp_path / "resumes")
    connection = sqlite3.connect(database_path)
    connection.executescript(
        """
        CREATE TABLE student_profiles (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            education TEXT,
            interests TEXT,
            career_stage TEXT,
            profile_source TEXT,
            candidate_profile_json TEXT,
            analysis_json TEXT,
            resume_metadata_json TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE student_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id TEXT NOT NULL,
            raw_skills_json TEXT,
            canonical_skills_json TEXT,
            skill_category TEXT,
            proficiency TEXT,
            FOREIGN KEY(profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
        );
        CREATE TABLE resume_information (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id TEXT NOT NULL,
            original_filename TEXT,
            file_type TEXT,
            stored_file_location TEXT,
            extracted_information_json TEXT,
            resume_metadata_json TEXT,
            processed_at TEXT NOT NULL,
            FOREIGN KEY(profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
        );
        CREATE TABLE career_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id TEXT NOT NULL,
            career_family TEXT,
            recommendations_json TEXT,
            skill_gap_json TEXT,
            learning_roadmap_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
        );
        INSERT INTO student_profiles
        VALUES (
            'legacy-id', 'Legacy Student', 'legacy@example.com',
            'Undergraduate', 'AI', 'Entry Level', 'Manual entry',
            '{}', '{"skills":["python"]}', '{}', '2025-01-01', '2025-01-01'
        );
        INSERT INTO student_skills
        VALUES (1, 'legacy-id', '["Python"]', '["python"]', '', NULL);
        INSERT INTO resume_information
        VALUES (1, 'legacy-id', 'resume.pdf', 'pdf', 'data/resume.pdf',
                '{}', '{}', '2025-01-01');
        INSERT INTO career_analyses
        VALUES (1, 'legacy-id', 'Software', '{}', '{}', '[]', '2025-01-01');
        """
    )
    connection.close()

    profile_store.initialize_profile_database()
    user = _register_user("legacy@example.com", "New Account")

    assert profile_store.get_profiles_for_user(user["id"]) == []
    assert profile_store.get_profile("legacy-id", user["id"]) is None
    with sqlite3.connect(database_path) as connection:
        legacy = connection.execute(
            "SELECT name, email, user_id, analysis_json FROM student_profiles WHERE id = ?",
            ("legacy-id",),
        ).fetchone()
        skill_count = connection.execute(
            "SELECT COUNT(*) FROM student_skills WHERE profile_id = ?",
            ("legacy-id",),
        ).fetchone()[0]
        resume_count = connection.execute(
            "SELECT COUNT(*) FROM resume_information WHERE profile_id = ?",
            ("legacy-id",),
        ).fetchone()[0]
        analysis_count = connection.execute(
            "SELECT COUNT(*) FROM career_analyses WHERE profile_id = ?",
            ("legacy-id",),
        ).fetchone()[0]
        foreign_key_errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
    assert legacy == (
        "Legacy Student",
        "legacy@example.com",
        None,
        '{"skills":["python"]}',
    )
    assert skill_count == 1
    assert resume_count == 1
    assert analysis_count == 1
    assert foreign_key_errors == []

    owned_profile = profile_store.create_profile(
        "New Account",
        "legacy@example.com",
        "Undergraduate",
        "",
        "Entry Level",
        "Manual entry",
        {"canonical_skills": [], "extracted_skills": [], "skills": []},
        {"skills": [], "families": [], "explanations": []},
        user_id=user["id"],
    )
    assert profile_store.get_profiles_for_user(user["id"])[0]["id"] == owned_profile["id"]
    assert profile_store.get_profile("legacy-id", user["id"]) is None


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
