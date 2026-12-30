import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "netflix.sqlite3"

DEMO_TITLES = [
    ("Stranger Things", "series", "When a young boy vanishes, a small town uncovers a mystery involving secret experiments and strange forces.", "Sci-Fi • Mystery", 2016, "https://image.tmdb.org/t/p/w500/x2LSRK2Cm7M4e2L7e8KSw1wQ9d8.jpg", "https://www.youtube.com/results?search_query=Stranger+Things+official+trailer", 8.7, "Top 10 Today"),
    ("Wednesday", "series", "Wednesday Addams investigates a supernatural mystery at Nevermore Academy.", "Comedy • Mystery", 2022, "https://image.tmdb.org/t/p/w500/9PFonBhy4cQy7Jz20NpMygczOkv.jpg", "https://www.youtube.com/results?search_query=Wednesday+official+trailer", 8.1, "Trending Now"),
    ("The Witcher", "series", "A monster hunter struggles to find his place in a world where people often prove more wicked than beasts.", "Fantasy • Action", 2019, "https://image.tmdb.org/t/p/w500/7vjagy7s3Sw9e5g2l6z0b7k9.jpg", "https://www.youtube.com/results?search_query=The+Witcher+official+trailer", 8.0, "Fantasy Worlds"),
    ("Money Heist", "series", "A criminal mastermind recruits a group of skilled thieves for an ambitious plan.", "Crime • Thriller", 2017, "https://image.tmdb.org/t/p/w500/reEMJA1uzscCbkpeRJeTT2bjqUp.jpg", "https://www.youtube.com/results?search_query=Money+Heist+official+trailer", 8.2, "Popular Worldwide"),
    ("Squid Game", "series", "Hundreds of cash-strapped contestants accept an invitation to compete in mysterious children's games.", "Thriller • Drama", 2021, "https://image.tmdb.org/t/p/w500/dDlEmu3EZ0Pgg93K2SVNLCjCSvE.jpg", "https://www.youtube.com/results?search_query=Squid+Game+official+trailer", 8.0, "Top 10 Today"),
    ("Dark", "series", "A missing child sets four families on a frantic hunt for answers across generations.", "Sci-Fi • Mystery", 2017, "https://image.tmdb.org/t/p/w500/apbrbWs8M9lyOpJYU5WXrpFbk1Z.jpg", "https://www.youtube.com/results?search_query=Dark+Netflix+official+trailer", 8.7, "Mind-Bending"),
    ("The Queen's Gambit", "series", "An orphaned chess prodigy rises through the ranks while battling personal struggles.", "Drama", 2020, "https://image.tmdb.org/t/p/w500/zU0htwkhNv91lj8w1ld5X9g3p2S.jpg", "https://www.youtube.com/results?search_query=Queens+Gambit+official+trailer", 8.5, "Award Winners"),
    ("Lupin", "series", "Inspired by the adventures of Arsène Lupin, a gentleman thief sets out to avenge his father.", "Crime • Mystery", 2021, "https://image.tmdb.org/t/p/w500/sgxawbFB5Vi5OkPWQLNfl3dvkNJ.jpg", "https://www.youtube.com/results?search_query=Lupin+Netflix+official+trailer", 7.5, "Popular Worldwide"),
    ("The Night Agent", "series", "A low-level FBI agent answers a call that plunges him into a dangerous conspiracy.", "Action • Thriller", 2023, "https://image.tmdb.org/t/p/w500/5Q2C5p3s4w5Q9w3v6x6p9y.jpg", "https://www.youtube.com/results?search_query=The+Night+Agent+official+trailer", 7.5, "Trending Now"),
    ("Bridgerton", "series", "The eight close-knit siblings of the Bridgerton family navigate society, romance and scandal.", "Romance • Drama", 2020, "https://image.tmdb.org/t/p/w500/luoKpgVwi1E5nQsi7W0UuKHu2Rq.jpg", "https://www.youtube.com/results?search_query=Bridgerton+official+trailer", 7.4, "Romantic Stories"),
    ("The Crown", "series", "A chronicle of the reign of Queen Elizabeth II and the events that shaped the second half of the twentieth century.", "Historical • Drama", 2016, "https://image.tmdb.org/t/p/w500/1M876KPjulVwppEpldhdc8V4hw2.jpg", "https://www.youtube.com/results?search_query=The+Crown+official+trailer", 8.6, "Award Winners"),
    ("Avatar: The Last Airbender", "series", "A young boy awakens to a world at war and sets out to master the elements.", "Fantasy • Adventure", 2024, "https://image.tmdb.org/t/p/w500/lzZpWEAQ81p5d5aJ8J4JwqJ5h5.jpg", "https://www.youtube.com/results?search_query=Avatar+Last+Airbender+Netflix+trailer", 7.2, "Adventure"),
    ("The Dark Knight", "movie", "Batman faces the Joker, a criminal mastermind who plunges Gotham into chaos.", "Action • Crime", 2008, "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg", "https://www.youtube.com/results?search_query=The+Dark+Knight+trailer", 9.0, "Critically Acclaimed"),
    ("Inception", "movie", "A skilled thief is offered a chance to erase his past by planting an idea in someone's mind.", "Sci-Fi • Action", 2010, "https://image.tmdb.org/t/p/w500/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg", "https://www.youtube.com/results?search_query=Inception+official+trailer", 8.8, "Mind-Bending"),
    ("Interstellar", "movie", "A team of explorers travels beyond this galaxy to discover whether mankind has a future among the stars.", "Sci-Fi • Drama", 2014, "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg", "https://www.youtube.com/results?search_query=Interstellar+official+trailer", 8.7, "Epic Adventures"),
    ("The Matrix", "movie", "A computer hacker learns that reality may be a simulation and joins a rebellion against its controllers.", "Sci-Fi • Action", 1999, "https://image.tmdb.org/t/p/w500/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg", "https://www.youtube.com/results?search_query=The+Matrix+official+trailer", 8.7, "Sci-Fi Essentials"),
    ("Spider-Man: Into the Spider-Verse", "movie", "Miles Morales discovers a universe of Spider heroes and learns what it means to be a hero.", "Animation • Adventure", 2018, "https://image.tmdb.org/t/p/w500/qQ87fVgIsyCpEKdBI6RFWbBZxTJ.jpg", "https://www.youtube.com/results?search_query=Into+the+Spider+Verse+trailer", 8.4, "Animation"),
    ("Knives Out", "movie", "A detective investigates the death of a wealthy crime novelist and a family full of suspects.", "Mystery • Comedy", 2019, "https://image.tmdb.org/t/p/w500/pThyQovXQrw2m0s9x82twj48Jq4.jpg", "https://www.youtube.com/results?search_query=Knives+Out+official+trailer", 7.9, "Mystery Night"),
    ("The Shawshank Redemption", "movie", "Two imprisoned men bond over years, finding solace and eventual redemption through acts of decency.", "Drama", 1994, "https://image.tmdb.org/t/p/w500/q6y0Go1tsGEsmtFryDOJo3dEmqu.jpg", "https://www.youtube.com/results?search_query=Shawshank+Redemption+trailer", 9.3, "All-Time Greats"),
    ("Parasite", "movie", "A poor family schemes to become employed by a wealthy household, with unexpected consequences.", "Thriller • Drama", 2019, "https://image.tmdb.org/t/p/w500/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg", "https://www.youtube.com/results?search_query=Parasite+2019+trailer", 8.5, "Award Winners"),
    ("Gladiator", "movie", "A betrayed Roman general fights his way through the arena to seek justice.", "Action • Drama", 2000, "https://image.tmdb.org/t/p/w500/ty8TGRuvJLPUmAR1H1nRIsgwvim.jpg", "https://www.youtube.com/results?search_query=Gladiator+official+trailer", 8.5, "Epic Adventures"),
    ("The Lord of the Rings: The Fellowship of the Ring", "movie", "A young hobbit begins a perilous journey to destroy an ancient ring.", "Fantasy • Adventure", 2001, "https://image.tmdb.org/t/p/w500/6oom5QYQ2yQTMJIbnvbkBL9cHo6.jpg", "https://www.youtube.com/results?search_query=Lord+of+the+Rings+Fellowship+trailer", 8.8, "Fantasy Worlds"),
    ("Coco", "movie", "A young musician journeys to the Land of the Dead to uncover his family's history.", "Animation • Family", 2017, "https://image.tmdb.org/t/p/w500/gGEsBPAijhVUFoiNpgzzo9V6a2L.jpg", "https://www.youtube.com/results?search_query=Coco+official+trailer", 8.4, "Family Night"),
    ("Top Gun: Maverick", "movie", "After decades of service, a daring pilot returns to train a new generation for a dangerous mission.", "Action • Drama", 2022, "https://image.tmdb.org/t/p/w500/62HCnUTziyWcpDaBO2i1DX17ljH.jpg", "https://www.youtube.com/results?search_query=Top+Gun+Maverick+trailer", 8.2, "Action Hits"),
    ("Dune: Part Two", "movie", "Paul Atreides unites with Chani and the Fremen while seeking revenge against those who destroyed his family.", "Sci-Fi • Adventure", 2024, "https://image.tmdb.org/t/p/w500/1pdfLvkbY9ohJlCjQH2CZjjYVvJ.jpg", "https://www.youtube.com/results?search_query=Dune+Part+Two+trailer", 8.5, "New & Noteworthy"),
    ("John Wick", "movie", "A retired assassin returns to the underworld after a personal tragedy.", "Action • Thriller", 2014, "https://image.tmdb.org/t/p/w500/fZPSd91yGE9fCx8mI4adi5te9kP.jpg", "https://www.youtube.com/results?search_query=John+Wick+official+trailer", 7.4, "Action Hits"),
    ("The Grand Budapest Hotel", "movie", "A legendary concierge and his protégé become embroiled in a theft and family dispute.", "Comedy • Adventure", 2014, "https://image.tmdb.org/t/p/w500/eWdyYQreja6JGCzqHWXpWHDrrPo.jpg", "https://www.youtube.com/results?search_query=Grand+Budapest+Hotel+trailer", 8.1, "Hidden Gems"),
    ("A Quiet Place", "movie", "A family must live in silence to survive in a world hunted by creatures that track sound.", "Horror • Thriller", 2018, "https://image.tmdb.org/t/p/w500/nAU74GmpOP0W7g9v9e0x0q3v9Y.jpg", "https://www.youtube.com/results?search_query=A+Quiet+Place+trailer", 7.5, "Thrillers"),
]


