"""Streamlit interface. The session token stays on the server and is re-validated on every run."""
import base64
import html
import io
import logging
import os
from urllib.parse import quote_plus, urlparse

import requests
import streamlit as st
from PIL import Image

import auth
import database as db
import tmdb_import

log = logging.getLogger("cinered")
THEME_VARS = {"dark": ("#0b0b0b", "#181818", "#ffffff"), "dim": ("#15181e", "#222733", "#eef0f4"),
              "light": ("#f5f5f5", "#ffffff", "#141414")}
PAGE_SIZE = 24
ROWS_AT_FIRST = 5


def go(view, title=None):
    """Change page without reloading the browser, so the session is kept."""
    st.session_state.view, st.session_state.title = view, title


def esc(value):
    return html.escape(str(value or ""), quote=True)


def safe_url(url):
    """Allow https links and images stored in our own database."""
    if not url:
        return None
    if url.startswith("db:"):
        row = db.one("SELECT mime,data FROM images WHERE id=?", (url[3:],))
        return f"data:{row['mime']};base64,{base64.b64encode(row['data']).decode()}" if row else None
    return url if urlparse(url).scheme == "https" else None


def poster_box(t):
    # The text fallback sits underneath; an image that fails to load (empty alt) leaves it visible.
    src = safe_url(t["poster_url"])
    img = f'<img src="{esc(src)}" alt="" loading="lazy">' if src else ""
    return f'<div class="poster"><div class="fallback"><b>{esc(t["title"])}</b><span>{t["year"] or ""}</span></div>{img}</div>'


def card(t, key, rank=None, progress=None):
    with st.container(key=f"card-{key}", width=170):
        number = f'<em class="rank">{rank}</em>' if rank else ""
        bar = f'<i class="bar"><i style="width:{int(progress)}%"></i></i>' if progress is not None else ""
        rating = f"★ {t['rating']:.1f} · " if t["rating"] else ""
        st.html(f'<div class="card">{number}{poster_box(t)}{bar}<div class="meta"><small>{rating}{t["year"] or ""}</small></div></div>')
        st.button(t["title"], key=f"open-{key}", on_click=go, args=("title", t["id"]), width="stretch")


def row(label, items, ranked=False, progress=False):
    if items:
        st.html(f'<h3 class="row-title">{esc(label)}</h3>')
        slug = "".join(c for c in label.lower() if c.isalnum())
        with st.container(key=f"rail-{slug}", horizontal=True):
            for i, t in enumerate(items, 1):
                card(t, f"{slug}-{t['id']}", i if ranked else None, t.get("progress") if progress else None)


def grid(items, key):
    if not items:
        st.info("Nothing here yet.")
        return
    with st.container(key=f"grid-{key}", horizontal=True):
        for t in items:
            card(t, f"{key}-{t['id']}")


