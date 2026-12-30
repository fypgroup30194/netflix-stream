"""Fill posters, backdrops, ratings, runtime, cast, trailers and episodes from TMDB.

Usage:  TMDB_API_KEY=... python tmdb_import.py            (only titles not yet matched)
        python tmdb_import.py --check                      (repair dead image links)
Backs up the database first. Titles without an exact title and year match are left untouched.
"""
import argparse
import logging
import os
import re
import time
import tomllib
import unicodedata

import requests

import database as db

API, IMG = "https://api.themoviedb.org/3", "https://image.tmdb.org/t/p/"
log = logging.getLogger("tmdb")


def api_key():
    key = os.getenv("TMDB_API_KEY")
    path = db.ROOT / ".streamlit" / "secrets.toml"
    if not key and path.exists():
        key = tomllib.loads(path.read_text()).get("TMDB_API_KEY")
    if not key:
        raise SystemExit("Set TMDB_API_KEY (environment variable or .streamlit/secrets.toml).")
    return key


def get(session, key, path, **params):
    headers = {}
    if len(key) > 40:  # v4 read access token
        headers["Authorization"] = f"Bearer {key}"
    else:
        params["api_key"] = key
    response = session.get(API + path, params=params, headers=headers, timeout=15)
    response.raise_for_status()
    time.sleep(0.05)
    return response.json()


def norm(text):
    text = unicodedata.normalize("NFKD", text or "").casefold().replace("ı", "i")
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in text if not unicodedata.combining(c)))


def match(results, title, year):
    for r in results:
        names = {norm(r.get(k)) for k in ("title", "name", "original_title", "original_name")}
        date = r.get("release_date") or r.get("first_air_date") or ""
        if norm(title) in names and date[:4].isdigit() and abs(int(date[:4]) - year) <= 1:
            return r
    return None


def import_title(session, key, t):
    kind = "movie" if t["content_type"] == "movie" else "tv"
    found = match(get(session, key, f"/search/{kind}", query=t["title"])["results"], t["title"], t["year"])
    if not found:
        return False
    d = get(session, key, f"/{kind}/{found['id']}", append_to_response="credits,videos")
    videos = [v for v in d.get("videos", {}).get("results", []) if v["site"] == "YouTube" and v["type"] == "Trailer"]
    crew = d.get("created_by") or [c for c in d.get("credits", {}).get("crew", []) if c.get("job") == "Director"]
    values = {
        "tmdb_id": d["id"],
        "poster_url": f"{IMG}w500{d['poster_path']}" if d.get("poster_path") else None,
        "backdrop_url": f"{IMG}w1280{d['backdrop_path']}" if d.get("backdrop_path") else None,
        "rating": round(d["vote_average"], 1) if d.get("vote_average") else None,
        "duration_min": d.get("runtime") or None,
        "seasons_count": d.get("number_of_seasons"),
        "cast_names": ", ".join(c["name"] for c in d.get("credits", {}).get("cast", [])[:8]) or None,
        "director": ", ".join(c["name"] for c in crew) or None,
        "trailer_url": f"https://www.youtube.com/watch?v={videos[0]['key']}" if videos else None,
    }
    # Keep whatever an admin already entered when TMDB has nothing, and never replace uploads
    values = {k: v for k, v in values.items() if v is not None and not str(t.get(k) or "").startswith("db:")}
    seasons = []
    if kind == "tv":
        for s in d.get("seasons", []):
            if s["season_number"] > 0:
                seasons.append(get(session, key, f"/tv/{d['id']}/season/{s['season_number']}"))
    with db.connect() as con:
        con.execute(f"UPDATE titles SET {','.join(k + '=?' for k in values)} WHERE id=?", [*values.values(), t["id"]])
        for s in seasons:
            con.execute("INSERT OR IGNORE INTO seasons(title_id,number,name) VALUES(?,?,?)",
                        (t["id"], s["season_number"], s.get("name")))
            sid = con.execute("SELECT id FROM seasons WHERE title_id=? AND number=?",
                              (t["id"], s["season_number"])).fetchone()[0]
            con.executemany("INSERT OR REPLACE INTO episodes(season_id,number,name,overview) VALUES(?,?,?,?)",
                            [(sid, e["episode_number"], e.get("name"), e.get("overview")) for e in s.get("episodes", [])])
    return True


def check_links(session):
    """Clear image links that are definitely dead; network errors are left alone."""
    cleared = 0
    for t in db.rows("SELECT id,poster_url,backdrop_url FROM titles"):
        for column in ("poster_url", "backdrop_url"):
            url = t[column]
            if not url or url.startswith("db:"):
                continue
            try:
                response = session.get(url, timeout=10, stream=True)
                dead = response.status_code in (404, 410) or (
                    response.ok and not response.headers.get("content-type", "").startswith("image/"))
                response.close()
            except requests.RequestException as error:
                log.warning("Could not check %s: %s", url, type(error).__name__)
                continue
            if dead:
                # clearing tmdb_id makes the next import fetch a fresh path
                db.run(f"UPDATE titles SET {column}=NULL, tmdb_id=NULL WHERE id=?", (t["id"],))
                cleared += 1
    return cleared


def import_all(session, key, progress=None):
    """Import every title not yet matched. Returns (number updated, names not matched)."""
    done, missed = 0, []
    todo = db.rows("SELECT * FROM titles WHERE tmdb_id IS NULL")
    for number, t in enumerate(todo, 1):
        try:
            if import_title(session, key, t):
                done += 1
                log.info("OK   %s", t["title"])
            else:
                missed.append(t["title"])
        except requests.RequestException as error:
            status = getattr(error.response, "status_code", None)
            if status == 401:
                raise PermissionError("TMDB rejected the key.")
            missed.append(t["title"])
            log.warning("FAIL %s (%s %s)", t["title"], type(error).__name__, status or "")  # never log the URL
        if progress:
            progress(number / len(todo), t["title"])
    db.export_snapshot()
    return done, missed


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="find and clear dead image links")
    args = parser.parse_args()
    db.init()
    log.info("Backup written to %s", db.backup())
    session = requests.Session()
    if args.check:
        log.info("Cleared %d dead links. Run again without --check to refill them.", check_links(session))
        return
    done, missed = import_all(session, api_key())
    log.info("Saved tmdb_snapshot.json (commit it with your code).")
    log.info("Updated %d titles. Not matched: %s", done, ", ".join(missed) or "none")


if __name__ == "__main__":
    main()
