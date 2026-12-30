# CineRed

A Netflix-inspired catalogue browser (Python, Streamlit, SQLite). It does not stream films.

## Run locally (Python 3.11+)
```
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then edit it
streamlit run app.py
```
Open http://localhost:8501. The admin account is created at startup from `ADMIN_EMAIL` and `ADMIN_PASSWORD`
(8+ characters with a letter and a number). If that email is already registered, it is not promoted.

## Posters, ratings, cast, trailers, episodes
New installs show text posters until you import from TMDB:
1. Create a free API key at themoviedb.org and put it in `secrets.toml` as `TMDB_API_KEY`.
2. `python tmdb_import.py`
3. Read the "Not matched" list and fill those in from the Admin page.
4. Commit `tmdb_snapshot.json`, so deployments start with the same data.

`python tmdb_import.py --check` clears dead image links; run the import again to refill them.
Images are loaded from TMDB and cached by the browser. TMDB requires attribution (shown in the footer)
and has its own terms of use.

## Sessions and cookies
Sign-in happens inside the Streamlit page. A random session token is kept in server memory
(`st.session_state`); only its SHA-256 is stored in the `sessions` table, checked on every run and
deleted on sign-out.

**Limitation:** this version issues no login or preference cookies. Reloading the page or opening a new
tab signs you out. Theme and language are saved in the database. If cookies are a graded requirement,
this version does not meet it.

## Upload to GitHub
Use a new repository, or a new branch of your existing one, so your current app stays intact:
```
git init && git add . && git commit -m "CineRed"
git branch -M main && git remote add origin <your-repo-url> && git push -u origin main
```
`secrets.toml` and databases are ignored by `.gitignore`. Never commit them.

## Deploy on Streamlit Community Cloud
1. Create a new app from the repository with `app.py` as the main file.
2. Paste the contents of your `secrets.toml` into the app's Secrets setting.
3. After changing code, choose **Reboot app**.

## Data persistence
Community Cloud's disk is temporary: accounts, lists, history and admin edits in SQLite can be lost on a
reboot or redeploy. For lasting multi-user storage, move to hosted PostgreSQL (for example Neon or Supabase).
That is not built into this version.

## Migrations and existing data
Numbered files in `migrations/` run automatically at startup, after a backup when upgrading an existing database.
The app refuses to touch a database it did not create. It does **not** import data from another app;
that needs your old schema.

## Limits
- Ratings, runtimes, cast, trailers and posters are empty until the TMDB import or manual entry.
- "Continue Watching" uses progress you set yourself, since nothing is played.
- "Trending", "Top 10" and "Popular" use this site's own activity, so they are arbitrary on a new install.
- Language preference affects recommendations; the interface is English only.

## Tests
`pip install pytest && python -m pytest tests`
