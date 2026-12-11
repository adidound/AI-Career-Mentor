from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Iterable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "student_profiles.sqlite3"
RESUME_DIRECTORY = PROJECT_ROOT / "data" / "resumes"


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_profile_database() -> None:
    RESUME_DIRECTORY.mkdir(parents=True, exist_ok=True)
    with _connect() as connection:
        connection.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE IF NOT EXISTS student_profiles (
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

            CREATE TABLE IF NOT EXISTS resume_information (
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

            CREATE TABLE IF NOT EXISTS student_skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id TEXT NOT NULL,
                raw_skills_json TEXT,
                canonical_skills_json TEXT,
                skill_category TEXT,
                proficiency TEXT,
                FOREIGN KEY(profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS career_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id TEXT NOT NULL,
                career_family TEXT,
                recommendations_json TEXT,
                skill_gap_json TEXT,
                learning_roadmap_json TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(profile_id) REFERENCES student_profiles(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_profiles_email
                ON student_profiles(email);
            CREATE INDEX IF NOT EXISTS idx_skills_profile
                ON student_skills(profile_id);
            CREATE INDEX IF NOT EXISTS idx_analyses_profile
                ON career_analyses(profile_id);
            """
        )


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def create_profile(
    name: str,
    email: str,
    education: str,
    interests: str,
    career_stage: str,
    profile_source: str,
    candidate_profile: dict,
    analysis: dict,
    resume_bytes: bytes | None = None,
    original_filename: str = "",
    resume_metadata: dict | None = None,
) -> dict:
    initialize_profile_database()
    profile_id = str(uuid.uuid4())
    now = _now()
    stored_location = ""

    if resume_bytes:
        suffix = Path(original_filename).suffix.lower() or ".pdf"
        stored_location = str(RESUME_DIRECTORY / f"{profile_id}{suffix}")
        Path(stored_location).write_bytes(resume_bytes)

    skills = candidate_profile.get("skills", []) if candidate_profile else []
    raw_skills = candidate_profile.get("extracted_skills", []) if candidate_profile else []
    canonical_skills = analysis.get("skills", [])

    with _connect() as connection:
        try:
            connection.execute(
                """
                INSERT INTO student_profiles (
                    id, name, email, education, interests, career_stage,
                    profile_source, candidate_profile_json, analysis_json,
                    resume_metadata_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile_id, name.strip(), email.strip().lower(), education,
                    interests, career_stage, profile_source,
                    _json(candidate_profile), _json(analysis),
                    _json(resume_metadata or {}),
                    now, now,
                ),
            )
        except sqlite3.IntegrityError as error:
            raise ValueError("A profile with this email address already exists.") from error

        if resume_bytes:
            connection.execute(
                """
                INSERT INTO resume_information (
                    profile_id, original_filename, file_type, stored_file_location,
                    extracted_information_json, resume_metadata_json, processed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile_id, original_filename,
                    Path(original_filename).suffix.lower().lstrip("."),
                    stored_location, _json(candidate_profile),
                    _json(resume_metadata or {}), now,
                ),
            )

        connection.execute(
            "DELETE FROM student_skills WHERE profile_id = ?",
            (profile_id,),
        )
        for skill in skills:
            canonical = skill.get("canonical_skill", "")
            connection.execute(
                """
                INSERT INTO student_skills (
                    profile_id, raw_skills_json, canonical_skills_json,
                    skill_category, proficiency
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    profile_id,
                    _json(skill.get("extracted_skills", [])),
                    _json([canonical]),
                    "", skill.get("proficiency"),
                ),
            )

        save_career_analysis(connection, profile_id, analysis, now)

    profile = get_profile(profile_id)
    if profile is None:
        raise RuntimeError("Profile could not be loaded after creation.")
    return profile


def _now() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def save_career_analysis(connection: sqlite3.Connection, profile_id: str, analysis: dict, now: str) -> None:
    connection.execute(
        "DELETE FROM career_analyses WHERE profile_id = ?",
        (profile_id,),
    )
    families = analysis.get("families", [])
    if hasattr(families, "to_dict"):
        families = families.to_dict(orient="records")
    for family in families:
        connection.execute(
            """
            INSERT INTO career_analyses (
                profile_id, career_family, recommendations_json,
                skill_gap_json, learning_roadmap_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                profile_id,
                str(family.get("Role Family", "")),
                _json(family),
                _json({
                    "missing_skills": family.get("Missing Skills", []),
                    "roles": family.get("Roles", []),
                }),
                _json([]),
                now,
            ),
        )


def get_profiles_by_email(email: str) -> list[dict]:
    initialize_profile_database()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT id, name, email, education, interests, career_stage,
                   profile_source, created_at, updated_at
            FROM student_profiles
            WHERE lower(email) = ?
            ORDER BY updated_at DESC
            """,
            (email.strip().lower(),),
        ).fetchall()
    return [dict(row) for row in rows]


def list_profiles(limit: int = 100) -> list[dict]:
    initialize_profile_database()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT id, name, email, education, interests, career_stage,
                   profile_source, created_at, updated_at
            FROM student_profiles
            ORDER BY updated_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_profile(profile_id: str) -> dict | None:
    initialize_profile_database()
    with _connect() as connection:
        row = connection.execute(
            "SELECT * FROM student_profiles WHERE id = ?",
            (profile_id,),
        ).fetchone()
        if row is None:
            return None
        profile = dict(row)
        skill_rows = connection.execute(
            """
            SELECT raw_skills_json, canonical_skills_json,
                   skill_category, proficiency
            FROM student_skills
            WHERE profile_id = ?
            """,
            (profile_id,),
        ).fetchall()
        resume_rows = connection.execute(
            """
            SELECT original_filename, file_type, stored_file_location,
                   extracted_information_json, resume_metadata_json, processed_at
            FROM resume_information
            WHERE profile_id = ?
            ORDER BY processed_at DESC
            """,
            (profile_id,),
        ).fetchall()

    profile["analysis"] = _loads(profile.pop("analysis_json", None), {})
    profile["candidate_profile"] = _loads(profile.pop("candidate_profile_json", None), {})
    profile["resume_metadata"] = _loads(profile.pop("resume_metadata_json", None), {})
    profile["skills"] = [dict(row) for row in skill_rows]
    profile["resume_information"] = [dict(row) for row in resume_rows]
    return profile


def _loads(value, default):
    if not value:
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


def update_profile_details(profile_id: str, name: str, email: str, education: str, interests: str, career_stage: str) -> dict:
    now = _now()
    with _connect() as connection:
        try:
            connection.execute(
                """
                UPDATE student_profiles
                SET name = ?, email = ?, education = ?, interests = ?,
                    career_stage = ?, updated_at = ?
                WHERE id = ?
                """,
                (name.strip(), email.strip().lower(), education, interests, career_stage, now, profile_id),
            )
        except sqlite3.IntegrityError as error:
            raise ValueError("Another profile already uses this email address.") from error
    profile = get_profile(profile_id)
    if profile is None:
        raise ValueError("Profile no longer exists.")
    return profile


def update_profile_analysis(profile_id: str, profile_source: str, candidate_profile: dict, analysis: dict, resume_bytes: bytes | None, original_filename: str, resume_metadata: dict | None) -> dict:
    now = _now()
    stored_location = ""
    if resume_bytes:
        suffix = Path(original_filename).suffix.lower() or ".pdf"
        stored_location = str(RESUME_DIRECTORY / f"{profile_id}{suffix}")
        Path(stored_location).write_bytes(resume_bytes)

    with _connect() as connection:
        connection.execute(
            """
            UPDATE student_profiles
            SET profile_source = ?, candidate_profile_json = ?, analysis_json = ?,
                resume_metadata_json = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                profile_source, _json(candidate_profile), _json(analysis),
                _json(resume_metadata or {}), now, profile_id,
            ),
        )
        if resume_bytes:
            connection.execute(
                """
                INSERT INTO resume_information (
                    profile_id, original_filename, file_type, stored_file_location,
                    extracted_information_json, resume_metadata_json, processed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile_id, original_filename,
                    Path(original_filename).suffix.lower().lstrip("."),
                    stored_location, _json(candidate_profile),
                    _json(resume_metadata or {}), now,
                ),
            )

        connection.execute("DELETE FROM student_skills WHERE profile_id = ?", (profile_id,))
        for skill in candidate_profile.get("skills", []):
            canonical = skill.get("canonical_skill", "")
            connection.execute(
                """
                INSERT INTO student_skills (
                    profile_id, raw_skills_json, canonical_skills_json,
                    skill_category, proficiency
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    profile_id, _json(skill.get("extracted_skills", [])),
                    _json([canonical]), "", skill.get("proficiency"),
                ),
            )
        save_career_analysis(connection, profile_id, analysis, now)

    profile = get_profile(profile_id)
    if profile is None:
        raise ValueError("Profile no longer exists.")
    return profile


def delete_profile(profile_id: str) -> None:
    with _connect() as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("DELETE FROM student_profiles WHERE id = ?", (profile_id,))
    for resume_path in RESUME_DIRECTORY.glob(f"{profile_id}.*"):
        resume_path.unlink(missing_ok=True)
