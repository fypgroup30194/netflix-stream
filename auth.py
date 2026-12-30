"""Password hashing and server-side sessions. Only a SHA-256 of each session token is stored."""
import hashlib
import os
import re
import secrets
import sqlite3
import time

import bcrypt

import database as db

SESSION_SECONDS = 7 * 24 * 3600
THEMES = ("dark", "dim", "light")
LANGUAGES = ("Any", "English", "Hindi", "Korean", "Turkish", "Spanish", "French", "German", "Japanese", "Indonesian")


class AuthError(ValueError):
    pass


def check_password_rules(password: str):
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise AuthError("Use at least 8 characters with a letter and a number.")
    if len(password.encode()) > 72:
        raise AuthError("Password is too long (72 bytes maximum).")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    data = password.encode()
    return len(data) <= 72 and bcrypt.checkpw(data, hashed.encode())


def register(name: str, email: str, password: str, is_admin=False) -> int:
    name, email = name.strip(), email.strip().lower()
    if not 1 <= len(name) <= 60:
        raise AuthError("Enter your name (60 characters maximum).")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise AuthError("Enter a valid email address.")
    check_password_rules(password)
    try:
        with db.connect() as con:
            uid = con.execute("INSERT INTO users(name,email,password_hash,is_admin) VALUES(?,?,?,?)",
                              (name, email, hash_password(password), int(is_admin))).lastrowid
            con.execute("INSERT INTO user_preferences(user_id) VALUES(?)", (uid,))
        return uid
    except sqlite3.IntegrityError:
        raise AuthError("An account with that email already exists.")


def authenticate(email: str, password: str) -> dict:
    email = email.strip().lower()
    since = int(time.time()) - 900
    if db.one("SELECT COUNT(*) n FROM login_attempts WHERE email=? AND at>?", (email, since))["n"] >= 5:
        raise AuthError("Too many attempts. Try again in 15 minutes.")
    user = db.one("SELECT * FROM users WHERE email=? AND is_active=1", (email,))
    if not user or not verify_password(password, user["password_hash"]):
        db.run("INSERT INTO login_attempts VALUES(?,?)", (email, int(time.time())))
        raise AuthError("Wrong email or password.")
    db.run("DELETE FROM login_attempts WHERE email=?", (email,))
    return user


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    db.run("DELETE FROM sessions WHERE expires_at<?", (int(time.time()),))
    db.run("INSERT INTO sessions VALUES(?,?,?,?)",
           (_digest(token), user_id, secrets.token_urlsafe(24), int(time.time()) + SESSION_SECONDS))
    return token


def session_user(token):
    """Return the signed-in user (with preferences and CSRF token) or None."""
    if not token:
        return None
    return db.one(
        """SELECT u.id,u.name,u.email,u.is_admin,p.theme,p.language,s.csrf FROM sessions s
           JOIN users u ON u.id=s.user_id JOIN user_preferences p ON p.user_id=u.id
           WHERE s.token_hash=? AND s.expires_at>? AND u.is_active=1""",
        (_digest(token), int(time.time())))


def destroy_session(token):
    if token:
        db.run("DELETE FROM sessions WHERE token_hash=?", (_digest(token),))


def update_account(user_id, name, theme, language, current="", new=""):
    name = name.strip()
    if not 1 <= len(name) <= 60 or theme not in THEMES or language not in LANGUAGES:
        raise AuthError("Check the values and try again.")
    if new:
        stored = db.one("SELECT password_hash FROM users WHERE id=?", (user_id,))["password_hash"]
        if not verify_password(current, stored):
            raise AuthError("Current password is wrong.")
        check_password_rules(new)
    with db.connect() as con:
        con.execute("UPDATE users SET name=? WHERE id=?", (name, user_id))
        con.execute("UPDATE user_preferences SET theme=?,language=? WHERE user_id=?", (theme, language, user_id))
        if new:
            con.execute("UPDATE users SET password_hash=? WHERE id=?", (hash_password(new), user_id))
            con.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))  # sign out everywhere


def bootstrap_admin():
    """Create the first admin from environment variables or Streamlit secrets."""
    email, password = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
    if not (email and password) or db.one("SELECT 1 FROM users WHERE email=?", (email.strip().lower(),)):
        return  # an existing account is never silently promoted or changed
    register("Administrator", email, password, is_admin=True)
