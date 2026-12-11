from pathlib import Path

from streamlit.testing.v1 import AppTest

import services.profile_store as profile_store


def test_registration_login_logout_and_password_cleanup(tmp_path, monkeypatch):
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
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=30).run()

    assert not app.exception
    assert all(item.label != "Theme" for item in app.selectbox)

    app.button(key="switch_to_register").click().run()
    app.text_input(key="auth_register_name").set_value("Demo Student")
    app.text_input(key="auth_register_email").set_value("demo@example.com")
    app.text_input(key="auth_register_password").set_value("StrongPassword123")
    app.text_input(key="auth_register_confirm_password").set_value(
        "DifferentPassword123"
    )
    app.button(key="FormSubmitter:register_account_form-Create Account").click().run()

    assert not app.session_state.get("authenticated_user_id")
    assert any("do not match" in item.value for item in app.error)
    assert not app.session_state.get("auth_register_password")
    assert not app.session_state.get("auth_register_confirm_password")

    app.text_input(key="auth_register_password").set_value("StrongPassword123")
    app.text_input(key="auth_register_confirm_password").set_value(
        "StrongPassword123"
    )
    app.button(key="FormSubmitter:register_account_form-Create Account").click().run()
    user_id = app.session_state.get("authenticated_user_id")
    assert user_id
    assert app.session_state.get("active_page") == "My Profile"
    assert not app.session_state.get("auth_register_password")
    assert not app.session_state.get("auth_register_confirm_password")

    app.button(key="account_logout").click().run()
    assert not app.session_state.get("authenticated_user_id")
    app.text_input(key="auth_login_email").set_value("demo@example.com")
    app.text_input(key="auth_login_password").set_value("WrongPassword123")
    app.button(key="FormSubmitter:login_account_form-Login").click().run()
    assert not app.session_state.get("authenticated_user_id")
    assert any("Invalid email or password" in item.value for item in app.error)
    assert not app.session_state.get("auth_login_password")

    app.text_input(key="auth_login_password").set_value("StrongPassword123")
    app.button(key="FormSubmitter:login_account_form-Login").click().run()
    assert app.session_state.get("authenticated_user_id") == user_id
    assert not app.session_state.get("auth_login_password")
    assert not app.exception
