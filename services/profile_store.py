from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "student_profiles.sqlite3"
RESUME_DIRECTORY = PROJECT_ROOT / "data" / "resumes"


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_profile_database() -> None:
    RESUME_DIRECTORY.mkdir(parents=True, exist_ok=True)
    with _connect() as connection:
        connection.execute("PRAGMA foreign_keys = OFF")
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        profile_table_exists = connection.execute(
            """
            SELECT 1 FROM sqlite_master
            WHERE type = 'table' AND name = 'student_profiles'
            """
        ).fetchone()
        if profile_table_exists:
            profile_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(student_profiles)"
                ).fetchall()
            }
            if "user_id" not in profile_columns:
                connection.execute(
                    """
                    CREATE TABLE student_profiles_new (
                        id TEXT PRIMARY KEY,
                        user_id TEXT,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL,
                        education TEXT,
                        interests TEXT,
                        career_stage TEXT,
                        profile_source TEXT,
                        candidate_profile_json TEXT,
                        analysis_json TEXT,
                        resume_metadata_json TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                    )
                    """
                )
                connection.execute(
                    """
                    INSERT INTO student_profiles_new (
                        id, user_id, name, email, education, interests,
                        career_stage, profile_source, candidate_profile_json,
                        analysis_json, resume_metadata_json, created_at, updated_at
                    )
                    SELECT id, NULL, name, email, education, interests,
                           career_stage, profile_source, candidate_profile_json,
                           analysis_json, resume_metadata_json, created_at, updated_at
                    FROM student_profiles
                    """
                )
                connection.execute("DROP TABLE student_profiles")
                connection.execute(
                    "ALTER TABLE student_profiles_new RENAME TO student_profiles"
                )
        else:
            connection.execute(
                """
                CREATE TABLE student_profiles (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    education TEXT,
                    interests TEXT,
                    career_stage TEXT,
                    profile_source TEXT,
                    candidate_profile_json TEXT,
                    analysis_json TEXT,
                    resume_metadata_json TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                )
                """
            )

        connection.executescript(
            """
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
            CREATE INDEX IF NOT EXISTS idx_profiles_user
                ON student_profiles(user_id);
            CREATE INDEX IF NOT EXISTS idx_skills_profile
                ON student_skills(profile_id);
            CREATE INDEX IF NOT EXISTS idx_analyses_profile
                ON career_analyses(profile_id);
            """
        )
        connection.commit()
        connection.execute("PRAGMA foreign_keys = ON")


def create_user_account(name: str, email: str, password_hash: str) -> dict:
    initialize_profile_database()
    user_id = str(uuid.uuid4())
    now = _now()
    try:
        with _connect() as connection:
            connection.execute(
                """
                INSERT INTO users (id, name, email, password_hash, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, name, email, password_hash, now, now),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError("An account with this email is already registered.") from error
    user = get_user_by_id(user_id)
    if user is None:
        raise RuntimeError("The account could not be loaded after registration.")
    return user


def get_user_auth_record(email: str) -> dict | None:
    initialize_profile_database()
    with _connect() as connection:
        row = connection.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()
    return dict(row) if row else None


def get_user_by_id(user_id: str) -> dict | None:
    initialize_profile_database()
    with _connect() as connection:
        row = connection.execute(
            "SELECT id, name, email FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    return dict(row) if row else None


def update_user_password_hash(user_id: str, password_hash: str) -> None:
    with _connect() as connection:
        connection.execute(
            "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
            (password_hash, _now(), user_id),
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
    *,
    user_id: str,
) -> dict:
    initialize_profile_database()
    profile_id = str(uuid.uuid4())
    now = _now()
    stored_location = ""

    if resume_bytes:
        suffix = Path(original_filename).suffix.lower() or ".pdf"
        stored_location = str(RESUME_DIRECTORY / f"{profile_id}{suffix}")

    skills = candidate_profile.get("skills", []) if candidate_profile else []
    raw_skills = candidate_profile.get("extracted_skills", []) if candidate_profile else []
    canonical_skills = analysis.get("skills", [])

    with _connect() as connection:
        try:
            connection.execute(
                """
                INSERT INTO student_profiles (
                    id, user_id, name, email, education, interests, career_stage,
                    profile_source, candidate_profile_json, analysis_json,
                    resume_metadata_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile_id, user_id, name.strip(), email.strip().lower(),
                    education, interests, career_stage, profile_source,
                    _json(candidate_profile), _json(analysis),
                    _json(resume_metadata or {}),
                    now, now,
                ),
            )
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "The profile could not be saved for the signed-in account."
            ) from error

        if resume_bytes:
            Path(stored_location).write_bytes(resume_bytes)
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

    profile = get_profile(profile_id, user_id)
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


def get_profiles_for_user(user_id: str) -> list[dict]:
    initialize_profile_database()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT id, user_id, name, email, education, interests, career_stage,
                   profile_source, created_at, updated_at
            FROM student_profiles
            WHERE user_id = ?
            ORDER BY updated_at DESC
            """,
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_profile_for_user(user_id: str) -> dict | None:
    initialize_profile_database()
    with _connect() as connection:
        row = connection.execute(
            """
            SELECT id
            FROM student_profiles
            WHERE user_id = ?
            ORDER BY updated_at DESC, created_at DESC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()
    if row is None:
        return None
    return get_profile(row["id"], user_id)