def paginate(items, key):
    pages = max(1, (len(items) + PAGE_SIZE - 1) // PAGE_SIZE)
    number = st.number_input(f"Page (of {pages})", 1, pages, key=f"page-{key}") if pages > 1 else 1
    grid(items[(number - 1) * PAGE_SIZE: number * PAGE_SIZE], key)


def inject_css(theme):
    bg, panel, fg = THEME_VARS[theme]
    css = (db.ROOT / "styles.css").read_text()
    st.html(f"<style>:root{{--bg:{bg};--panel:{panel};--fg:{fg}}}{css}</style>")


def navbar(user):
    links = [("Home", "home"), ("Series", "series"), ("Movies", "movies"), ("Search", "search"),
             ("My List", "mylist"), ("History", "history"), ("Account", "account")]
    if user["is_admin"]:
        links.append(("Admin", "admin"))
    with st.container(key="nav", horizontal=True, vertical_alignment="center"):
        st.html('<span class="brand">CINERED</span>', width="content")
        for name, view in links:
            st.button(name, key=f"nav-{view}", on_click=go, args=(view,), type="tertiary")


def start_session(user_id):
    st.session_state.clear()
    st.session_state.token = auth.create_session(user_id)


def sign_out():
    auth.destroy_session(st.session_state.get("token"))
    st.session_state.clear()


def welcome():
    st.html('<section class="hero landing"><div><h1>Films and series, one watchlist.</h1>'
            '<p>Browse the catalogue, save titles and pick up where you left off.</p></div></section>')
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        sign_in, sign_up = st.tabs(["Sign in", "Create account"])
        with sign_in, st.form("login"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Sign in"):
                try:
                    start_session(auth.authenticate(email, password)["id"])
                    st.rerun()
                except auth.AuthError as error:
                    st.error(str(error))
        with sign_up, st.form("register"):
            name = st.text_input("Name")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password (8+ characters, letters and numbers)", type="password")
            if st.form_submit_button("Create account"):
                try:
                    start_session(auth.register(name, new_email, new_password))
                    st.rerun()
                except auth.AuthError as error:
                    st.error(str(error))


def account(user):
    st.subheader("Your account")
    st.text(user["email"])
    with st.form("account"):
        name = st.text_input("Name", user["name"])
        theme = st.selectbox("Theme", auth.THEMES, auth.THEMES.index(user["theme"]))
        language = st.selectbox("Preferred content language", auth.LANGUAGES, auth.LANGUAGES.index(user["language"]))
        current = st.text_input("Current password (only to change it)", type="password")
        new = st.text_input("New password (optional)", type="password")
        if st.form_submit_button("Save changes"):
            try:
                auth.update_account(user["id"], name, theme, language, current, new)
                if new:
                    start_session(user["id"])  # other sessions were signed out
                st.rerun()
            except auth.AuthError as error:
                st.error(str(error))
    st.button("Sign out", on_click=sign_out)


def recommendations(user, limit=12):
    seen = db.rows("""SELECT t.genres,t.id FROM titles t WHERE t.id IN
        (SELECT title_id FROM watchlist WHERE user_id=? UNION SELECT title_id FROM viewing_history WHERE user_id=?)""",
                   (user["id"], user["id"]))
    liked = [g for s in seen for g in s["genres"].split(",")]
    used = {s["id"] for s in seen}
    candidates = [t for t in db.rows("SELECT * FROM titles") if t["id"] not in used]

    def score(t):
        return (sum(liked.count(g) for g in t["genres"].split(",")) + 3 * (t["language"] == user["language"]),
                t["rating"] or 0, t["year"] or 0)

    return sorted(candidates, key=score, reverse=True)[:limit]


def library(user, table, limit=100):
    order = "added_at" if table == "watchlist" else "updated_at"
    extra = ",x.progress" if table == "viewing_history" else ""
    return db.rows(f"SELECT t.*{extra} FROM {table} x JOIN titles t ON t.id=x.title_id WHERE x.user_id=? "
                   f"ORDER BY x.{order} DESC, x.rowid DESC LIMIT ?", (user["id"], limit))


def home(user):
    hero = db.one("SELECT * FROM titles ORDER BY featured DESC, backdrop_url IS NULL, rating DESC, year DESC LIMIT 1")
    if hero:
        background = safe_url(hero["backdrop_url"])
        style = f"background-image:linear-gradient(90deg,#000d,#0003),url('{esc(background)}')" if background else ""
        st.html(f'<section class="hero" style="{style}"><div><h1>{esc(hero["title"])}</h1><p>{esc(hero["description"])}</p></div></section>')
        st.button("More info", key="hero-more", type="primary", on_click=go, args=("title", hero["id"]))
    watching = [t for t in library(user, "viewing_history") if 0 < t["progress"] < 100]
    row("Continue Watching", watching, progress=True)
    row("Recommended for you", recommendations(user))
    activity = """SELECT t.*, (SELECT COUNT(*) FROM viewing_history v WHERE v.title_id=t.id {since}) a,
                  (SELECT COUNT(*) FROM watchlist w WHERE w.title_id=t.id) b FROM titles t
                  ORDER BY a DESC, b DESC, t.featured DESC, t.rating DESC, t.year DESC LIMIT ?"""
    row("Trending Now", db.rows(activity.format(since="AND v.updated_at > datetime('now','-7 day')"), (12,)))
    row("Top 10 Today", db.rows(activity.format(since="AND v.updated_at > datetime('now','-1 day')"), (10,)), ranked=True)
    row("Popular on CineRed", db.rows(activity.format(since=""), (12,)))
    row("New & Popular", db.rows("SELECT * FROM titles ORDER BY year DESC, rating DESC LIMIT 12"))
    row("Recently Added", db.rows("SELECT * FROM titles ORDER BY added_at DESC, id DESC LIMIT 12"))
    categories = db.rows("SELECT * FROM categories ORDER BY position,name")
    shown = st.session_state.get("rows", ROWS_AT_FIRST)
    for category in categories[:shown]:
        row(category["name"], db.rows(
            "SELECT t.* FROM titles t JOIN title_categories c ON c.title_id=t.id WHERE c.category_id=? "
            "ORDER BY t.rating DESC, t.year DESC LIMIT 12", (category["id"],)))
    if shown < len(categories):
        st.button("Show more categories", on_click=lambda: st.session_state.update(rows=shown + 5))


def browse(kind=None):
    st.subheader({"movie": "Movies", "series": "Series", None: "Search"}[kind])
    a, b, c = st.columns([2, 1, 1])
    query = a.text_input("Title contains")
    genres = sorted({g for r in db.rows("SELECT genres FROM titles") for g in r["genres"].split(",") if g})
    genre = b.selectbox("Genre", ["All"] + genres)
    language = c.selectbox("Language", ["All"] + [r["language"] for r in db.rows("SELECT DISTINCT language FROM titles ORDER BY 1")])
    sql, args = "SELECT * FROM titles WHERE instr(lower(title), lower(?))>0 OR ?=''", [query, query]
    sql = f"SELECT * FROM ({sql}) WHERE 1=1"
    if kind:
        sql, args = sql + " AND content_type=?", args + [kind]
    if genre != "All":
        sql, args = sql + " AND instr(','||genres||',', ?)>0", args + [f",{genre},"]
    if language != "All":
        sql, args = sql + " AND language=?", args + [language]
    paginate(db.rows(sql + " ORDER BY title", args), kind or "search")


def detail(user, title_id):
    t = db.one("SELECT * FROM titles WHERE id=?", (title_id,))
    if not t:
        st.warning("That title was not found.")
        return
    background = safe_url(t["backdrop_url"])
    style = f"background-image:linear-gradient(0deg,var(--bg),#0006),url('{esc(background)}')" if background else ""
    length = (f"{t['seasons_count']} season(s)" if t["seasons_count"] else
              f"{t['duration_min']} min" if t["duration_min"] else "")
    facts = " · ".join(filter(None, [str(t["year"] or ""), f"★ {t['rating']:.1f} (TMDB)" if t["rating"] else "",
                                     t["content_type"].title(), t["language"], length, t["genres"].replace(",", ", ")]))
    credits = "".join(f"<p><b>{k}:</b> {esc(v)}</p>" for k, v in
                      (("Director / creator", t["director"]), ("Cast", t["cast_names"])) if v)
    st.html(f'<section class="hero detail" style="{style}">{poster_box(t)}<div><h1>{esc(t["title"])}</h1>'
            f"<p>{esc(facts)}</p><p>{esc(t['description'])}</p>{credits}</div></section>")

    key = (user["id"], t["id"])
    saved = db.one("SELECT 1 FROM watchlist WHERE user_id=? AND title_id=?", key)
    history = db.one("SELECT progress FROM viewing_history WHERE user_id=? AND title_id=?", key)
    a, b, _ = st.columns([1, 1, 3])
    if a.button("✓ In My List (remove)" if saved else "+ Add to My List"):
        db.run("DELETE FROM watchlist WHERE user_id=? AND title_id=?" if saved
               else "INSERT OR IGNORE INTO watchlist(user_id,title_id) VALUES(?,?)", key)
        st.rerun()
    upsert = ("INSERT INTO viewing_history(user_id,title_id,progress) VALUES(?,?,?) ON CONFLICT(user_id,title_id) "
              "DO UPDATE SET progress=excluded.progress, updated_at=CURRENT_TIMESTAMP")
    if b.button("Mark as watched"):
        db.run(upsert, (*key, 100))
        st.rerun()
    with st.form(f"progress-{t['id']}"):
        value = st.slider("My progress (%)", 0, 100, history["progress"] if history else 0, 5)
        if st.form_submit_button("Save progress"):
            db.run(upsert, (*key, value))
            st.rerun()

    st.subheader("Trailer")
    trailer = safe_url(t["trailer_url"])
    if trailer:
        st.video(trailer)
    else:
        st.link_button("Search YouTube for the trailer",
                       "https://www.youtube.com/results?search_query=" + quote_plus(f"{t['title']} {t['year']} official trailer"))

    for season in db.rows("SELECT * FROM seasons WHERE title_id=? ORDER BY number", (t["id"],)):
        with st.expander(season["name"] or f"Season {season['number']}"):
            for ep in db.rows("SELECT * FROM episodes WHERE season_id=? ORDER BY number", (season["id"],)):
                st.text(f"{ep['number']}. {ep['name']}\n{ep['overview'] or ''}")

    mine = set(t["genres"].split(","))
    others = db.rows("SELECT * FROM titles WHERE id<>?", (t["id"],))
    others.sort(key=lambda o: (len(mine & set(o["genres"].split(","))), o["language"] == t["language"],
                               o["content_type"] == t["content_type"]), reverse=True)
    row("More like this", others[:12])


def store_image(upload):
    """Re-encode uploads so only real, bounded images are stored."""
    image = Image.open(upload)
    image.thumbnail((1280, 1280))
    out = io.BytesIO()
    image.convert("RGB").save(out, "JPEG", quality=85)
    return f"db:{db.run('INSERT INTO images(mime,data) VALUES(?,?)', ('image/jpeg', out.getvalue()))}"


def title_editor():
    titles = db.rows("SELECT id,title,year FROM titles ORDER BY title")
    labels = {None: "➕ Add new title", **{t["id"]: f"{t['title']} ({t['year']})" for t in titles}}
    chosen = st.selectbox("Title", list(labels), format_func=labels.get)
    t = db.one("SELECT * FROM titles WHERE id=?", (chosen,)) if chosen else {}
    current = [r["category_id"] for r in db.rows("SELECT category_id FROM title_categories WHERE title_id=?", (chosen,))]
    categories = {c["id"]: c["name"] for c in db.rows("SELECT * FROM categories ORDER BY position,name")}
    with st.form(f"edit-{chosen}"):
        values = {
            "title": st.text_input("Title", t.get("title") or ""),
            "content_type": st.radio("Type", ["movie", "series"], int(t.get("content_type") == "series"), horizontal=True),
            "year": st.number_input("Release year", 1888, 2100, t.get("year") or 2026),
            "genres": st.text_input("Genres (comma separated)", t.get("genres") or ""),
            "language": st.text_input("Language", t.get("language") or "English"),
            "description": st.text_area("Storyline", t.get("description") or ""),
            "rating": st.number_input("Rating (0 = none)", 0.0, 10.0, float(t.get("rating") or 0), 0.1) or None,
            "duration_min": st.number_input("Minutes (0 = none)", 0, 1000, t.get("duration_min") or 0) or None,
            "seasons_count": st.number_input("Seasons (0 = none)", 0, 100, t.get("seasons_count") or 0) or None,
            "featured": int(st.checkbox("Featured in hero banner", bool(t.get("featured")))),
        }
        for name in ("poster_url", "backdrop_url", "trailer_url"):
            values[name] = st.text_input(name.replace("_", " ").title() + " (https)", t.get(name) or "") or None
        poster = st.file_uploader("Upload poster", ["jpg", "jpeg", "png", "webp"])
        backdrop = st.file_uploader("Upload backdrop", ["jpg", "jpeg", "png", "webp"])
        picked = st.multiselect("Categories", list(categories), current, format_func=categories.get)
        if st.form_submit_button("Save"):
            bad = [k for k in ("poster_url", "backdrop_url", "trailer_url")
                   if values[k] and not values[k].startswith(("https://", "db:"))]
            if not values["title"].strip() or bad:
                st.error("A title is required and links must start with https://")
                return
            try:
                if poster:
                    values["poster_url"] = store_image(poster)
                if backdrop:
                    values["backdrop_url"] = store_image(backdrop)
                with db.connect() as con:
                    if chosen:
                        con.execute(f"UPDATE titles SET {','.join(k + '=?' for k in values)} WHERE id=?",
                                    [*values.values(), chosen])
                        tid = chosen
                    else:
                        tid = con.execute(f"INSERT INTO titles({','.join(values)}) VALUES({','.join('?' * len(values))})",
                                          list(values.values())).lastrowid
                    con.execute("DELETE FROM title_categories WHERE title_id=?", (tid,))
                    con.executemany("INSERT INTO title_categories VALUES(?,?)", [(tid, c) for c in picked])
                st.success("Saved.")
            except Exception:
                log.exception("Could not save title")
                st.error("Could not save. The title may already exist, or the image is invalid.")
    if chosen and st.checkbox("I want to delete this title and its list and history entries"):
        if st.button("Delete title"):
            db.backup()
            db.run("DELETE FROM titles WHERE id=?", (chosen,))
            st.rerun()


def poster_import():
    key = os.getenv("TMDB_API_KEY")
    if not key:
        st.info('Add TMDB_API_KEY = "your key" to the app\'s Secrets, then reboot the app.')
    elif st.button("Import posters and details from TMDB", type="primary"):
        bar = st.progress(0.0, "Starting...")
        try:
            done, missed = tmdb_import.import_all(requests.Session(), key, lambda p, name: bar.progress(p, name))
            st.success(f"Updated {done} titles. Not matched: {', '.join(missed) or 'none'}")
        except PermissionError as error:
            st.error(str(error))
    if db.SNAPSHOT.exists():
        st.write("Upload this file to GitHub so the posters are still there after a reboot.")
        st.download_button("Download tmdb_snapshot.json", db.SNAPSHOT.read_bytes(), "tmdb_snapshot.json")


def admin(user):
    if not user["is_admin"]:  # checked on the server, not only hidden in the menu
        st.error("Administrators only.")
        return
    st.subheader("Admin dashboard")
    for column, (label, sql) in zip(st.columns(4), [
            ("Movies", "SELECT COUNT(*) n FROM movies"), ("Series", "SELECT COUNT(*) n FROM tv_series"),
            ("Users", "SELECT COUNT(*) n FROM users"), ("Missing posters", "SELECT COUNT(*) n FROM titles WHERE poster_url IS NULL")]):
        column.metric(label, db.one(sql)["n"])
    posters, catalogue, categories, users = st.tabs(["Posters", "Titles", "Categories", "Users"])
    with posters:
        poster_import()
    with catalogue:
        title_editor()
    with categories:
        with st.form("category", clear_on_submit=True):
            name = st.text_input("New category").strip()
            if st.form_submit_button("Add") and name:
                db.run("INSERT OR IGNORE INTO categories(name) VALUES(?)", (name,))
        for c in db.rows("SELECT * FROM categories ORDER BY position,name"):
            a, b = st.columns([4, 1])
            a.write(c["name"])
            if b.button("Remove", key=f"cat-{c['id']}"):
                db.run("DELETE FROM categories WHERE id=?", (c["id"],))
                st.rerun()
    with users:
        for u in db.rows("SELECT id,name,email,is_admin,is_active FROM users ORDER BY id"):
            a, b = st.columns([4, 1])
            a.text(f"{u['name']}  {u['email']}  {'(admin)' if u['is_admin'] else ''}")
            if u["id"] != user["id"] and b.button("Disable" if u["is_active"] else "Enable", key=f"user-{u['id']}"):
                db.run("UPDATE users SET is_active=1-is_active WHERE id=?", (u["id"],))
                db.run("DELETE FROM sessions WHERE user_id=?", (u["id"],))
                st.rerun()


def main():
    st.set_page_config(page_title="CineRed", page_icon="🎬", layout="wide", initial_sidebar_state="collapsed")
    user = auth.session_user(st.session_state.get("token"))
    inject_css(user["theme"] if user else "dark")
    if not user:
        welcome()  # every other page requires a valid session
    else:
        navbar(user)
        view = st.session_state.get("view", "home")
        if view == "title":
            detail(user, st.session_state.title)
        elif view in ("movies", "series"):
            browse("movie" if view == "movies" else "series")
        elif view == "search":
            browse()
        elif view in ("mylist", "history"):
            st.subheader("My List" if view == "mylist" else "Viewing History")
            paginate(library(user, "watchlist" if view == "mylist" else "viewing_history"), view)
        elif view == "account":
            account(user)
        elif view == "admin":
            admin(user)
        else:
            home(user)
    st.html('<footer>Student project. A catalogue browser only: no films are streamed. Not affiliated with Netflix.<br>'
            "This product uses the TMDB API but is not endorsed or certified by TMDB.</footer>")
