import os
import sqlite3
import sys
from pathlib import Path

import pytest
from starlette.applications import Starlette
from starlette.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parents[1]))
import auth  # noqa: E402
import database as db  # noqa: E402
import tmdb_import  # noqa: E402
import web  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    monkeypatch.setenv("CINERED_DB", str(tmp_path / "test.db"))
    monkeypatch.setattr(db, "SNAPSHOT", tmp_path / "snapshot.json")
    db.init()


def client():
    return TestClient(Starlette(routes=web.routes), base_url="https://testserver", follow_redirects=False)


def sign_up(c, email="a@b.co"):
    c.get("/auth/register")
    return c.post("/auth/register", data={"csrf": c.cookies["cr_csrf"], "name": "A", "email": email, "password": "secret123"})


def test_catalogue_size_and_idempotent_init():
    count = db.one("SELECT COUNT(*) n FROM titles")["n"]
    db.init()
    assert 100 <= count <= 200 and db.one("SELECT COUNT(*) n FROM titles")["n"] == count
    assert db.one("SELECT COUNT(*) n FROM categories WHERE id NOT IN (SELECT category_id FROM title_categories)")["n"] == 0


def test_cookie_flags_hashing_and_logout():
    c = client()
    response = sign_up(c)
    header = [h for h in response.headers.get_list("set-cookie") if h.startswith("cr_session=")][0].lower()
    assert "httponly" in header and "secure" in header and "samesite=lax" in header
    token = c.cookies["cr_session"]
    user = auth.session_user(token)
    assert user["email"] == "a@b.co"
    assert db.one("SELECT password_hash h FROM users")["h"].startswith("$2")
    assert db.one("SELECT token_hash t FROM sessions")["t"] != token
    assert c.post("/auth/logout", data={"csrf": "wrong"}).status_code == 403
    assert c.post("/auth/logout", data={"csrf": user["csrf"]}).status_code == 303
    assert auth.session_user(token) is None


def test_duplicate_weak_password_csrf_and_throttle():
    c = client()
    sign_up(c)
    assert sign_up(client(), "A@B.co").status_code == 400
    with pytest.raises(auth.AuthError):
        auth.register("x", "x@y.co", "short")
    assert client().post("/auth/login", data={"email": "a@b.co", "password": "secret123"}).status_code == 403
    for _ in range(5):
        with pytest.raises(auth.AuthError):
            auth.authenticate("a@b.co", "nope")
    with pytest.raises(auth.AuthError, match="Too many"):
        auth.authenticate("a@b.co", "secret123")


def test_preferences_and_password_change():
    c = client()
    sign_up(c)
    old = c.cookies["cr_session"]
    data = {"csrf": auth.session_user(old)["csrf"], "name": "B", "theme": "light", "language": "Korean"}
    response = c.post("/auth/account", data=data)
    assert response.status_code == 200 and c.cookies["cr_theme"] == "light"
    response = c.post("/auth/account", data={**data, "new_password": "another123", "current_password": "secret123"})
    assert response.status_code == 303 and auth.session_user(old) is None
    assert auth.authenticate("a@b.co", "another123")


def test_foreign_database_is_never_modified(tmp_path, monkeypatch):
    path = tmp_path / "theirs.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE users(username TEXT)")
    con.commit()
    con.close()
    before = path.read_bytes()
    monkeypatch.setenv("CINERED_DB", str(path))
    with pytest.raises(RuntimeError):
        db.init()
    assert path.read_bytes() == before


def test_tmdb_import_and_dead_link_repair(monkeypatch):
    def fake_get(session, key, path, **params):
        if path.startswith("/search"):
            return {"results": [{"id": 7, "title": "Heat", "release_date": "1995-12-15"}]}
        return {"id": 7, "poster_path": "/p.jpg", "vote_average": 7.94, "runtime": 170}

    monkeypatch.setattr(tmdb_import, "get", fake_get)
    heat = db.one("SELECT * FROM titles WHERE title='Heat'")
    assert tmdb_import.import_title(None, "k", heat)
    assert db.one("SELECT rating r FROM titles WHERE id=?", (heat["id"],))["r"] == 7.9

    class Dead:
        status_code, ok, headers = 404, False, {}
        def close(self): pass

    class Session:
        def get(self, *a, **k): return Dead()

    assert tmdb_import.check_links(Session()) == 1
    assert db.one("SELECT poster_url p FROM titles WHERE id=?", (heat["id"],))["p"] is None


def test_snapshot_fills_a_fresh_database(tmp_path, monkeypatch):
    db.run("UPDATE titles SET tmdb_id=1, rating=8.0, poster_url='https://image.tmdb.org/t/p/w500/x.jpg' WHERE title='Heat'")
    db.export_snapshot()
    monkeypatch.setenv("CINERED_DB", str(tmp_path / "new.db"))
    db.init()
    assert db.one("SELECT rating r FROM titles WHERE title='Heat'")["r"] == 8.0
