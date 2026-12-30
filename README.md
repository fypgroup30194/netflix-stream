# Netflix Stream — Streamlit + SQLite starter

A learning/demo streaming-catalogue clone built with Python, Streamlit and SQLite. It is not affiliated with Netflix and does not include copyrighted Netflix content.

## Features
- Sign up and login with bcrypt password hashing
- SQLite database created automatically
- Session-based login using `st.session_state`
- Movie catalogue and search
- Movie detail panel
- My List (add/remove)
- Viewing history
- User profile editing
- Theme/language preferences stored in SQLite
- Basic admin movie creation/deletion

## Requirements
- Python 3.10+
- Git (optional, for GitHub upload)

## Run locally

```bash
python -m venv .venv
```

Windows:
```powershell
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

The SQLite database is generated at `data/netflix.sqlite3` on first run.

## Make your account an admin

1. Register normally in the app.
2. Stop Streamlit with Ctrl+C.
3. Run:
```bash
python -c "from database import make_admin; make_admin('your-email@example.com')"
```
4. Restart Streamlit and sign in again.

## GitHub upload

Create an empty repository on GitHub, then run from this folder:

```bash
git init
git add .
git commit -m "Initial Netflix Stream app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/netflix-stream.git
git push -u origin main
```

Do not commit the generated SQLite database if it contains real user data.

## Streamlit Community Cloud

1. Push the project to GitHub.
2. Sign in at https://share.streamlit.io/ using GitHub.
3. Create an app and select this repository, branch `main`, file `app.py`.
4. Deploy.

### Important SQLite hosting note
Community Cloud's local filesystem is not a durable database service. The SQLite database may be reset when the app is rebuilt or moved to a new runtime. This starter is suitable for local development and a classroom demo. For persistent multi-user cloud data, migrate to a hosted database such as PostgreSQL.

## Sessions and cookies
This starter uses Streamlit's server-side `st.session_state` for the logged-in user during an active Streamlit session. Logging out clears that state. Streamlit does not expose a first-party API for arbitrary server-side `Set-Cookie` headers in a normal app script. Therefore, this starter does **not** pretend to implement server-issued HttpOnly theme/language cookies or persistent remember-me cookies. Preferences are stored in SQLite instead. If your course strictly requires cookies to be issued by Python without JavaScript, add a separate Python HTTP backend (e.g. FastAPI) that sets `HttpOnly`, `Secure`, `SameSite` cookies, and connect Streamlit to that backend.

## Content
The included catalogue uses sample metadata and remote poster image URLs for demonstration. Add only media you own or are licensed to use. The app does not provide Netflix streaming access.
