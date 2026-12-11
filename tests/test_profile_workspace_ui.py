from pathlib import Path
from io import BytesIO

from docx import Document
from streamlit.testing.v1 import AppTest

import services.auth as auth
import services.profile_store as profile_store


def test_profile_workspace_creates_and_edits_one_profile(tmp_path, monkeypatch):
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
    user = auth.register_user(
        "Profile Owner",
        "owner@example.com",
        "StrongPassword123",
    )
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=45)
    app.session_state["authenticated_user_id"] = user["id"]
    app.session_state["authenticated_user_email"] = user["email"]
    app.run()
    app.button(key="sidebar_nav_1").click().run()

    labels = [button.label for button in app.button]
    assert "Create New Profile" not in labels
    assert "Your Saved Profiles" not in labels
    assert "Manage Active Profile" not in labels
    assert "Access This Profile" not in labels
    assert not app.exception

    app.text_input(key="profile_editor_name").set_value("Profile Owner")
    app.text_area(key="profile_editor_manual_skills").set_value("Python, SQL")
    assert app.radio(key="profile_input_method").value == "Manual Entry"
    assert len(app.file_uploader) == 0
    app.radio(key="profile_input_method").set_value("Upload Resume").run()
    assert len(app.text_area) == 0
    assert len(app.file_uploader) == 1
    app.radio(key="profile_input_method").set_value("Manual Entry").run()
    assert app.text_area(key="profile_editor_manual_skills").value == "Python, SQL"
    app.button(key="save_profile_changes").click().run()
    saved = profile_store.get_profile_for_user(user["id"])
    assert saved is not None
    profile_id = saved["id"]
    assert saved["analysis"]["skills"] == ["python", "sql"]

    app.text_area(key="profile_editor_manual_skills").set_value("Python")
    app.button(key="save_profile_changes").click().run()
    updated = profile_store.get_profile_for_user(user["id"])
    assert updated["id"] == profile_id
    assert updated["analysis"]["skills"] == ["python"]
    with profile_store._connect() as connection:
        profile_count = connection.execute(
            "SELECT COUNT(*) FROM student_profiles WHERE user_id = ?",
            (user["id"],),
        ).fetchone()[0]
    assert profile_count == 1
    assert not app.exception

    app.button(key="account_logout").click().run()
    app.text_input(key="auth_login_email").set_value(user["email"])
    app.text_input(key="auth_login_password").set_value("StrongPassword123")
    app.button(key="FormSubmitter:login_account_form-Login").click().run()
    assert app.session_state.get("active_profile_id") == profile_id
    assert app.session_state.get("career_analysis", {}).get("skills") == ["python"]
    assert not app.exception


def test_resume_replacement_preserves_manual_skills(tmp_path, monkeypatch):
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
    user = auth.register_user(
        "Resume Owner",
        "resume@example.com",
        "StrongPassword123",
    )
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=60)
    app.session_state["authenticated_user_id"] = user["id"]
    app.session_state["authenticated_user_email"] = user["email"]
    app.run()
    app.button(key="sidebar_nav_1").click().run()
    app.text_area(key="profile_editor_manual_skills").set_value("Java")
    app.button(key="save_profile_changes").click().run()
    profile_before = profile_store.get_profile_for_user(user["id"])
    profile_id = profile_before["id"]
    app.radio(key="profile_input_method").set_value("Upload Resume").run()
    assert len(app.text_area) == 0

    document = Document()
    document.add_paragraph("TECHNICAL SKILLS")
    document.add_paragraph("Python, SQL")
    resume_buffer = BytesIO()
    document.save(resume_buffer)
    app.file_uploader(key="profile_resume_upload").set_value(
        (
            "updated_resume.docx",
            resume_buffer.getvalue(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    ).run()
    app.button(key="process_profile_resume").click().run()

    saved = profile_store.get_profile_for_user(user["id"])
    assert saved["id"] == profile_id
    assert saved["candidate_profile"]["manual_skills"] == ["java"]
    assert set(saved["analysis"]["skills"]) == {"java", "python", "sql"}
    assert saved["resume_information"][0]["original_filename"] == "updated_resume.docx"
    assert not app.exception
