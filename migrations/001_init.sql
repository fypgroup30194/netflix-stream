CREATE TABLE schema_version(version INTEGER PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE users(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  password_hash TEXT NOT NULL, is_admin INTEGER NOT NULL DEFAULT 0, is_active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE user_preferences(
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  theme TEXT NOT NULL DEFAULT 'dark', language TEXT NOT NULL DEFAULT 'Any');
CREATE TABLE sessions(
  token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  csrf TEXT NOT NULL, expires_at INTEGER NOT NULL);
CREATE INDEX ix_sessions_user ON sessions(user_id);
CREATE TABLE login_attempts(email TEXT NOT NULL COLLATE NOCASE, at INTEGER NOT NULL);
CREATE TABLE titles(
  id INTEGER PRIMARY KEY, title TEXT NOT NULL, year INTEGER, content_type TEXT NOT NULL CHECK(content_type IN ('movie','series')),
  genres TEXT NOT NULL DEFAULT '', language TEXT NOT NULL DEFAULT 'English', description TEXT NOT NULL DEFAULT '',
  poster_url TEXT, backdrop_url TEXT, trailer_url TEXT, rating REAL, duration_min INTEGER, seasons_count INTEGER,
  cast_names TEXT, director TEXT, tmdb_id INTEGER, featured INTEGER NOT NULL DEFAULT 0,
  added_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(title, year, content_type));
CREATE INDEX ix_titles_year ON titles(year);
CREATE INDEX ix_titles_rating ON titles(rating);
CREATE VIEW movies AS SELECT * FROM titles WHERE content_type='movie';
CREATE VIEW tv_series AS SELECT * FROM titles WHERE content_type='series';
CREATE TABLE seasons(
  id INTEGER PRIMARY KEY, title_id INTEGER NOT NULL REFERENCES titles(id) ON DELETE CASCADE,
  number INTEGER NOT NULL, name TEXT, UNIQUE(title_id, number));
CREATE TABLE episodes(
  id INTEGER PRIMARY KEY, season_id INTEGER NOT NULL REFERENCES seasons(id) ON DELETE CASCADE,
  number INTEGER NOT NULL, name TEXT, overview TEXT, UNIQUE(season_id, number));
CREATE TABLE categories(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, position INTEGER NOT NULL DEFAULT 100);
CREATE TABLE title_categories(
  title_id INTEGER NOT NULL REFERENCES titles(id) ON DELETE CASCADE,
  category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
  PRIMARY KEY(title_id, category_id));
CREATE INDEX ix_tc_category ON title_categories(category_id);
CREATE TABLE watchlist(
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title_id INTEGER NOT NULL REFERENCES titles(id) ON DELETE CASCADE,
  added_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id, title_id));
CREATE TABLE viewing_history(
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title_id INTEGER NOT NULL REFERENCES titles(id) ON DELETE CASCADE,
  progress INTEGER NOT NULL DEFAULT 0 CHECK(progress BETWEEN 0 AND 100),
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id, title_id));
CREATE TABLE images(id INTEGER PRIMARY KEY, mime TEXT NOT NULL, data BLOB NOT NULL);
