import streamlit as st
from pathlib import Path
from database import init_db, list_movies, get_movie, add_to_watchlist, remove_from_watchlist, get_watchlist, add_to_history, get_history, get_preferences, save_preferences, update_profile
from auth import register_user, authenticate_user
from styles import load_css

st.set_page_config(page_title="Netflix Stream", page_icon="🎬", layout="wide")
init_db()
load_css()

if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "Home"
if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None

def logout():
    st.session_state.user = None
    st.session_state.selected_movie = None
    st.session_state.page = "Home"
    st.rerun()

def auth_screen():
    st.markdown("<h1 class='brand'>NETFLIX STREAM</h1>", unsafe_allow_html=True)
    st.markdown("<p class='muted center'>Your personal movie library</p>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.25, 1])
    with center:
        mode = st.radio("Account", ["Login", "Create account"], horizontal=True, label_visibility="collapsed")
        if mode == "Create account":
            with st.form("register"):
                name = st.text_input("Name")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", use_container_width=True)
            if submitted:
                if password != confirm:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = register_user(name, email, password)
                    (st.success if ok else st.error)(msg)
        else:
            with st.form("login"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", use_container_width=True)
            if submitted:
                user = authenticate_user(email, password)
                if user:
                    st.session_state.user = user
                    st.session_state.page = "Home"
                    st.rerun()
                st.error("Invalid email or password.")
        st.caption("Demo project only. Do not use a real password.")

def movie_card(movie, key_prefix="movie"):
    with st.container(border=True):
        poster = movie["poster_url"] or ""
        if poster:
            st.image(poster, use_container_width=True)
        st.markdown(f"**{movie['title']}**")
        st.caption(f"{movie['year'] or '—'} · {movie['genre'] or 'Uncategorised'} · ★ {movie['rating'] or '—'}")
        if st.button("Details", key=f"{key_prefix}_{movie['id']}", use_container_width=True):
            st.session_state.selected_movie = int(movie["id"])
            st.rerun()

def show_grid(movies, prefix):
    if not movies:
        st.info("No movies found.")
        return
    cols = st.columns(4)
    for i, movie in enumerate(movies):
        with cols[i % 4]:
            movie_card(movie, prefix)

def show_details():
    movie_id = st.session_state.selected_movie
    movie = get_movie(movie_id) if movie_id else None
    if not movie:
        st.session_state.selected_movie = None
        return
    st.divider()
    a, b = st.columns([1, 2])
    with a:
        if movie["poster_url"]:
            st.image(movie["poster_url"], use_container_width=True)
    with b:
        st.title(movie["title"])
        st.caption(f"{movie['year'] or '—'} · {movie['genre'] or '—'} · ★ {movie['rating'] or '—'}")
        st.write(movie["description"] or "No description available.")
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("＋ My List", key=f"save_{movie_id}"):
                add_to_watchlist(st.session_state.user["id"], movie_id)
                st.success("Added to My List.")
        with c2:
            if st.button("Mark watched", key=f"watched_{movie_id}"):
                add_to_history(st.session_state.user["id"], movie_id)
                st.success("Added to viewing history.")
        with c3:
            if movie["trailer_url"]:
                st.link_button("Trailer", movie["trailer_url"])
        if st.button("Close details"):
            st.session_state.selected_movie = None
            st.rerun()

if not st.session_state.user:
    auth_screen()
    st.stop()

user = st.session_state.user
prefs = get_preferences(user["id"])
theme = prefs["theme"] if prefs else "dark"
language = prefs["language"] if prefs else "en"

with st.sidebar:
    st.markdown("<h2 class='brand small'>NETFLIX</h2>", unsafe_allow_html=True)
    st.write(f"Signed in as **{user['name']}**")
    pages = ["Home", "Browse", "My List", "History", "Profile", "Settings"]
    if user["role"] == "admin":
        pages.append("Admin")
    page = st.radio("Navigation", pages, index=pages.index(st.session_state.page) if st.session_state.page in pages else 0)
    st.session_state.page = page
    st.divider()
    if st.button("Log out", use_container_width=True):
        logout()

if page == "Home":
    st.markdown("<div class='hero'><h1>Stories worth staying in for.</h1><p>Discover movies, build your list and keep track of what you watch.</p></div>", unsafe_allow_html=True)
    st.subheader("Popular titles")
    show_grid(list_movies(), "home")
elif page == "Browse":
    st.title("Browse movies")
    query = st.text_input("Search by title, genre or year")
    movies = list_movies(query=query)
    show_grid(movies, "browse")
elif page == "My List":
    st.title("My List")
    show_grid(get_watchlist(user["id"]), "list")
    # Remove control for all saved items
    saved = get_watchlist(user["id"])
    if saved:
        choice = st.selectbox("Remove a title", saved, format_func=lambda m: m["title"], key="remove_choice")
        if st.button("Remove selected title"):
            remove_from_watchlist(user["id"], choice["id"])
            st.rerun()
elif page == "History":
    st.title("Viewing history")
    show_grid(get_history(user["id"]), "history")
elif page == "Profile":
    st.title("Profile")
    with st.form("profile_form"):
        name = st.text_input("Display name", value=user["name"])
        submitted = st.form_submit_button("Save profile")
    if submitted:
        update_profile(user["id"], name)
        st.session_state.user["name"] = name.strip()
        st.success("Profile updated.")
elif page == "Settings":
    st.title("Preferences")
    with st.form("preferences"):
        new_theme = st.selectbox("Theme", ["dark", "light"], index=0 if theme == "dark" else 1)
        new_language = st.selectbox("Language", ["English", "Urdu"], index=0 if language == "en" else 1)
        submitted = st.form_submit_button("Save preferences")
    if submitted:
        save_preferences(user["id"], new_theme, "en" if new_language == "English" else "ur")
        st.success("Preferences saved to SQLite.")
        st.rerun()
    st.info("Theme and language are currently saved in the database. This starter does not claim to set browser cookies.")
elif page == "Admin":
    st.title("Admin · Movie management")
    st.caption("Only accounts with the admin role can access this page.")
    with st.form("add_movie"):
        title = st.text_input("Movie title")
        genre = st.text_input("Genre")
        year = st.number_input("Year", min_value=1900, max_value=2100, value=2025)
        rating = st.number_input("Rating", min_value=0.0, max_value=10.0, value=7.0, step=0.1)
        poster = st.text_input("Poster image URL")
        trailer = st.text_input("Trailer URL")
        description = st.text_area("Description")
        submitted = st.form_submit_button("Add movie")
    if submitted:
        from database import create_movie
        if title.strip():
            create_movie(title, description, genre, int(year), poster, trailer, float(rating))
            st.success("Movie added.")
            st.rerun()
        else:
            st.error("Title is required.")
    st.subheader("Existing titles")
    movies = list_movies()
    for movie in movies:
        with st.expander(movie["title"]):
            st.write(movie["description"])
            if st.button("Delete movie", key=f"delete_{movie['id']}"):
                from database import delete_movie
                delete_movie(movie["id"])
                st.rerun()

show_details()
