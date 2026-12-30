import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "netflix.sqlite3"

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            genre TEXT DEFAULT '',
            year INTEGER,
            poster_url TEXT DEFAULT '',
            trailer_url TEXT DEFAULT '',
            rating REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS watchlist (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(user_id, movie_id)
        );
        CREATE TABLE IF NOT EXISTS history (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            watched_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(user_id, movie_id)
        );
        CREATE TABLE IF NOT EXISTS preferences (
            user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            theme TEXT NOT NULL DEFAULT 'dark',
            language TEXT NOT NULL DEFAULT 'en'
        );
        """)
        count = db.execute("SELECT COUNT(*) FROM movies").fetchone()[0]
        if count == 0:
            demo = [
                ("The Dark Knight", "Batman faces the Joker in Gotham City.", "Action", 2008, "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg", "", 9.0),
                ("Inception", "A thief enters dreams to perform an impossible heist.", "Sci-Fi", 2010, "https://image.tmdb.org/t/p/w500/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg", "", 8.8),
                ("Interstellar", "Explorers travel beyond this galaxy to secure humanity's future.", "Sci-Fi", 2014, "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg", "", 8.7),
                ("The Matrix", "A computer hacker discovers the nature of his reality.", "Sci-Fi", 1999, "https://image.tmdb.org/t/p/w500/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg", "", 8.7),
                ("Spider-Man: Into the Spider-Verse", "Miles Morales discovers a universe of Spider heroes.", "Animation", 2018, "https://image.tmdb.org/t/p/w500/8Vt6mWEReuy4Of61Lnj5XjL8Y4v.jpg", "", 8.4),
                ("Knives Out", "A detective investigates a family's mysterious gathering.", "Mystery", 2019, "https://image.tmdb.org/t/p/w500/pThyQovXQrw2m0s9x4j1S6e7q3y.jpg", "", 7.9),
            ]
            db.executemany("""INSERT INTO movies
                (title, description, genre, year, poster_url, trailer_url, rating)
                VALUES (?, ?, ?, ?, ?, ?, ?)""", demo)

def rowdict(row):
    return dict(row) if row else None

def list_movies(query=""):
    with connect() as db:
        if query.strip():
            q = f"%{query.strip()}%"
            rows = db.execute("""SELECT * FROM movies
                WHERE title LIKE ? OR genre LIKE ? OR CAST(year AS TEXT) LIKE ?
                ORDER BY rating DESC, title""", (q, q, q)).fetchall()
        else:
            rows = db.execute("SELECT * FROM movies ORDER BY rating DESC, title").fetchall()
    return [dict(r) for r in rows]

def get_movie(movie_id):
    with connect() as db:
        return rowdict(db.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone())

def create_movie(title, description, genre, year, poster, trailer, rating):
    with connect() as db:
        db.execute("""INSERT INTO movies
            (title, description, genre, year, poster_url, trailer_url, rating)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (title, description, genre, year, poster, trailer, rating))

def delete_movie(movie_id):
    with connect() as db:
        db.execute("DELETE FROM movies WHERE id=?", (movie_id,))

def add_to_watchlist(user_id, movie_id):
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO watchlist(user_id,movie_id) VALUES(?,?)", (user_id, movie_id))

def remove_from_watchlist(user_id, movie_id):
    with connect() as db:
        db.execute("DELETE FROM watchlist WHERE user_id=? AND movie_id=?", (user_id, movie_id))

def get_watchlist(user_id):
    with connect() as db:
        rows = db.execute("""SELECT m.* FROM movies m
            JOIN watchlist w ON w.movie_id=m.id WHERE w.user_id=?
            ORDER BY w.created_at DESC""", (user_id,)).fetchall()
    return [dict(r) for r in rows]

def add_to_history(user_id, movie_id):
    with connect() as db:
        db.execute("""INSERT INTO history(user_id,movie_id) VALUES(?,?)
            ON CONFLICT(user_id,movie_id) DO UPDATE SET watched_at=CURRENT_TIMESTAMP""",
            (user_id, movie_id))

def get_history(user_id):
    with connect() as db:
        rows = db.execute("""SELECT m.* FROM movies m
            JOIN history h ON h.movie_id=m.id WHERE h.user_id=?
            ORDER BY h.watched_at DESC""", (user_id,)).fetchall()
    return [dict(r) for r in rows]

def get_preferences(user_id):
    with connect() as db:
        row = db.execute("SELECT * FROM preferences WHERE user_id=?", (user_id,)).fetchone()
        return rowdict(row)

def save_preferences(user_id, theme, language):
    with connect() as db:
        db.execute("""INSERT INTO preferences(user_id,theme,language) VALUES(?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET theme=excluded.theme, language=excluded.language""",
            (user_id, theme, language))

def update_profile(user_id, name):
    with connect() as db:
        db.execute("UPDATE users SET name=? WHERE id=?", (name.strip(), user_id))

def make_admin(email):
    with connect() as db:
        db.execute("UPDATE users SET role='admin' WHERE email=?", (email.lower().strip(),))