# Poster repair map. These updates are applied to existing SQLite rows too,
# not only to newly seeded databases.
POSTER_FIXES = {
    "Spider-Man: Into the Spider-Verse": "https://image.tmdb.org/t/p/w500/qQ87fVgIsyCpEKdBI6RFWbBZxTJ.jpg",
    "Knives Out": "https://image.tmdb.org/t/p/w500/pThyQovXQrw2m0s9x82twj48Jq4.jpg",
}

def poster_fallback_url(title):
    """Return a clean poster placeholder when a title has no usable poster URL."""
    from urllib.parse import quote
    label = quote(str(title or "Poster")[:45])
    return f"https://placehold.co/500x750/181818/FFFFFF?text={label}"

_POSTER_STATUS_CACHE = {}

def get_poster_url(movie):
    """
    Check a poster URL once per app process. If it is empty, unreachable,
    or does not return an image, use a generated placeholder instead.
    """
    from urllib.request import Request, urlopen
    if isinstance(movie, dict):
        url = (movie.get("poster_url") or "").strip()
        title = movie.get("title", "Poster")
    else:
        url = ""
        title = "Poster"

    if not url:
        return poster_fallback_url(title)

    if url not in _POSTER_STATUS_CACHE:
        try:
            request = Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 NetflixStreamPosterChecker"},
                method="HEAD"
            )
            with urlopen(request, timeout=2.5) as response:
                content_type = response.headers.get("Content-Type", "").lower()
                _POSTER_STATUS_CACHE[url] = (
                    response.status == 200 and content_type.startswith("image/")
                )
        except Exception:
            _POSTER_STATUS_CACHE[url] = False

    return url if _POSTER_STATUS_CACHE[url] else poster_fallback_url(title)

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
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
            content_type TEXT NOT NULL DEFAULT 'movie',
            description TEXT DEFAULT '',
            genre TEXT DEFAULT '',
            year INTEGER,
            poster_url TEXT DEFAULT '',
            trailer_url TEXT DEFAULT '',
            rating REAL DEFAULT 0,
            collection TEXT DEFAULT 'Popular'
        );
        CREATE TABLE IF NOT EXISTS watchlist (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(user_id,movie_id)
        );
        CREATE TABLE IF NOT EXISTS history (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            watched_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(user_id,movie_id)
        );
        CREATE TABLE IF NOT EXISTS preferences (
            user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            theme TEXT NOT NULL DEFAULT 'dark',
            language TEXT NOT NULL DEFAULT 'en'
        );
        """)
        # Repair known broken poster URLs in existing databases.
        for title, poster_url in POSTER_FIXES.items():
            db.execute(
                "UPDATE movies SET poster_url=? WHERE title=?",
                (poster_url, title)
            )

        # Ensure every existing catalogue item has a non-empty poster URL.
        rows = db.execute(
            "SELECT id, title FROM movies WHERE poster_url IS NULL OR TRIM(poster_url)=''"
        ).fetchall()
        for row in rows:
            db.execute(
                "UPDATE movies SET poster_url=? WHERE id=?",
                (poster_fallback_url(row["title"]), row["id"])
            )

        count = db.execute("SELECT COUNT(*) FROM movies").fetchone()[0]
        if count == 0:
            db.executemany("""INSERT INTO movies
                (title,content_type,description,genre,year,poster_url,trailer_url,rating,collection)
                VALUES(?,?,?,?,?,?,?,?,?)""", DEMO_TITLES)

def list_movies(query="", content_type="All", collection=None):
    sql = "SELECT * FROM movies WHERE 1=1"
    args = []
    if query.strip():
        q = f"%{query.strip()}%"
        sql += " AND (title LIKE ? OR genre LIKE ? OR description LIKE ? OR CAST(year AS TEXT) LIKE ?)"
        args.extend([q,q,q,q])
    if content_type != "All":
        sql += " AND content_type=?"
        args.append(content_type.lower())
    if collection:
        sql += " AND collection=?"
        args.append(collection)
    sql += " ORDER BY rating DESC, title"
    with connect() as db:
        return [dict(r) for r in db.execute(sql,args).fetchall()]

def get_movie(movie_id):
    with connect() as db:
        r = db.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone()
        return dict(r) if r else None

def create_movie(title, description, genre, year, poster, trailer, rating, content_type="movie", collection="Recently Added"):
    with connect() as db:
        db.execute("""INSERT INTO movies(title,description,genre,year,poster_url,trailer_url,rating,content_type,collection)
            VALUES(?,?,?,?,?,?,?,?,?)""",(title,description,genre,year,poster,trailer,rating,content_type,collection))

def delete_movie(movie_id):
    with connect() as db:
        db.execute("DELETE FROM movies WHERE id=?", (movie_id,))

def add_to_watchlist(user_id,movie_id):
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO watchlist(user_id,movie_id) VALUES(?,?)",(user_id,movie_id))

def remove_from_watchlist(user_id,movie_id):
    with connect() as db:
        db.execute("DELETE FROM watchlist WHERE user_id=? AND movie_id=?",(user_id,movie_id))

def get_watchlist(user_id):
    with connect() as db:
        return [dict(r) for r in db.execute("""SELECT m.* FROM movies m JOIN watchlist w ON w.movie_id=m.id
            WHERE w.user_id=? ORDER BY w.created_at DESC""",(user_id,)).fetchall()]

def add_to_history(user_id,movie_id):
    with connect() as db:
        db.execute("""INSERT INTO history(user_id,movie_id) VALUES(?,?)
            ON CONFLICT(user_id,movie_id) DO UPDATE SET watched_at=CURRENT_TIMESTAMP""",(user_id,movie_id))

def get_history(user_id):
    with connect() as db:
        return [dict(r) for r in db.execute("""SELECT m.* FROM movies m JOIN history h ON h.movie_id=m.id
            WHERE h.user_id=? ORDER BY h.watched_at DESC""",(user_id,)).fetchall()]

def get_preferences(user_id):
    with connect() as db:
        r=db.execute("SELECT * FROM preferences WHERE user_id=?",(user_id,)).fetchone()
        return dict(r) if r else None

def save_preferences(user_id,theme,language):
    with connect() as db:
        db.execute("""INSERT INTO preferences(user_id,theme,language) VALUES(?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET theme=excluded.theme,language=excluded.language""",(user_id,theme,language))

def update_profile(user_id,name):
    with connect() as db:
        db.execute("UPDATE users SET name=? WHERE id=?",(name.strip(),user_id))

def make_admin(email):
    with connect() as db:
        db.execute("UPDATE users SET role='admin' WHERE email=?",(email.strip().lower(),))
