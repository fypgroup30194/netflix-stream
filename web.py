"""Server-rendered pages that issue and clear cookies (Streamlit itself cannot send Set-Cookie)."""
import html
import os
import secrets

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route

import auth
import database as db

BRAND = "CineRed"
SESSION, CSRF, THEME, LANG = "cr_session", "cr_csrf", "cr_theme", "cr_lang"

PAGE_CSS = """
body{margin:0;min-height:100vh;display:grid;place-items:center;font-family:Inter,system-ui,sans-serif;color:#fff;
 background:radial-gradient(circle at 20% 0,#5b0a10,#0b0b0b 55%)}
main{width:min(92vw,400px);background:#141414ee;padding:36px;border-radius:12px;margin:24px 0}
h1{color:#e50914;letter-spacing:1px;margin:0 0 4px}h2{margin:18px 0 8px;font-size:1.1rem}
label{display:block;margin:12px 0 4px;color:#bbb;font-size:.9rem}
input,select{width:100%;box-sizing:border-box;padding:12px;border-radius:6px;border:1px solid #333;background:#222;color:#fff}
button{width:100%;margin-top:18px;padding:12px;border:0;border-radius:6px;background:#e50914;color:#fff;font-weight:700;cursor:pointer}
a{color:#fff}.msg{background:#3a1114;padding:10px;border-radius:6px}
"""


def secure(request: Request) -> bool:
    if os.getenv("COOKIE_SECURE"):
        return os.getenv("COOKIE_SECURE") == "1"
    return request.headers.get("x-forwarded-proto", request.url.scheme).startswith("https")


def set_cookie(response, request, key, value, max_age=auth.SESSION_SECONDS):
    response.set_cookie(key, value, max_age=max_age, path="/", httponly=True, secure=secure(request), samesite="lax")


def page(request, title, body, message="", csrf=None, status=200):
    token = csrf or request.cookies.get(CSRF) or secrets.token_urlsafe(24)
    note = f'<p class="msg" role="alert">{html.escape(message)}</p>' if message else ""
    response = HTMLResponse(
        f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{title} - {BRAND}</title><style>{PAGE_CSS}</style><main><h1>{BRAND.upper()}</h1>"
        f"<h2>{title}</h2>{note}{body.replace('__CSRF__', html.escape(token))}</main></html>",
        status_code=status, headers={"Cache-Control": "no-store", "X-Frame-Options": "SAMEORIGIN"})
    if not csrf:
        set_cookie(response, request, CSRF, token)
    return response


def csrf_ok(request, form, expected=None):
    sent = str(form.get("csrf", ""))
    expected = expected or request.cookies.get(CSRF, "")
    return bool(expected) and secrets.compare_digest(sent.encode(), expected.encode())


HIDDEN = '<input type="hidden" name="csrf" value="__CSRF__">'


def field(label, name, kind="text", value=""):
    return (f'<label for="{name}">{label}</label>'
            f'<input id="{name}" name="{name}" type="{kind}" value="{html.escape(value)}" required>')


def login_form():
    return (f'<form method="post" action="login">{HIDDEN}{field("Email", "email", "email")}'
            f'{field("Password", "password", "password")}<button>Sign in</button></form>'
            '<p>New here? <a href="register">Create an account</a></p>')


def register_form():
    return (f'<form method="post" action="register">{HIDDEN}{field("Name", "name")}{field("Email", "email", "email")}'
            f'{field("Password (8+ characters, letters and numbers)", "password", "password")}'
            '<button>Create account</button></form><p>Have an account? <a href="login">Sign in</a></p>')


def signed_in(request, user_id):
    """Start a fresh session and issue the cookies."""
    auth.destroy_session(request.cookies.get(SESSION))
    prefs = db.one("SELECT theme,language FROM user_preferences WHERE user_id=?", (user_id,))
    response = RedirectResponse("../", status_code=303)
    set_cookie(response, request, SESSION, auth.create_session(user_id))
    set_cookie(response, request, THEME, prefs["theme"], 31536000)
    set_cookie(response, request, LANG, prefs["language"], 31536000)
    return response


async def login(request: Request):
    if request.method == "GET":
        return page(request, "Sign in", login_form())
    form = await request.form()
    if not csrf_ok(request, form):
        return page(request, "Sign in", login_form(), "Your form expired. Please try again.", status=403)
    try:
        user = await run_in_threadpool(auth.authenticate, str(form.get("email", "")), str(form.get("password", "")))
    except auth.AuthError as error:
        return page(request, "Sign in", login_form(), str(error), status=401)
    return signed_in(request, user["id"])


