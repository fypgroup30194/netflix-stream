import streamlit as st
from database import init_db, list_movies, get_movie, add_to_watchlist, remove_from_watchlist, get_watchlist, add_to_history, get_history, get_preferences, save_preferences, update_profile, get_poster_url
from auth import register_user, authenticate_user
from styles import load_css

st.set_page_config(page_title="Netflix Stream", page_icon="🎬", layout="wide")
init_db()
load_css()

if "user" not in st.session_state: st.session_state.user = None
if "page" not in st.session_state: st.session_state.page = "Home"
if "selected_movie" not in st.session_state: st.session_state.selected_movie = None

def logout():
    st.session_state.user = None
    st.session_state.selected_movie = None
    st.session_state.page = "Home"
    st.rerun()

def auth_screen():
    st.markdown("<div class='auth-brand'>NETFLIX</div>", unsafe_allow_html=True)
    st.markdown("<div class='auth-sub'>STREAM STORIES. YOUR WAY.</div>", unsafe_allow_html=True)
    _, center, _ = st.columns([1,1.05,1])
    with center:
        st.markdown("<div class='auth-panel'>", unsafe_allow_html=True)
        mode = st.radio("Account", ["Sign In", "Create Account"], horizontal=True, label_visibility="collapsed")
        if mode == "Create Account":
            with st.form("register"):
                name=st.text_input("Name")
                email=st.text_input("Email")
                password=st.text_input("Password",type="password")
                confirm=st.text_input("Confirm password",type="password")
                submitted=st.form_submit_button("Create account",use_container_width=True)
            if submitted:
                if password != confirm: st.error("Passwords do not match.")
                else:
                    ok,msg=register_user(name,email,password)
                    (st.success if ok else st.error)(msg)
        else:
            with st.form("login"):
                email=st.text_input("Email")
                password=st.text_input("Password",type="password")
                submitted=st.form_submit_button("Sign In",use_container_width=True)
            if submitted:
                user=authenticate_user(email,password)
                if user:
                    st.session_state.user=user
                    st.session_state.page="Home"
                    st.rerun()
                st.error("Incorrect email or password.")
        st.caption("Demo streaming catalogue · Create an account to explore")
        st.markdown("</div>",unsafe_allow_html=True)

def render_card(movie, prefix):
    with st.container():
        if movie.get("poster_url"):
            st.image(get_poster_url(movie),use_container_width=True)
        st.markdown(f"<div class='poster-title'>{movie['title']}</div>",unsafe_allow_html=True)
        st.caption(f"{movie.get('year') or '—'}  ·  ★ {movie.get('rating') or '—'}")
        if st.button("More info",key=f"{prefix}_{movie['id']}",use_container_width=True):
            st.session_state.selected_movie=int(movie["id"])
            st.rerun()

def render_rail(title, movies, key):
    if not movies: return
    st.markdown(f"<div class='rail-heading'>{title}</div>",unsafe_allow_html=True)
    cols=st.columns(6)
    for i,movie in enumerate(movies):
        with cols[i%6]:
            render_card(movie,key)

def render_detail():
    movie=get_movie(st.session_state.selected_movie) if st.session_state.selected_movie else None
    if not movie: return
    st.markdown("<div class='section-rule'></div>",unsafe_allow_html=True)
    left,right=st.columns([1,2.3],gap="large")
    with left:
        if movie["poster_url"]: st.image(get_poster_url(movie),use_container_width=True)
    with right:
        st.markdown(f"<div class='detail-kicker'>{movie['content_type'].upper()}  ·  {movie['year']}  ·  ★ {movie['rating']}</div>",unsafe_allow_html=True)
        st.title(movie["title"])
        st.write(movie["description"])
        st.caption(movie["genre"])
        c1,c2,c3=st.columns(3)
        with c1:
            if st.button("＋ My List",key=f"detail_add_{movie['id']}"):
                add_to_watchlist(st.session_state.user["id"],movie["id"])
                st.success("Added to My List.")
        with c2:
            if st.button("✓ Watched",key=f"detail_seen_{movie['id']}"):
                add_to_history(st.session_state.user["id"],movie["id"])
                st.success("Added to your history.")
        with c3:
            if movie["trailer_url"]: st.link_button("▶ Trailer",movie["trailer_url"])
        if st.button("Close",key="close_detail"):
            st.session_state.selected_movie=None
            st.rerun()

if not st.session_state.user:
    auth_screen()
    st.stop()

