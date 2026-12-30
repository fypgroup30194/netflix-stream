import re
import bcrypt
from database import connect

def valid_email(email):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email or ""))

def register_user(name, email, password):
    name = (name or "").strip()
    email = (email or "").strip().lower()
    if len(name) < 2:
        return False, "Please enter a name with at least 2 characters."
    if not valid_email(email):
        return False, "Please enter a valid email address."
    if len(password or "") < 8:
        return False, "Password must contain at least 8 characters."
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    try:
        with connect() as db:
            cur = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)", (name,email,pw_hash))
            db.execute("INSERT INTO preferences(user_id) VALUES(?)", (cur.lastrowid,))
        return True, "Account created. You can now sign in."
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return False, "This email is already registered."
        return False, "Could not create account. Please try again."

def authenticate_user(email, password):
    email = (email or "").strip().lower()
    with connect() as db:
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not user:
        return None
    try:
        valid = bcrypt.checkpw((password or "").encode(), user["password_hash"].encode())
    except ValueError:
        valid = False
    if not valid:
        return None
    return {"id": user["id"], "name": user["name"], "email": user["email"], "role": user["role"]}