async def register(request: Request):
    if request.method == "GET":
        return page(request, "Create account", register_form())
    form = await request.form()
    if not csrf_ok(request, form):
        return page(request, "Create account", register_form(), "Your form expired. Please try again.", status=403)
    try:
        uid = await run_in_threadpool(auth.register, str(form.get("name", "")), str(form.get("email", "")),
                                      str(form.get("password", "")))
    except auth.AuthError as error:
        return page(request, "Create account", register_form(), str(error), status=400)
    return signed_in(request, uid)


def account_body(user):
    def options(values, current):
        return "".join(f'<option{" selected" if v == current else ""}>{v}</option>' for v in values)

    return (
        f'<p>{html.escape(user["email"])}</p><form method="post" action="account">{HIDDEN}'
        f'{field("Name", "name", value=user["name"])}'
        f'<label for="theme">Theme</label><select id="theme" name="theme">{options(auth.THEMES, user["theme"])}</select>'
        f'<label for="language">Preferred content language</label>'
        f'<select id="language" name="language">{options(auth.LANGUAGES, user["language"])}</select>'
        '<label for="new_password">New password (optional)</label><input id="new_password" name="new_password" type="password">'
        '<label for="current_password">Current password (needed to change it)</label>'
        '<input id="current_password" name="current_password" type="password"><button>Save changes</button></form>'
        f'<form method="post" action="logout">{HIDDEN}<button>Sign out</button></form><p><a href="../">Back to browsing</a></p>')


def save_account(user, form, token):
    name = str(form.get("name", "")).strip()
    theme, language = str(form.get("theme")), str(form.get("language"))
    if not 1 <= len(name) <= 60 or theme not in auth.THEMES or language not in auth.LANGUAGES:
        raise auth.AuthError("Check the values and try again.")
    new = str(form.get("new_password", ""))
    if new:
        stored = db.one("SELECT password_hash FROM users WHERE id=?", (user["id"],))["password_hash"]
        if not auth.verify_password(str(form.get("current_password", "")), stored):
            raise auth.AuthError("Current password is wrong.")
        auth.check_password_rules(new)
    with db.connect() as con:
        con.execute("UPDATE users SET name=? WHERE id=?", (name, user["id"]))
        con.execute("UPDATE user_preferences SET theme=?,language=? WHERE user_id=?", (theme, language, user["id"]))
        if new:
            con.execute("UPDATE users SET password_hash=? WHERE id=?", (auth.hash_password(new), user["id"]))
            con.execute("DELETE FROM sessions WHERE user_id=?", (user["id"],))  # sign out everywhere


async def account(request: Request):
    token = request.cookies.get(SESSION)
    user = auth.session_user(token)
    if not user:
        return RedirectResponse("login", status_code=303)
    message = ""
    if request.method == "POST":
        form = await request.form()
        if not csrf_ok(request, form, user["csrf"]):
            return page(request, "Your account", account_body(user), "Form expired.", user["csrf"], 403)
        try:
            await run_in_threadpool(save_account, user, form, token)
        except auth.AuthError as error:
            return page(request, "Your account", account_body(user), str(error), user["csrf"], 400)
        if form.get("new_password"):
            return signed_in(request, user["id"])
        user, message = auth.session_user(token), "Saved."
    response = page(request, "Your account", account_body(user), message, user["csrf"])
    set_cookie(response, request, THEME, user["theme"], 31536000)
    set_cookie(response, request, LANG, user["language"], 31536000)
    return response


async def logout(request: Request):
    token = request.cookies.get(SESSION)
    user = auth.session_user(token)
    form = await request.form()
    if user and not csrf_ok(request, form, user["csrf"]):
        return page(request, "Sign out", "", "Form expired.", user["csrf"], 403)
    auth.destroy_session(token)
    response = RedirectResponse("login", status_code=303)
    response.delete_cookie(SESSION, path="/", httponly=True, secure=secure(request), samesite="lax")
    return response


routes = [
    Route("/auth/login", login, methods=["GET", "POST"]),
    Route("/auth/register", register, methods=["GET", "POST"]),
    Route("/auth/account", account, methods=["GET", "POST"]),
    Route("/auth/logout", logout, methods=["POST"]),
]
