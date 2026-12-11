from __future__ import annotations

import re

from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from services.profile_store import (
    create_user_account,
    get_user_auth_record,
    get_user_by_id,
    update_user_password_hash,
)


_PASSWORD_HASHER = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=2,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)
_EMAIL_PATTERN = re.compile(
    r"^[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?"
    r"(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$",
    re.IGNORECASE,
)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def validate_email(email: str) -> str:
    normalized = normalize_email(email)
    if len(normalized) > 254 or not _EMAIL_PATTERN.fullmatch(normalized):
        raise ValueError("Enter a valid email address.")
    return normalized


def validate_password(password: str) -> None:
    if len(password) < 6:
        raise ValueError("Use a password with at least 6 characters.")
    if not any(character.isalpha() for character in password):
        raise ValueError("Your password must include at least one letter.")
    if not any(character.isdigit() for character in password):
        raise ValueError("Your password must include at least one number.")


def register_user(name: str, email: str, password: str) -> dict:
    clean_name = name.strip()
    if not clean_name or len(clean_name) > 120:
        raise ValueError("Enter your name (up to 120 characters).")

    normalized_email = validate_email(email)
    validate_password(password)
    password_hash = _PASSWORD_HASHER.hash(password)
    return create_user_account(clean_name, normalized_email, password_hash)


def authenticate_user(email: str, password: str) -> dict | None:
    try:
        normalized_email = validate_email(email)
    except ValueError:
        return None

    account = get_user_auth_record(normalized_email)
    if account is None:
        return None

    try:
        _PASSWORD_HASHER.verify(account["password_hash"], password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return None

    if _PASSWORD_HASHER.check_needs_rehash(account["password_hash"]):
        update_user_password_hash(
            account["id"],
            _PASSWORD_HASHER.hash(password),
        )

    return get_user_by_id(account["id"])
