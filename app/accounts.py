"""Accounts: how emails are compared, and how passwords, setup codes and tokens are kept.

No HTTP here: the first-admin command and the routes share these.
"""

import hashlib
import re
import secrets
import threading
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from zxcvbn import zxcvbn

from . import db

SETUP_CODE_LIFE = timedelta(days=7)
# Argon2id with OWASP's settings: 19 MiB, 2 passes, 1 lane. Each stored hash carries its settings.
HASHER = PasswordHasher(time_cost=2, memory_cost=19 * 1024, parallelism=1)
NOBODY = HASHER.hash(secrets.token_urlsafe(32))  # what is checked when there is no password to check
SCORE_NEEDED = 4  # zxcvbn's top score
SCORED = 40  # only this much of a password is scored: longer text can take seconds
SCORING = threading.Lock()  # zxcvbn keeps the personal words in one place for the whole process


def email_key(email: str) -> str:
    """One spelling of an email: how it is looked up, kept unique and counted."""
    return email.strip().casefold()


def digest(secret: str) -> str:
    """How a token or a setup code is stored. Both are long and random, so one SHA-256 is enough."""
    return hashlib.sha256(secret.encode()).hexdigest()


def new_token() -> str:
    return secrets.token_urlsafe(32)  # 256 bits


def hard_to_guess(password: str, email: str, name: str) -> bool:
    """Whether a new password gets the score needed, given the person's own words."""
    words = [email, name]
    for text in (name, email.partition("@")[0]):
        words += filter(None, re.split(r"[\W_]+", text))  # at all that is not a letter or a digit
    try:
        with SCORING:
            return zxcvbn(password[:SCORED], user_inputs=words)["score"] >= SCORE_NEEDED
    except Exception:  # what the library cannot score (an empty text, say) counts as too easy
        return False


def password_matches(stored: str, password: str) -> bool:
    try:
        return HASHER.verify(stored, password)
    except VerifyMismatchError:
        return False


def give_setup_code(cursor, account_id):
    """A new one-time code, replacing any earlier one. Returns the account and the code."""
    code = secrets.token_urlsafe(16)  # 128 bits
    account = db.update(
        cursor, "accounts", account_id,
        setup_code_hash=digest(code), setup_code_expires_at=db.now() + SETUP_CODE_LIFE,
    )
    return account, code


def create(cursor, company_id, email, name, admin, created_by):
    """The new account and its setup code, or None when the email is taken."""
    account = db.one(
        cursor,
        "INSERT INTO accounts (company_id, email, email_key, name, admin, created_by, created_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (email_key) DO NOTHING RETURNING id",
        company_id, email, email_key(email), name, admin, created_by, db.now(),
    )
    return account and give_setup_code(cursor, account["id"])
