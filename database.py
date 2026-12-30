"""SQLite access, migrations (with automatic backup) and first-run seeding."""
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from catalogue_data import CATEGORY_ORDER, iter_titles

ROOT = Path(__file__).parent
MIGRATIONS = ROOT / "migrations"
SNAPSHOT = ROOT / "tmdb_snapshot.json"
TMDB_COLUMNS = ("tmdb_id", "poster_url", "backdrop_url", "trailer_url", "rating", "duration_min",
                "seasons_count", "cast_names", "director")


def db_path() -> Path:
    return Path(os.getenv("CINERED_DB", ROOT / "data" / "cinered.db"))


@contextmanager
def connect():
    con = sqlite3.connect(db_path(), timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        with con:  # commit on success, rollback on error
            yield con
    finally:
        con.close()


def rows(sql, args=()):
    with connect() as con:
        return [dict(r) for r in con.execute(sql, args)]


def one(sql, args=()):
    result = rows(sql, args)
    return result[0] if result else None


def run(sql, args=()):
    with connect() as con:
        return con.execute(sql, args).lastrowid


def backup() -> Path:
    target = db_path().with_name(f"{db_path().stem}.backup-{time.time_ns()}.db")
    src, dst = sqlite3.connect(db_path()), sqlite3.connect(target)
    with dst:
        src.backup(dst)
    src.close()
    dst.close()
    return target


def migrate():
    db_path().parent.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables and "schema_version" not in tables:
            raise RuntimeError(
                f"{db_path()} belongs to another application. It was not changed. "
                "Point CINERED_DB at a new file."
            )
        current = con.execute("SELECT COALESCE(MAX(version),0) FROM schema_version").fetchone()[0] if tables else 0
    pending = [p for p in sorted(MIGRATIONS.glob("*.sql")) if int(p.name[:3]) > current]
    if pending and current:
        backup()
    for path in pending:
        con = sqlite3.connect(db_path(), timeout=15)
        try:
            # executescript runs inside one explicit transaction, so a failed migration leaves no trace
            con.executescript(
                f"BEGIN;\n{path.read_text()}\nINSERT INTO schema_version(version) VALUES({int(path.name[:3])});\nCOMMIT;"
            )
        finally:
            con.close()


def seed():
    with connect() as con:
        if con.execute("SELECT 1 FROM titles LIMIT 1").fetchone():
            return  # never overwrite an existing catalogue
        for position, name in enumerate(CATEGORY_ORDER):
            con.execute("INSERT OR IGNORE INTO categories(name,position) VALUES(?,?)", (name, position))
        cats = {r["name"]: r["id"] for r in con.execute("SELECT id,name FROM categories")}
        for item in iter_titles():
            names = item.pop("categories")
            cur = con.execute(
                f"INSERT INTO titles({','.join(item)}) VALUES({','.join('?' * len(item))})", list(item.values())
            )
            con.executemany(
                "INSERT INTO title_categories VALUES(?,?)", [(cur.lastrowid, cats[n]) for n in names]
            )


def export_snapshot(path=None):
    """Save TMDB results to a file you can commit, so a fresh deployment starts with posters."""
    data = []
    for t in rows("SELECT * FROM titles WHERE tmdb_id IS NOT NULL"):
        item = {k: t[k] for k in ("title", "year", "content_type", *TMDB_COLUMNS)}
        for column in ("poster_url", "backdrop_url"):
            if str(item[column] or "").startswith("db:"):
                item[column] = None  # uploads live only in the database
        item["episodes"] = rows(
            "SELECT s.number season, s.name season_name, e.number, e.name, e.overview FROM seasons s "
            "JOIN episodes e ON e.season_id=s.id WHERE s.title_id=?", (t["id"],))
        data.append(item)
    Path(path or SNAPSHOT).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def apply_snapshot(path=None):
    path = Path(path or SNAPSHOT)
    if not path.exists():
        return
    with connect() as con:
        for item in json.loads(path.read_text(encoding="utf-8")):
            found = con.execute("SELECT id FROM titles WHERE title=? AND year=? AND content_type=? AND tmdb_id IS NULL",
                                (item["title"], item["year"], item["content_type"])).fetchone()
            if not found:
                continue  # already filled, edited or deleted: leave it alone
            con.execute(f"UPDATE titles SET {','.join(f'{k}=COALESCE(?,{k})' for k in TMDB_COLUMNS)} WHERE id=?",
                        [*(item[k] for k in TMDB_COLUMNS), found["id"]])
            for e in item["episodes"]:
                con.execute("INSERT OR IGNORE INTO seasons(title_id,number,name) VALUES(?,?,?)",
                            (found["id"], e["season"], e["season_name"]))
                sid = con.execute("SELECT id FROM seasons WHERE title_id=? AND number=?",
                                  (found["id"], e["season"])).fetchone()[0]
                con.execute("INSERT OR IGNORE INTO episodes(season_id,number,name,overview) VALUES(?,?,?,?)",
                            (sid, e["number"], e["name"], e["overview"]))


def init():
    migrate()
    seed()
    apply_snapshot()