def get_profile(profile_id: str, user_id: str) -> dict | None:
    initialize_profile_database()
    with _connect() as connection:
        row = connection.execute(
            "SELECT * FROM student_profiles WHERE id = ? AND user_id = ?",
            (profile_id, user_id),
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


def save_user_profile(
    user_id: str,
    name: str,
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
    now = _now()
    stored_location = ""
    profile_id = ""

    with _connect() as connection:
        user = connection.execute(
            "SELECT email FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        if user is None:
            raise ValueError("Your account is no longer available. Sign in again.")

        current = connection.execute(
            """
            SELECT id
            FROM student_profiles
            WHERE user_id = ?
            ORDER BY updated_at DESC, created_at DESC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()
        profile_id = current["id"] if current else str(uuid.uuid4())

        if resume_bytes:
            suffix = Path(original_filename).suffix.lower()
            if suffix not in {".pdf", ".docx"}:
                raise ValueError("Upload a PDF or DOCX resume.")
            stored_location = str(
                RESUME_DIRECTORY / f"{profile_id}-{uuid.uuid4()}{suffix}"
            )

        if current:
            connection.execute(
                """
                UPDATE student_profiles
                SET name = ?, email = ?, education = ?, interests = ?,
                    career_stage = ?, profile_source = ?,
                    candidate_profile_json = ?, analysis_json = ?,
                    resume_metadata_json = ?, updated_at = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    name.strip(), user["email"], education, interests,
                    career_stage, profile_source, _json(candidate_profile),
                    _json(analysis), _json(resume_metadata or {}), now,
                    profile_id, user_id,
                ),
            )
        else:
            connection.execute(
                """
                INSERT INTO student_profiles (
                    id, user_id, name, email, education, interests,
                    career_stage, profile_source, candidate_profile_json,
                    analysis_json, resume_metadata_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile_id, user_id, name.strip(), user["email"],
                    education, interests, career_stage, profile_source,
                    _json(candidate_profile), _json(analysis),
                    _json(resume_metadata or {}), now, now,
                ),
            )

        if resume_bytes:
            Path(stored_location).write_bytes(resume_bytes)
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
                    profile_id,
                    _json(skill.get("extracted_skills", [])),
                    _json([canonical] if canonical else []),
                    "resume",
                    skill.get("proficiency"),
                ),
            )
        for skill in candidate_profile.get("manual_skills", []):
            connection.execute(
                """
                INSERT INTO student_skills (
                    profile_id, raw_skills_json, canonical_skills_json,
                    skill_category, proficiency
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    profile_id, _json([skill]), _json([skill]), "manual", None,
                ),
            )

        save_career_analysis(connection, profile_id, analysis, now)

    profile = get_profile(profile_id, user_id)
    if profile is None:
        raise RuntimeError("The career profile could not be loaded after saving.")
    return profile


def _loads(value, default):
    if not value:
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


def update_profile_details(
    profile_id: str,
    user_id: str,
    name: str,
    education: str,
    interests: str,
    career_stage: str,
) -> dict:
    now = _now()
    with _connect() as connection:
        cursor = connection.execute(
            """
            UPDATE student_profiles
            SET name = ?, education = ?, interests = ?,
                career_stage = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (name.strip(), education, interests, career_stage, now, profile_id, user_id),
        )
    if cursor.rowcount == 0:
        raise ValueError("Profile no longer exists or is not owned by this account.")
    profile = get_profile(profile_id, user_id)
    if profile is None:
        raise ValueError("Profile no longer exists.")
    return profile


def update_profile_analysis(
    profile_id: str,
    user_id: str,
    profile_source: str,
    candidate_profile: dict,
    analysis: dict,
    resume_bytes: bytes | None,
    original_filename: str,
    resume_metadata: dict | None,
) -> dict:
    now = _now()
    stored_location = ""
    if resume_bytes:
        suffix = Path(original_filename).suffix.lower() or ".pdf"
        stored_location = str(RESUME_DIRECTORY / f"{profile_id}{suffix}")

    with _connect() as connection:
        cursor = connection.execute(
            """
            UPDATE student_profiles
            SET profile_source = ?, candidate_profile_json = ?, analysis_json = ?,
                resume_metadata_json = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                profile_source, _json(candidate_profile), _json(analysis),
                _json(resume_metadata or {}), now, profile_id, user_id,
            ),
        )
        if cursor.rowcount == 0:
            raise ValueError("Profile no longer exists or is not owned by this account.")
        if resume_bytes:
            Path(stored_location).write_bytes(resume_bytes)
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

    profile = get_profile(profile_id, user_id)
    if profile is None:
        raise ValueError("Profile no longer exists.")
    return profile


def delete_profile(profile_id: str, user_id: str) -> None:
    with _connect() as connection:
        cursor = connection.execute(
            "DELETE FROM student_profiles WHERE id = ? AND user_id = ?",
            (profile_id, user_id),
        )
    if cursor.rowcount == 0:
        raise ValueError("Profile no longer exists or is not owned by this account.")
    for resume_path in RESUME_DIRECTORY.glob(f"{profile_id}.*"):
        resume_path.unlink(missing_ok=True)