user=st.session_state.user
prefs=get_preferences(user["id"]) or {"theme":"dark","language":"en"}
with st.sidebar:
    st.markdown("<div class='sidebar-logo'>NETFLIX</div>",unsafe_allow_html=True)
    st.caption(f"Welcome back, {user['name']}")
    nav=["Home","TV Shows","Movies","New & Popular","My List","History","Profile","Settings"]
    if user["role"]=="admin": nav.append("Admin")
    page=st.radio("Explore",nav,index=nav.index(st.session_state.page) if st.session_state.page in nav else 0)
    st.session_state.page=page
    st.divider()
    if st.button("Sign out",use_container_width=True): logout()
    st.caption("NETFLIX STREAM · DEMO")

if page=="Home":
    featured=list_movies()[0]
    st.markdown(f"""
    <div class='hero'>
      <div class='hero-content'>
        <div class='hero-tag'>Ｎ SERIES  &nbsp; · &nbsp; FEATURED STORY</div>
        <h1>{featured['title']}</h1>
        <p>{featured['description']}</p>
        <div class='hero-meta'>{featured['year']} &nbsp; · &nbsp; {featured['genre']} &nbsp; · &nbsp; ★ {featured['rating']}</div>
      </div>
    </div>
    """,unsafe_allow_html=True)
    all_items=list_movies()
    render_rail("Trending Now",all_items[:12],"trend")
    render_rail("Binge-worthy Series",[m for m in all_items if m["content_type"]=="series"],"series")
    render_rail("Blockbuster Movies",[m for m in all_items if m["content_type"]=="movie"],"block")
    render_rail("Critically Acclaimed",sorted(all_items,key=lambda x:x["rating"] or 0,reverse=True)[:12],"crit")
elif page in ("TV Shows","Movies"):
    st.title(page)
    items=list_movies(content_type="series" if page=="TV Shows" else "movie")
    render_rail("Explore all titles",items,page.lower().replace(" ","_"))
elif page=="New & Popular":
    st.title("New & Popular")
    query=st.text_input("Search titles")
    render_rail("Popular picks",list_movies(query=query)[:18],"popular")
elif page=="My List":
    st.title("My List")
    saved=get_watchlist(user["id"])
    render_rail("Saved for later",saved,"saved")
    if saved:
        selected=st.selectbox("Choose a title to remove",saved,format_func=lambda x:x["title"])
        if st.button("Remove from My List"):
            remove_from_watchlist(user["id"],selected["id"]); st.rerun()
    else: st.info("Your list is waiting for its first title. Add movies using + My List.")
elif page=="History":
    st.title("Continue your journey")
    render_rail("Recently watched",get_history(user["id"]),"history")
elif page=="Profile":
    st.title("Manage Profile")
    with st.form("profile"):
        name=st.text_input("Display name",value=user["name"])
        if st.form_submit_button("Save changes"):
            if name.strip():
                update_profile(user["id"],name)
                st.session_state.user["name"]=name.strip()
                st.success("Profile updated.")
elif page=="Settings":
    st.title("App Settings")
    with st.form("settings"):
        theme=st.selectbox("Appearance",["dark","light"],index=0 if prefs["theme"]=="dark" else 1)
        language=st.selectbox("Language",["English","Urdu"],index=0 if prefs["language"]=="en" else 1)
        if st.form_submit_button("Save preferences"):
            save_preferences(user["id"],theme,"en" if language=="English" else "ur")
            st.success("Preferences saved in your account.")
    st.caption("Preferences are stored in SQLite. Browser cookies are not used in this starter.")
elif page=="Admin":
    st.title("Content Studio")
    st.caption("Admin-only catalogue management.")
    with st.form("new_title"):
        title=st.text_input("Title")
        kind=st.selectbox("Type",["movie","series"])
        genre=st.text_input("Genres")
        year=st.number_input("Release year",1900,2100,2025)
        rating=st.number_input("Rating",0.0,10.0,7.0,.1)
        poster=st.text_input("Poster image URL")
        trailer=st.text_input("Trailer link")
        description=st.text_area("Story synopsis")
        if st.form_submit_button("Publish title"):
            if title.strip():
                from database import create_movie
                create_movie(title,description,genre,int(year),poster,trailer,float(rating),kind)
                st.success("Title published.")
                st.rerun()
            else: st.error("Title is required.")
    st.subheader("Manage catalogue")
    for m in list_movies():
        with st.expander(m["title"]):
            st.write(m["description"])
            if st.button("Delete title",key=f"del_{m['id']}"):
                from database import delete_movie
                delete_movie(m["id"]); st.rerun()

render_detail()
